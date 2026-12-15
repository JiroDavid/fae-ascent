"""Coplanar (z-fight) and closed-geometry check for the foundation set, against itself, the island and the plaza.
blender.exe -b --factory-startup --python art/plan/zcheck_found.py
Needs out/foundation_baked.blend (build.py -- foundation), out/foundation_island_ref.blend (plan/bake_terrain.py) and
out/plaza_baked.blend. Exits with code 1 if anything fights."""
import math
import sys

import bmesh
import bpy
from mathutils import Vector

OUT = r"E:\Roblox Games\anime-fighter\art\out"
PLAZA_AT = Vector((-300.0, -25.0, 173.0815))


def load(path):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = [n for n in src.objects]
    return [o for o in dst.objects if o is not None and o.type == "MESH"]


def tris_of(objs, tag, shift=None):
    out = []
    for o in objs:
        me = o.data
        me.calc_loop_triangles()
        mw = o.matrix_world if shift is None else None
        vs = [(mw @ v.co) if mw is not None else (v.co + shift) for v in me.vertices]
        for lt in me.loop_triangles:
            out.append(([vs[i] for i in lt.vertices], tag, o.name))
    return out


found = load(OUT + r"\foundation_baked.blend")
island = load(OUT + r"\foundation_island_ref.blend")
plaza = load(OUT + r"\plaza_baked.blend")
TRIS = tris_of(found, "F") + tris_of(island, "I") + tris_of(plaza, "P", PLAZA_AT)
print("triangles: foundation", sum(1 for t in TRIS if t[1] == "F"), "island", sum(1 for t in TRIS if t[1] == "I"),
      "plaza", sum(1 for t in TRIS if t[1] == "P"))

buckets = {}
for idx, (p, tag, _) in enumerate(TRIS):
    nrm = (p[1] - p[0]).cross(p[2] - p[0])
    if nrm.length < 1e-7:
        continue
    nrm.normalize()
    sgn = 1
    for comp in (nrm.z, nrm.y, nrm.x):
        if abs(comp) > 1e-4:
            sgn = 1 if comp > 0 else -1
            break
    cn = nrm * sgn
    d = cn.dot(p[0])
    key = (round(cn.x * 300), round(cn.y * 300), round(cn.z * 300), round(d * 25))
    buckets.setdefault(key, []).append((idx, sgn, cn, d))


def area2d(poly):
    return 0.5 * sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly)))


def clip(subject, clipper):
    out = subject
    if area2d(clipper) < 0:
        clipper = clipper[::-1]
    for i in range(len(clipper)):
        a, b = clipper[i - 1], clipper[i]
        inp, out = out, []
        if not inp:
            break
        side = lambda q: (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])  # noqa: E731
        for j in range(len(inp)):
            cur, prev = inp[j], inp[j - 1]
            sc, sp = side(cur), side(prev)
            if sc >= 0:
                if sp < 0:
                    f = sp / (sp - sc)
                    out.append((prev[0] + (cur[0] - prev[0]) * f, prev[1] + (cur[1] - prev[1]) * f))
                out.append(cur)
            elif sp >= 0:
                f = sp / (sp - sc)
                out.append((prev[0] + (cur[0] - prev[0]) * f, prev[1] + (cur[1] - prev[1]) * f))
    return out


same, opposite, seen, report = 0, 0, set(), {}
for key in list(buckets):
    group = buckets[key] + buckets.get((key[0], key[1], key[2], key[3] + 1), [])
    if len(group) < 2 or all(TRIS[g[0]][1] != "F" for g in group):
        continue
    cn = group[0][2]
    u = cn.orthogonal().normalized()
    w = cn.cross(u)
    cells = {}
    for idx, sgn, n_, d in group:
        pts = [(q.dot(u), q.dot(w)) for q in TRIS[idx][0]]
        lo = (min(q[0] for q in pts), min(q[1] for q in pts))
        hi = (max(q[0] for q in pts), max(q[1] for q in pts))
        for cx in range(int(lo[0] // 6), int(hi[0] // 6) + 1):
            for cy in range(int(lo[1] // 6), int(hi[1] // 6) + 1):
                cells.setdefault((cx, cy), []).append((idx, sgn, d, pts, lo, hi))
    for items in cells.values():
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                A, B = items[i], items[j]
                if TRIS[A[0]][1] != "F" and TRIS[B[0]][1] != "F":
                    continue
                pair = (min(A[0], B[0]), max(A[0], B[0]))
                if pair in seen or abs(A[2] - B[2]) > 0.02:
                    continue
                seen.add(pair)
                if A[4][0] >= B[5][0] or B[4][0] >= A[5][0] or A[4][1] >= B[5][1] or B[4][1] >= A[5][1]:
                    continue
                ta, tb = TRIS[A[0]][0], TRIS[B[0]][0]
                na = (ta[1] - ta[0]).cross(ta[2] - ta[0]).normalized()
                nb = (tb[1] - tb[0]).cross(tb[2] - tb[0]).normalized()
                if max(abs(na.dot(q - ta[0])) for q in tb) > 0.03 or max(abs(nb.dot(q - tb[0])) for q in ta) > 0.03:
                    continue
                inter = clip(A[3], B[3])
                if len(inter) >= 3 and abs(area2d(inter)) > 0.004:
                    kind = "same" if A[1] == B[1] else "opp"
                    if kind == "same":
                        same += 1
                    else:
                        opposite += 1
                    c = sum(TRIS[A[0]][0], Vector()) / 3
                    nz = "up" if cn.z > 0.9 else ("tilt" if cn.z > 0.2 else "side")
                    k = (TRIS[A[0]][2], TRIS[B[0]][2], kind, nz, round(c.x / 40) * 40, round(c.y / 40) * 40)
                    report.setdefault(k, [0, (round(c.x, 1), round(c.y, 1), round(c.z, 1)),
                                          [tuple(round(x, 2) for x in q) for q in TRIS[A[0]][0]], [tuple(round(x, 2) for x in q) for q in TRIS[B[0]][0]]])
                    report[k][0] += 1
print("Z-FIGHT pairs (same facing):", same, " touching faces (opposite facing):", opposite)
SHOW = int(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else 40
for k, v in sorted([kv for kv in report.items() if kv[0][2] == "same"], key=lambda kv: -kv[1][0])[:SHOW]:
    print("  ", k, v)
loose = 0
for o in found:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bad = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    bm.free()
    if bad:
        print("  open edges", o.name, bad)
    loose += bad
print("OPEN EDGES total:", loose)
sys.exit(1 if same or loose else 0)
