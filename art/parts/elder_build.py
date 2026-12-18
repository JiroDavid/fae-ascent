"""Elderwood buildings: elven houses, root house, treetop pod, tree house, pavilion, mage tower, Elder Hall, stall, shrine, loose props.
Exec'd by art/elder_kit.py; build_pieces() returns every piece. Fronts face -Y, origin on the ground.
"""

UP = Vector((0, 0, 1))


def eb_frame(face):
    return Vector((math.sin(face), -math.cos(face), 0)), Vector((math.cos(face), math.sin(face), 0))


def eb_merge(p, src, dst):
    """moves every face of material src into dst (keeps the MeshPart count down)"""
    if src not in p.bms:
        return
    me = bpy.data.meshes.new("eb_tmp")
    p.bms.pop(src).to_mesh(me)
    p.bm(dst).from_mesh(me)
    bpy.data.meshes.remove(me)


def eb_unslate(p, zcut, to="Cloth"):
    """house() puts Slate books on shelves; Slate is reserved for roofs, so anything below zcut moves to another material"""
    bm = p.bms.get("Slate")
    if not bm:
        return
    low = [f for f in bm.faces if max(v.co.z for v in f.verts) < zcut]
    vs = [[v.co.copy() for v in f.verts] for f in low]
    bmesh.ops.delete(bm, geom=low, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    for q in vs:
        p.add(to, q, [list(range(len(q)))])


def eb_prism(p, mat, prof, c, face, depth):
    """extrudes a 2D (u along the wall, v up) outline depth along the wall normal, centred on c"""
    n, t = eb_frame(face)
    c = Vector(c)
    N = len(prof)
    vs = [c + t * u + UP * v + n * (depth / 2) for u, v in prof] + [c + t * u + UP * v - n * (depth / 2) for u, v in prof]
    fs = [list(range(N)), list(range(2 * N - 1, N - 1, -1))] + [[i, (i + 1) % N, N + (i + 1) % N, N + i] for i in range(N)]
    p.add(mat, vs, fs)


def eb_arch(w, h, dz=None, n=5):
    """pointed (gothic) arch outline, width w, apex height h, the pointed part dz tall; bottom left round to bottom right"""
    dz = max(dz or w * 0.75, w / 2 + 0.05)
    R = (w * w / 4 + dz * dz) / w
    sz = h - dz
    ta = math.acos(max(-1, min(1, (R - w / 2) / R)))
    right = [(w / 2 - R + R * math.cos(ta * k / n), sz + R * math.sin(ta * k / n)) for k in range(n + 1)]
    left = [(-u, v) for u, v in right]
    return [(-w / 2, 0.0)] + left[:-1] + [(0.0, h)] + right[::-1][1:] + [(w / 2, 0.0)]


def eb_leaf(w, h, n=6):
    right = [(w / 2 * math.sin(math.pi * k / n) ** 0.85, h * k / n) for k in range(n + 1)]
    return [(0.0, 0.0)] + right[1:-1] + [(0.0, h)] + [(-u, v) for u, v in reversed(right[1:-1])]


def eb_polyline(p, mat, c, face, pts, off, w, d=None):
    n, t = eb_frame(face)
    c = Vector(c)
    q = [c + t * u + UP * v + n * off for u, v in pts]
    for a, b in zip(q, q[1:]):
        e = (b - a).normalized() * w * 0.3
        p.beam(mat, a - e, b + e, w, d or w)


def eb_lancet(p, c, face, w, h, glass="Glow", frame="Timber", sill=True, mullion=True, fw=0.24, seg=5):
    """gothic window: c is the bottom centre on the wall face, glass sits just in front"""
    n, t = eb_frame(face)
    c = Vector(c)
    prof = eb_arch(w, h, None, seg)
    eb_prism(p, glass, prof, c + n * 0.05, face, 0.1)
    eb_polyline(p, frame, c, face, prof, 0.16, fw, 0.3)
    if mullion:
        p.box(frame, (0.12, 0.2, h * 0.9), c + n * 0.13 + UP * h * 0.45, rz=face)
        p.box(frame, (w, 0.2, 0.12), c + n * 0.13 + UP * (h - w * 0.75), rz=face)
    if sill:
        p.box(frame, (w + 0.6, 0.6, 0.22), c + n * 0.3 - UP * 0.1, rz=face, bevel=0.05)


def eb_archtop(p, c, face, w, dz, frame="Timber"):
    """pointed transom over an existing square window whose top centre is c"""
    n, _ = eb_frame(face)
    prof = eb_arch(w, dz, dz, 3)
    eb_prism(p, "Glow", prof, Vector(c) + n * 0.1, face, 0.08)
    eb_polyline(p, frame, c, face, prof[1:-1], 0.2, 0.2, 0.28)
    p.box(frame, (0.1, 0.16, dz * 0.8), Vector(c) + n * 0.18 + UP * dz * 0.4, rz=face)


def eb_horn(p, base, d, s=1.0, mat="Timber", curl=1.0):
    """upturned curled ridge end growing from base along horizontal direction d"""
    base, d = Vector(base), Vector((d[0], d[1], 0)).normalized()
    prof = [(0, 0), (0.9, 0.05), (1.7, 0.4), (2.25, 1.1), (2.45, 1.9), (2.25 - 0.3 * curl, 2.55), (1.85 - 0.5 * curl, 2.75)]
    rad = [0.5, 0.46, 0.4, 0.33, 0.25, 0.17, 0.1]
    p.tube(mat, [base + d * a * s + UP * b * s for a, b in prof], [r_ * s for r_ in rad], 7)


def eb_eave_tip(p, at, d, s=1.0, mat="Timber"):
    at, d = Vector(at), Vector((d[0], d[1], 0)).normalized()
    p.tube(mat, [at - d * 0.8 * s + UP * 0.4 * s, at, at + d * 0.7 * s + UP * 0.15 * s, at + d * 1.15 * s + UP * 0.7 * s, at + d * 1.1 * s + UP * 1.2 * s],
           [0.3 * s, 0.3 * s, 0.26 * s, 0.18 * s, 0.08 * s], 6)


def eb_roots(p, r, x, y, sx, sy, h=5.0, s=1.0, col=True):
    """a living root trunk swallowing a building corner at (x, y), flaring into ground roots that spread outward along (sx, sy)"""
    d = Vector((sx, sy, 0)).normalized()
    side = Vector((-d.y, d.x, 0))
    base = Vector((x, y, 0)) + d * 0.25 * s
    top = h + r.uniform(0.6, 1.8)
    prof = ((-0.5, 1.25), (0.9, 1.05), (2.2, 0.85), (h * 0.62, 0.66), (h * 0.95, 0.5), (top, 0.3), (top + 1.3, 0.1))
    ph = r.uniform(0, 6)
    pts = [base + side * math.sin(z * 0.7 + ph) * 0.22 * s + d * (0.12 * math.sin(z * 1.3 + ph)) + UP * z for z, _ in prof]
    p.tube("Bark", pts, [rr * s for _, rr in prof], 9)
    for k, a in enumerate((-0.85, 0.0, 0.85)):
        dd = (d * math.cos(a) + side * math.sin(a)).normalized()
        st = base + dd * 0.5 * s
        L = r.uniform(2.6, 3.6) * s * (1.15 if a == 0 else 1.0)
        root(p, (st.x, st.y, r.uniform(1.3, 1.9) * s), (dd.x, dd.y), L, r.uniform(0.55, 0.7) * s, r.randint(0, 99), drop=0.9, sides=7)
        if col:
            c = st + dd * L * 0.3
            p.solid((L * 0.6, 1.0 * s, 1.2 * s), (c.x, c.y, 0.6 * s), rz=math.atan2(dd.y, dd.x))
    for sd in (-1, 1):
        st = base + UP * h * 0.8
        q = [st, st + side * sd * 0.7 * s + UP * 0.9, st + side * sd * 1.2 * s + UP * 1.4 - d * 0.2, st + side * sd * 1.5 * s + UP * 2.4 - d * 0.35]
        p.tube("Bark", q, [0.3 * s, 0.2 * s, 0.14 * s, 0.05], 6)
    p.tube("Moss", [base + d * 0.75 * s + UP * 0.9, base + d * 1.0 * s + UP * 1.5, base + d * 0.9 * s + UP * 2.4], [0.45 * s, 0.5 * s, 0.2 * s], 6)
    if col:
        p.solid((2.0 * s, 2.0 * s, h), (base.x, base.y, h / 2), rz=math.atan2(d.y, d.x))


def eb_root(p, r, st, d, L, h0, rad, mat="Bark", col=False, sides=8):
    """buttress root: climbs out of a trunk or wall at height h0, bellies outward and dives into the ground L away"""
    st, d = Vector((st[0], st[1], 0)), Vector((d[0], d[1], 0)).normalized()
    side = Vector((-d.y, d.x, 0))
    wob = r.uniform(-0.5, 0.5)
    pts = [st + UP * (h0 + 1.0), st + d * 0.2 + UP * h0, st + d * L * 0.25 + side * wob * 0.3 + UP * h0 * 0.45, st + d * L * 0.55 + side * wob + UP * h0 * 0.12,
           st + d * L * 0.85 + side * wob * 1.2, st + d * L * 1.05 + side * wob * 1.3 - UP * 0.6]
    p.tube(mat, pts, [rad * 0.5, rad, rad * 0.85, rad * 0.62, rad * 0.4, rad * 0.2], sides)
    if col:
        q = st + d * L * 0.4
        p.solid((L * 0.7, rad * 1.6, max(0.8, h0 * 0.5)), (q.x, q.y, max(0.4, h0 * 0.25)), math.atan2(d.y, d.x))
    return pts


def eb_creeper(p, r, a, b, face, rad=0.32, amp=0.7, leaves=3):
    """a living-bark tendril climbing a wall face from a to b, wandering sideways"""
    n, t = eb_frame(face)
    a, b = Vector(a), Vector(b)
    along = (b - a)
    side = along.cross(n).normalized()
    ph = r.uniform(0, 6)
    pts = [a.lerp(b, k / 7) + side * math.sin(k * 0.95 + ph) * amp + n * 0.12 for k in range(8)]
    p.tube("Bark", pts, [rad * (1 - k / 8) + 0.05 for k in range(8)], 6)
    for k in range(2, 7, 2):
        q = pts[k]
        e = side * (1 if k % 4 else -1)
        p.tube("Bark", [q, q + e * 0.6 + along.normalized() * 0.5, q + e * 1.1 + along.normalized() * 0.6], [rad * 0.5, rad * 0.3, 0.04], 5)
    for k in range(leaves):
        q = pts[r.randint(2, 7)]
        hh = r.uniform(1.0, 2.0)
        p.card("Vine", q + n * 0.25 - UP * hh * 0.4, hh * 0.6, hh, face + r.uniform(-0.3, 0.3), 0)


def eb_rosette(p, c, face, rad, glass="Glow", frame="Timber", rune=True):
    """round window: glowing disc, carved timber ring and spokes, a rune ring inside"""
    n, t = eb_frame(face)
    c = Vector(c)
    circ = [(math.cos(k / 12 * math.tau) * rad, math.sin(k / 12 * math.tau) * rad) for k in range(12)]
    eb_prism(p, glass, circ, c + n * 0.05, face, 0.1)
    eb_polyline(p, frame, c, face, circ + circ[:1], 0.2, 0.3, 0.34)
    for k in range(3):
        a = k / 3 * math.pi + math.pi / 2
        p.box(frame, (rad * 2, 0.16, 0.14), c + n * 0.16, rz=face, ry=a)
    if rune:
        eb_runering(p, c + n * 0.08, face, rad * 0.45, 8, th=0.09)


def eb_shutter(p, c, face, w, h, gold=True):
    """closed pointed-arch shutters with strap hinges; c is the bottom centre on the wall"""
    n, t = eb_frame(face)
    c = Vector(c)
    prof = eb_arch(w, h, None, 3)
    eb_prism(p, "Plank", prof, c + n * 0.12, face, 0.16)
    eb_polyline(p, "Timber", c, face, prof, 0.22, 0.26, 0.3)
    p.box("Timber", (0.14, 0.2, h * 0.92), c + n * 0.22 + UP * h * 0.46, rz=face)
    for zz in (0.28, 0.68):
        for s in (-1, 1):
            p.box("Gold" if gold else "Timber", (w / 2 - 0.15, 0.08, 0.14), c + t * s * w / 4 + n * 0.24 + UP * h * zz, rz=face)
    p.box("Timber", (w + 0.7, 0.6, 0.22), c + n * 0.3 - UP * 0.1, rz=face, bevel=0.05)


def eb_vines(p, r, a, b, z, face, n=None, lo=1.5, hi=4.0, mat="Vine"):
    a, b = Vector(a), Vector(b)
    n = n or max(2, int((b - a).length / 1.3))
    nn, _ = eb_frame(face)
    for k in range(n):
        if r.random() < 0.3:
            continue
        q = a.lerp(b, (k + r.uniform(0.2, 0.8)) / n)
        hh = r.uniform(lo, hi)
        p.card(mat, q + nn * r.uniform(0.05, 0.25) + UP * (z - hh / 2), hh * 0.55, hh, face + r.uniform(-0.3, 0.3), r.uniform(-0.1, 0.1))


def eb_moss(p, r, cx, half, y0, y1, z, rise, count, side=(-1, 1), mat="Moss"):
    """moss on a gable roof (ridge along Y): a ragged cushion along each eave and a few big patches up the slope"""
    for s in side:
        y = y0 - 0.6
        while y < y1 + 0.4:
            L = r.uniform(1.4, 3.2)
            if r.random() < 0.75:
                rr = r.uniform(0.38, 0.6)
                x = cx + s * (half - 0.45 - r.uniform(0, 0.4))
                zz = z + rise * (1 - abs(x - cx) / half) + 0.3
                p.tube(mat, [(x, y, zz - 0.1), (x, y + L * 0.25, zz), (x, y + L * 0.75, zz), (x, y + L, zz - 0.1)], [0.12, rr, rr * 0.85, 0.12], 6)
            y += L
    slope = math.atan2(rise, half)
    for k in range(count // 3):
        s = r.choice(side)
        t = r.uniform(0.2, 0.75)
        x = cx + s * half * (1 - t)
        p.box(mat, (r.uniform(1.6, 2.8), r.uniform(2.0, 3.6), 0.45), (x, r.uniform(y0 + 1, y1 - 1), z + rise * t + 0.42), rz=r.uniform(-0.1, 0.1), ry=s * slope * 0.96, bevel=0.18)


def eb_moss_ridge(p, r, a, b, rad=0.55, mat="Moss"):
    a, b = Vector(a), Vector(b)
    n = max(2, int((b - a).length / 1.6))
    for k in range(n):
        if r.random() < 0.35:
            continue
        p.box(mat, (r.uniform(1.0, 1.8), r.uniform(0.9, 1.5), rad), a.lerp(b, (k + 0.5) / n), rz=r.uniform(0, 3), bevel=0.15)


def eb_bracket(p, at, face, reach=2.2, z_drop=1.6, s=0.8, glow="Glow"):
    """curled wall bracket with a hanging elven lantern; at is on the wall face"""
    n, t = eb_frame(face)
    at = Vector(at)
    tip = at + n * reach
    p.beam("Timber", at, tip + n * 0.15, 0.22, 0.3)
    p.beam("Timber", at - UP * 1.2, at + n * reach * 0.6, 0.16, 0.2)
    curl = [tip + n * 0.1 + UP * (0.1 + 0.35 * math.sin(a)) - n * 0.35 * math.cos(a) for a in (0, 1.2, 2.4, 3.6, 4.6)]
    p.tube("Timber", [tip] + curl, [0.13, 0.13, 0.11, 0.1, 0.08, 0.06], 6)
    p.box("Gold", (0.08, 0.08, z_drop - 1.05 * s), tip - UP * (z_drop - 1.05 * s) / 2)
    elantern(p, tuple(tip - UP * z_drop), s, glow=glow)


def eb_emblem(p, c, face, s=1.0):
    """gold leaf with a glowing rune sword inside: swords and magic"""
    n, _ = eb_frame(face)
    c = Vector(c)
    eb_prism(p, "Gold", eb_leaf(1.7 * s, 2.6 * s), c - UP * 1.3 * s + n * 0.1, face, 0.14)
    eb_prism(p, "Timber", eb_leaf(1.2 * s, 2.0 * s), c - UP * 1.0 * s + n * 0.15, face, 0.1)
    eb_prism(p, "Rune", [(-0.1 * s, -0.22 * s), (0.1 * s, -0.22 * s), (0.08 * s, 0.55 * s), (0, 0.8 * s), (-0.08 * s, 0.55 * s)], c + n * 0.22, face, 0.06)
    eb_prism(p, "Gold", [(-0.42 * s, -0.33 * s), (0.42 * s, -0.33 * s), (0.5 * s, -0.18 * s), (0.3 * s, -0.22 * s), (-0.3 * s, -0.22 * s), (-0.5 * s, -0.18 * s)], c + n * 0.24, face, 0.08)
    eb_prism(p, "Timber", [(-0.06 * s, -0.68 * s), (0.06 * s, -0.68 * s), (0.06 * s, -0.33 * s), (-0.06 * s, -0.33 * s)], c + n * 0.22, face, 0.08)
    eb_prism(p, "Gold", [(0, -0.86 * s), (0.11 * s, -0.75 * s), (0, -0.64 * s), (-0.11 * s, -0.75 * s)], c + n * 0.24, face, 0.1)


def eb_runering(p, c, face, rad, n=12, mat="Rune", th=0.14):
    nn, t = eb_frame(face)
    c = Vector(c)
    pts = [c + t * math.cos(k / n * math.tau) * rad + UP * math.sin(k / n * math.tau) * rad + nn * 0.1 for k in range(n + 1)]
    for a, b in zip(pts, pts[1:]):
        p.beam(mat, a, b, th, th)
    for k in range(0, n, 2):
        a = k / n * math.tau
        p.box(mat, (0.22, 0.08, 0.22), c + t * math.cos(a) * rad * 0.72 + UP * math.sin(a) * rad * 0.72 + nn * 0.1, rz=face, ry=a)


def eb_cone(p, r, mat, cx, cy, z, rad, height, row=0.95, flare=0.7, tip=True, tipmat="Timber", sw=1.15):
    """conical shingle roof whose eave swells into a smooth bell flare, with an upturned curled tip"""
    rows = max(3, int(height / row))

    def rad_at(s):
        return rad * (1 - s) + 0.15 + flare * rad * 0.22 * (1 - s) ** 4
    for k in range(rows):
        s0, s1 = k / rows, (k + 1) / rows
        sm = (s0 + s1) / 2
        rr = rad_at(sm)
        dr = rad_at(s0) - rad_at(s1)
        seg = math.hypot(dr, height / rows)
        pitch = math.atan2(dr, height / rows)
        n = max(6, int(math.tau * rr / sw))
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau
            p.box(mat, (math.tau * rr / n + 0.14, 0.28, seg * 1.45), (cx + math.cos(a) * rr, cy + math.sin(a) * rr, z + height * sm + 0.12),
                  rz=a + math.pi / 2, rx=-pitch)
    if tip:
        top = Vector((cx, cy, z + height))
        p.tube(tipmat, [top - UP * 1.2, top + UP * 0.6, top + Vector((0.3, 0, 1.5)), top + Vector((0.9, 0, 2.1)), top + Vector((1.35, 0, 2.0))],
               [0.5, 0.32, 0.22, 0.14, 0.07], 7)


def eb_cone_moss(p, r, cx, cy, z, rad, height, count, flare=0.7, tmax=0.55):
    """flat moss pads hugging a cone roof, a few with leafy tufts"""
    for k in range(count):
        a = r.uniform(0, math.tau)
        t = r.uniform(0.02, tmax)
        rr = rad * (1 - t) + 0.15 + flare * rad * 0.22 * (1 - t) ** 4 + 0.12
        zz = z + height * t + 0.3
        da = r.uniform(0.6, 1.6) / max(rr, 1.0)
        p.tube("Moss", [(cx + math.cos(a + o) * rr, cy + math.sin(a + o) * rr, zz) for o in (-da / 2, -da / 6, da / 6, da / 2)], [0.08, 0.3, 0.28, 0.08], 5)
        if k % 3 == 0:
            q = Vector((cx + math.cos(a) * (rr + 0.15), cy + math.sin(a) * (rr + 0.15), zz + 0.35))
            p.card("Leaves", q, 1.6, 1.4, a + math.pi / 2, r.uniform(-0.6, -0.2))


def eb_ring(p, mat, cx, cy, z, rad, h, n=16, thick=0.5, bevel=0.06):
    for i in range(n):
        a = (i + 0.5) / n * math.tau
        p.box(mat, (math.tau * rad / n + 0.06, thick, h), (cx + math.cos(a) * rad, cy + math.sin(a) * rad, z + h / 2), rz=a + math.pi / 2, bevel=bevel)


def eb_ringcol(p, cx, cy, z, rad, h, n=12, thick=0.8, gap=None):
    """ring of collider boxes; gap = (angle, half width in radians) leaves a door"""
    for i in range(n):
        a = (i + 0.5) / n * math.tau
        if gap and abs((a - gap[0] + math.pi) % math.tau - math.pi) < gap[1]:
            continue
        p.solid((math.tau * rad / n + 0.15, thick, h), (cx + math.cos(a) * rad, cy + math.sin(a) * rad, z + h / 2), rz=a + math.pi / 2)


def eb_planter(p, r, at, drop=1.6, s=1.0):
    """hanging moss-sphere planter"""
    at = Vector(at)
    q = at - UP * drop
    for k in range(3):
        a = k / 3 * math.tau
        p.beam("Timber", at, q + Vector((math.cos(a) * 0.55 * s, math.sin(a) * 0.55 * s, 0.2 * s)), 0.05)
    p.tube("Plank", [q + UP * 0.25 * s, q, q - UP * 0.45 * s, q - UP * 0.6 * s], [0.62 * s, 0.6 * s, 0.4 * s, 0.1 * s], 8)
    p.tube("Moss", [q + UP * 0.2 * s, q + UP * 0.5 * s], [0.58 * s, 0.3 * s], 8)
    for k in range(3):
        p.card("Vine" if k else "FlowerPink", q + Vector((r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), -0.4 if k else 0.5)) * s, 1.1 * s, (1.5 if k else 1.1) * s, r.uniform(0, 3), 0.0)


# ---------------------------------------------------------------- enterable houses

def eb_house(name, seed, w, d, floors, horn=1.0, corners=((-1, -1), (1, -1), (-1, 1), (1, 1)), back=True, creep=(-1, 1), logs=True):
    """the enterable house generator re-dressed in elven living wood: gothic transoms, rooted corners, horns, moss, creepers and vines"""
    p = as_epiece(house(name, seed, w, d, floors, "Slate"))
    r = random.Random(seed * 17 + 3)
    base, h = 5.0, 4.6
    fw, fd = w + 1.2 - (floors - 1) * 0.2, d + 1.2 - (floors - 1) * 0.2
    z = base + floors * h
    rise = fw * 0.62
    half = fw / 2 + 1.0
    eb_unslate(p, z - 0.6)
    for a, b in (("Cobble", "Stone"), ("Sail", "Plaster"), ("RockFar", "Cloth"), ("SlateRed", "Cloth"), ("FlowerWhite", "FlowerPink"), ("LeavesFine", "Vine")):
        eb_merge(p, a, b)
    info = dict(fw=fw, fd=fd, z=z, rise=rise, half=half, base=base, h=h, r=r, w=w, d=d)
    eb_archtop(p, (w / 4, -d / 2 - 0.5, 3.8), 0, 1.8, 1.05)
    zz = base
    for f in range(floors):
        ffw, ffd = w + 1.2 - f * 0.2, d + 1.2 - f * 0.2
        for s in (-1, 1):
            eb_archtop(p, (s * ffw / 3, -ffd / 2 - 0.05, zz + 3.45), 0, 1.5, 0.82)
            for yy in (-ffd / 4, ffd / 4):
                eb_archtop(p, (s * (ffw / 2 + 0.05), yy, zz + 3.4), s * math.pi / 2, 1.5, 0.82)
            if back:
                eb_shutter(p, (s * ffw / 3, ffd / 2 - 0.15, zz + 1.2), math.pi, 1.5, 2.9)
        eb_archtop(p, (0, -ffd / 2 - 0.05, zz + 3.55), 0, 1.6, 0.86)
        zz += h
    eb_archtop(p, (0, -fd / 2 - 0.1, z + rise * 0.23 + 0.85), 0, 1.5, 1.25)
    if back:
        eb_rosette(p, (0, fd / 2 - 0.05, z + rise * 0.36), math.pi, min(1.6, rise * 0.16))
        eb_creeper(p, r, (-fw / 2 + 0.8, fd / 2 + 0.05, base - 0.3), (-fw / 6 + 0.4, fd / 2 + 0.05, z + rise * 0.3), math.pi, 0.3, 0.5)
    # the doorway becomes a pointed arch: carved spandrels in the top corners, no collision
    dx = -w / 5
    for s in (-1, 1):
        pts = [(s * 1.5, 3.55), (s * 1.2, 4.2), (s * 0.7, 4.62), (s * 0.1, 4.78), (s * 1.55, 4.8)]
        eb_prism(p, "Timber", pts if s < 0 else pts[::-1], (dx, -d / 2 - 0.2, 0), 0, 0.5)
    eb_prism(p, "Gold", eb_leaf(0.7, 1.0), (dx, -d / 2 - 0.62, 4.45), 0, 0.12)
    # carved bargeboards on both gables, upturned eave tips and a curled horn at each ridge end
    for e in (-1, 1):
        y = e * (fd / 2 + 1.05)
        for s in (-1, 1):
            pts = [(s * half * (1 - t), z + rise * t + 0.35 + 0.25 * math.sin(t * math.pi)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
            for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
                p.beam("Timber", (x0, y, z0), (x1, y, z1), 0.35, 0.75)
            eb_eave_tip(p, (s * half, y, z + 0.3), (s, 0), 1.0 + 0.2 * horn)
        eb_horn(p, (0, e * (fd / 2 + 1.0), z + rise + 0.5), (0, e), horn)
    eb_moss(p, r, 0, half, -fd / 2, fd / 2, z, rise, int(fw * 0.9))
    eb_moss_ridge(p, r, (0, -fd / 2, z + rise + 0.75), (0, fd / 2, z + rise + 0.75))
    for s in (-1, 1):
        eb_vines(p, r, (s * (half - 0.2), -fd / 2, 0), (s * (half - 0.2), fd / 2, 0), z + 0.1, s * math.pi / 2, lo=1.6, hi=3.8)
    eb_vines(p, r, (-fw / 2, -fd / 2 - 0.35, 0), (fw / 2, -fd / 2 - 0.35, 0), base + 0.1, 0, n=6, lo=1.0, hi=2.4)
    for s in creep:
        eb_creeper(p, r, (s * (fw / 2 + 0.2), -fd / 2 + 1.2, base - 0.5), (s * (fw / 2 + 0.2), -0.6, z - 0.4), s * math.pi / 2, 0.34, 0.6)
    for sx, sy in corners:
        eb_roots(p, r, sx * (w / 2 + 0.2), sy * (d / 2 + 0.2), sx, sy * 0.8, h=base)
    if logs:
        p.prop("EPLogs", w / 6, d / 2 + 1.4, 0, 0)
    p.mark("Door", dx, -d / 2 - 2.6, 0, 0)
    return p, info


def eb_houseA(name):
    p, k = eb_house(name, 11, 14, 11, 2, horn=1.2, creep=(-1,))
    r, fw, fd, z, rise = k["r"], k["fw"], k["fd"], k["z"], k["rise"]
    # oriel bay on the right side of the first upper floor, carried on a root corbel
    ox = (14 + 1.2) / 2
    bz0, bz1 = 5.7, 9.4
    sides = [(-1.9, 0.0), (-1.1, 1.5), (1.1, 1.5), (1.9, 0.0)]
    for (y0, o0), (y1, o1) in zip(sides, sides[1:]):
        a, b = Vector((ox + o0, y0, 0)), Vector((ox + o1, y1, 0))
        m = (a + b) / 2
        L = (b - a).length
        ang = math.atan2(b.y - a.y, b.x - a.x)
        p.box("Plaster", (L + 0.1, 0.35, bz1 - bz0), (m.x, m.y, (bz0 + bz1) / 2), rz=ang)
        fc = ang + math.pi
        n, _ = eb_frame(fc)
        if n.x < 0:
            fc = ang
            n, _ = eb_frame(fc)
        eb_lancet(p, m + n * 0.18 + UP * (bz0 + 0.6), fc, min(L - 0.5, 1.4), 2.7)
    for y in (-1.9, -1.1, 1.1, 1.9):
        o = 0 if abs(y) > 1.5 else 1.5
        p.box("Timber", (0.4, 0.4, bz1 - bz0 + 0.3), (ox + o, y, (bz0 + bz1) / 2))
    p.add("Timber", [(ox, -2.1, bz0), (ox + 1.7, -1.2, bz0), (ox + 1.7, 1.2, bz0), (ox, 2.1, bz0),
                     (ox, -2.1, bz0 - 0.35), (ox + 1.7, -1.2, bz0 - 0.35), (ox + 1.7, 1.2, bz0 - 0.35), (ox, 2.1, bz0 - 0.35)],
          [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])
    p.tube("Bark", [(ox - 0.2, 0, -0.3), (ox + 0.3, 0.2, 1.6), (ox + 0.9, -0.1, 3.6), (ox + 1.1, 0, 5.4)], [1.0, 0.7, 0.55, 0.9], 8)
    for s in (-1, 1):
        p.tube("Bark", [(ox + 0.9, 0, 4.4), (ox + 1.3, s * 1.0, 5.1), (ox + 1.5, s * 1.9, 5.45)], [0.38, 0.25, 0.1], 6)
        root(p, (ox + 0.2, s * 0.3, 1.4), (1, s * 0.8), 2.8, 0.6, 4 + s, drop=0.8)
    p.solid((1.8, 1.8, 5.4), (ox + 0.3, 0, 2.7))
    for k_ in range(9):
        t = k_ / 8
        rr = 2.4 * (1 - t) + 0.1
        for i in range(6):
            a = -math.pi / 2 + (i + 0.5) / 6 * math.pi
            p.box("Slate", (rr * 0.6 + 0.2, 0.24, 0.6), (ox + math.cos(a) * rr * 0.85, math.sin(a) * rr, bz1 + 0.2 + t * 2.2), rz=a + math.pi / 2, rx=-0.75)
    p.tube("Timber", [(ox + 0.1, 0, bz1 + 2.2), (ox + 0.2, 0, bz1 + 3.0), (ox + 0.6, 0, bz1 + 3.5)], [0.22, 0.14, 0.06], 6)
    eb_bracket(p, (-fw / 2 + 0.2, -fd / 2 - 0.2, 8.2), 0, 2.0, 1.8, 0.85)
    eb_emblem(p, (0, -fd / 2 - 0.4, z + rise * 0.6), 0, 0.9)
    eb_planter(p, r, (fw / 2 - 1.0, -fd / 2 - 0.9, 5.0), 1.3, 0.8)
    p.mark("Npc", -3.8, 0.4, 0.3, math.pi / 2)
    return p


def eb_turret(p, r, cx, cy, rad, top, roofh, z0=-0.5, slots=(), runes=(), mat="Stone", blk=1.9, ch=1.15, flare=0.8, tip=True, row=0.95, sw=1.15, sharp=99.0):
    """round coursed-stone turret with a moulded corbel band, lancet slits, rune bands and a flared cone roof"""
    z = z0
    row = 0
    while z < top - 0.1:
        hh = min(ch, top - z)
        n = max(8, int(math.tau * rad / blk))
        for i in range(n):
            a = (i + 0.5 * (row % 2)) / n * math.tau
            p.box(mat if (i + row) % 5 else "StoneDark", (math.tau * rad / n - 0.06, 1.0, hh - 0.06), (cx + math.cos(a) * (rad - 0.45), cy + math.sin(a) * (rad - 0.45), z + hh / 2),
                  rz=a + math.pi / 2, bevel=0.1 if z < sharp else 0.0, jitter=0.03, rng=r)
        z += hh
        row += 1
    p.tube("StoneDark", [(cx, cy, z0), (cx, cy, top)], [rad - 0.7, rad - 0.7], 10)
    for zz in runes:
        p.tube("Rune", [(cx, cy, zz), (cx, cy, zz + 0.18)], [rad + 0.06, rad + 0.06], 16)
    p.tube("Timber", [(cx, cy, top - 0.1), (cx, cy, top + 0.4)], [rad + 0.55, rad + 0.55], 16)
    for i in range(10):
        a = i / 10 * math.tau
        p.box("StoneDark", (0.5, 0.9, 0.9), (cx + math.cos(a) * (rad + 0.15), cy + math.sin(a) * (rad + 0.15), top - 0.6), rz=a, bevel=0.08)
    for a, zz, hh in slots:
        f = a + math.pi / 2
        eb_lancet(p, (cx + math.cos(a) * (rad + 0.02), cy + math.sin(a) * (rad + 0.02), zz), f, 0.9, hh, mullion=False, fw=0.2)
    eb_cone(p, r, "Slate", cx, cy, top + 0.3, rad + 0.9, roofh, flare=flare, tip=tip, row=row, sw=sw)
    eb_cone_moss(p, r, cx, cy, top + 0.3, rad + 0.9, roofh, int(roofh * 0.8), flare)
    p.solid((rad * 1.75, rad * 1.75, top - z0), (cx, cy, (top + z0) / 2))
    p.solid((rad * 1.75, rad * 1.75, top - z0), (cx, cy, (top + z0) / 2), rz=math.pi / 4)


def eb_houseB(name):
    p, k = eb_house(name, 23, 11, 9, 1, horn=1.0, corners=((-1, -1), (1, -1), (-1, 1)), creep=(-1,))
    r, fw, fd, z, rise = k["r"], k["fw"], k["fd"], k["z"], k["rise"]
    cx, cy, rad = 11 / 2 + 1.2, 9 / 2 + 0.9, 2.7
    eb_turret(p, r, cx, cy, rad, z + 4.2, 9.5, slots=((0.2, 2.2, 2.4), (-0.6, 7.0, 2.6), (0.9, 10.4, 2.2), (2.6, 12.3, 1.8)), runes=(5.0, z + 3.4))
    eb_roots(p, r, cx + 1.2, cy + 1.2, 1, 1, h=4.0, s=1.15)
    eb_creeper(p, r, (cx + rad * 0.7, cy - rad * 0.75, 0.5), (cx + rad * 0.95, cy - rad * 0.35, z + 2), 0.75, 0.3, 0.4)
    eb_emblem(p, (0, -fd / 2 - 0.4, z + rise * 0.6), 0, 0.8)
    eb_bracket(p, (fw / 2 + 0.1, -fd / 2 + 1.2, 7.8), math.pi / 2, 1.8, 1.6, 0.8, glow="Spirit")
    p.mark("Npc", -3.0, 0.2, 0.3, math.pi / 2)
    return p


def eb_houseC(name):
    w, d = 12, 12
    p, k = eb_house(name, 37, w, d, 1, horn=0.9, corners=((-1, 1), (1, 1)), creep=(1,))
    r, fw, fd, z, rise = k["r"], k["fw"], k["fd"], k["z"], k["rise"]
    # front porch: plank deck on a stone kerb, bent-wood posts, a vine and wisteria lattice overhead
    y0, y1 = -d / 2 - 0.35, -d / 2 - 5.0
    x0, x1 = -w / 2 - 0.6, w / 2 + 0.6
    p.box("Stone", (x1 - x0 + 0.4, y0 - y1 + 0.2, 0.5), ((x0 + x1) / 2, (y0 + y1) / 2, 0.0), bevel=0.1)
    xx = x0
    while xx < x1 - 0.1:
        bw = min(r.uniform(0.9, 1.25), x1 - xx)
        p.box("Plank", (bw - 0.07, y0 - y1, 0.2), (xx + bw / 2, (y0 + y1) / 2, 0.3), bevel=0.04)
        xx += bw
    p.solid((x1 - x0, y0 - y1, 0.4), ((x0 + x1) / 2, (y0 + y1) / 2, 0.2))
    for i, xs in enumerate((x0 + 0.6, -0.6 - w / 5 - 1.9, -w / 5 + 1.9, x1 - 0.6)):
        if i in (1, 2):
            continue
        p.box("Stone", (1.4, 1.4, 0.5), (xs, y1 + 0.6, 0.6), bevel=0.12)
    posts = [x0 + 0.6, -w / 5 - 2.2, -w / 5 + 2.2, x1 - 0.6]
    for i, px in enumerate(posts):
        py = y1 + 0.6
        lean = (-1 if px < 0 else 1) * 0.35
        p.tube("Bark", [(px, py, 0.3), (px + lean * 0.3, py, 1.8), (px + lean, py + 0.1, 3.6), (px + lean * 0.4, py + 0.2, 4.9), (px - lean * 0.5, py + 0.4, 5.3)], [0.42, 0.34, 0.3, 0.28, 0.12], 7)
        p.box("Stone", (1.0, 1.0, 0.5), (px, py, 0.55), bevel=0.1)
        p.solid((0.8, 0.8, 4.8), (px, py, 2.7))
        for s in (-1, 1):
            if (s < 0 and i == 0) or (s > 0 and i == 3):
                continue
            p.tube("Bark", [(px + lean * 0.4, py + 0.2, 4.3), (px + s * 0.8, py + 0.2, 4.8), (px + s * 1.5, py + 0.2, 4.95)], [0.18, 0.13, 0.08], 5)
    p.beam("Timber", (x0, y1 + 0.6, 4.9), (x1, y1 + 0.6, 4.9), 0.4, 0.55)
    for k_ in range(9):
        xx = x0 + 0.3 + k_ * (x1 - x0 - 0.6) / 8
        p.beam("Timber", (xx, y0 + 0.2, 5.05), (xx, y1 - 0.2, 5.2), 0.28, 0.4)
        p.tube("Timber", [(xx, y1 - 0.2, 5.2), (xx, y1 - 0.65, 5.45), (xx, y1 - 0.7, 5.85)], [0.16, 0.12, 0.05], 5)
    for yy in (y0 - 1.4, y0 - 3.0):
        p.beam("Timber", (x0, yy, 5.32), (x1, yy, 5.32), 0.16, 0.2)
    for k_ in range(26):
        xx = r.uniform(x0, x1)
        yy = r.uniform(y1, y0)
        if k_ % 2:
            if abs(xx + w / 5) < 1.8:
                continue
            hh = r.uniform(1.8, 2.8)
            p.card("Wisteria", (xx, yy, 5.15 - hh / 2), hh * 0.32, hh, r.uniform(-0.6, 0.6), 0)
        else:
            p.card("Vine", (min(max(xx, x0 + 1.0), x1 - 1.0), min(max(yy, y1 + 0.9), y0 - 0.9), 5.45), r.uniform(1.4, 2.0), r.uniform(1.2, 1.8), r.uniform(0, 3), math.pi / 2 + r.uniform(-0.3, 0.3))
    for px in (x0 + 2.3, x1 - 2.3):
        eb_planter(p, r, (px, y1 + 1.4, 5.0), 1.3, 0.8)
    elantern(p, (-w / 5 - 2.2, y1 + 0.2, 3.7), 0.65)
    elantern(p, (-w / 5 + 2.2, y1 + 0.2, 3.7), 0.65)
    # built-in bench under the front window
    bx, by = w / 4, y0 - 0.85
    p.box("Plank", (3.6, 1.1, 0.22), (bx, by, 1.3), bevel=0.05)
    for s in (-1, 1):
        p.tube("Bark", [(bx + s * 1.55, by, 0.4), (bx + s * 1.6, by + 0.1, 1.0), (bx + s * 1.5, by, 1.4)], [0.25, 0.2, 0.22], 6)
        p.tube("Bark", [(bx + s * 1.75, by + 0.55, 0.4), (bx + s * 1.8, by + 0.45, 1.6), (bx + s * 1.95, by - 0.1, 2.0)], [0.16, 0.14, 0.08], 5)
    p.box("Plank", (3.4, 0.2, 0.5), (bx, by + 0.6, 2.05), rx=0.15, bevel=0.04)
    p.solid((3.6, 1.1, 1.0), (bx, by, 0.91))
    p.mark("Seat", bx - 0.85, by - 0.05, 1.41, 0.0)
    p.mark("Seat", bx + 0.85, by - 0.05, 1.41, 0.0)
    p.prop("EPPlant", x0 + 1.1, y0 - 0.9, 0.4, 0.3)
    p.prop("EPPlant", -w / 5 + 2.4, y0 - 1.0, 0.4, 1.3)
    p.marks[:] = [m for m in p.marks if m[0] != "Door"]
    p.mark("Door", -w / 5, y1 - 2.0, 0, 0)
    eb_emblem(p, (0, -fd / 2 - 0.4, z + rise * 0.6), 0, 0.8)
    for s in (-1, 1):
        eb_roots(p, r, s * (w / 2 + 0.2), -d / 2 + 0.6, s, 0.0, h=4.6, s=0.9)
    p.mark("Npc", -3.2, 1.0, 0.3, math.pi / 2)
    return p


def eb_houseD(name):
    w, d = 16, 11
    p, k = eb_house(name, 41, w, d, 2, horn=1.9, creep=())
    r, fw, fd, z, rise, half = k["r"], k["fw"], k["fd"], k["z"], k["rise"], k["half"]
    # front balcony on the top floor: plank slab on bark brackets, carved railing, a small leaf canopy
    bz = 5.0 + 4.6
    y0, y1 = -fd / 2 - 0.1, -fd / 2 - 2.4
    x0, x1 = -5.2, 5.2
    p.box("Timber", (x1 - x0 + 0.4, y0 - y1 + 0.2, 0.45), (0, (y0 + y1) / 2, bz - 0.1), bevel=0.06)
    xx = x0
    while xx < x1 - 0.1:
        bw = min(r.uniform(0.9, 1.3), x1 - xx)
        p.box("Plank", (bw - 0.07, y0 - y1, 0.18), (xx + bw / 2, (y0 + y1) / 2, bz + 0.2), bevel=0.03)
        xx += bw
    p.solid((x1 - x0 + 0.4, y0 - y1 + 0.2, 0.6), (0, (y0 + y1) / 2, bz))
    for xx in (x0 + 0.4, -1.9, 1.9, x1 - 0.4):
        p.tube("Bark", [(xx, y0 + 0.1, bz - 3.0), (xx, y0 - 0.4, bz - 1.6), (xx, y1 + 0.9, bz - 0.6), (xx, y1 + 0.3, bz - 0.2)], [0.3, 0.32, 0.3, 0.26], 6)
        p.tube("Timber", [(xx, y1 + 0.3, bz + 0.2), (xx, y1 + 0.3, bz + 2.1), (xx, y1 + 0.3, bz + 2.4)], [0.2, 0.18, 0.3], 6)
        p.box("Gold", (0.3, 0.3, 0.3), (xx, y1 + 0.3, bz + 2.6), rz=0.785, rx=0.6)
    for a, b, yy in (((x0, y1 + 0.3), (x1, y1 + 0.3), None), ((x0 + 0.2, y0), (x0 + 0.2, y1 + 0.3), None), ((x1 - 0.2, y0), (x1 - 0.2, y1 + 0.3), None)):
        p.beam("Timber", (a[0], a[1], bz + 2.1), (b[0], b[1], bz + 2.1), 0.26, 0.24)
        A, B = Vector((a[0], a[1], bz)), Vector((b[0], b[1], bz))
        L = (B - A).length
        n = int(L / 0.9)
        for i in range(n):
            q = A.lerp(B, (i + 0.5) / n)
            p.tube("Timber", [q + UP * 0.3, q + UP * 0.9, q + UP * 1.4, q + UP * 2.0], [0.08, 0.15, 0.1, 0.08], 5)
        for i in range(n - 1):
            q0, q1 = A.lerp(B, (i + 0.5) / n), A.lerp(B, (i + 1.5) / n)
            mid = (q0 + q1) / 2 + UP * 1.75
            p.beam("Timber", q0 + UP * 2.0, mid, 0.08, 0.08)
            p.beam("Timber", mid, q1 + UP * 2.0, 0.08, 0.08)
        p.beam("Timber", A + UP * 0.35, B + UP * 0.35, 0.18, 0.16)
    p.solid((x1 - x0, 0.3, 2.3), (0, y1 + 0.3, bz + 1.15))
    for s in (-1, 1):
        p.solid((0.3, y0 - y1, 2.3), (s * (x1 - 0.2), (y0 + y1) / 2, bz + 1.15))
    for k_ in range(10):
        p.card("FlowerPink" if k_ % 3 == 0 else "Vine", (r.uniform(x0, x1), y1 + 0.2, bz + r.uniform(-0.6, 0.2)), 1.4, r.uniform(1.0, 2.2), r.uniform(-0.3, 0.3), 0)
    eb_bracket(p, (x0 + 0.5, -fd / 2 - 0.1, bz + 4.2), 0, 1.7, 1.2, 0.7)
    eb_bracket(p, (x1 - 0.5, -fd / 2 - 0.1, bz + 4.2), 0, 1.7, 1.2, 0.7)
    # dormer on the right slope
    slope = math.atan2(rise, half)
    dy, dzb = -fd / 6, z + rise * 0.28
    dxo = half * (1 - 0.28)
    dw, dh = 3.4, 3.4
    for s in (-1, 1):
        p.box("Plaster", (2.6, 0.3, dh), (dxo - 0.9, dy + s * dw / 2, dzb + dh / 2))
    p.box("Plaster", (0.3, dw, dh), (dxo - 2.1, dy, dzb + dh / 2))
    eb_prism(p, "Plaster", [(-dw / 2, 0), (dw / 2, 0), (0, 1.9)], (dxo + 0.25, dy, dzb + dh), math.pi / 2, 0.3)
    eb_lancet(p, (dxo + 0.45, dy, dzb + 0.4), math.pi / 2, 1.4, 2.6)
    for s in (-1, 1):
        p.box("Timber", (0.35, 0.35, dh), (dxo + 0.35, dy + s * (dw / 2 - 0.1), dzb + dh / 2))
        a = Vector((dxo + 0.6, dy + s * (dw / 2 + 0.7), dzb + dh - 0.1))
        b = Vector((dxo + 0.6, dy, dzb + dh + 2.0))
        hb = (b - a).length
        for i in range(5):
            q = a.lerp(b, (i + 0.5) / 5)
            p.box("Slate", (3.4, hb / 5 * 1.4, 0.26), (q.x - 1.4, q.y, q.z + 0.15), rx=-s * math.atan2(2.1, dw / 2 + 0.7))
        p.beam("Timber", a, b, 0.25, 0.4)
    eb_horn(p, (dxo + 0.7, dy, dzb + dh + 2.1), (1, 0), 0.55)
    p.solid((3.0, dw + 0.4, dh + 1.8), (dxo - 0.8, dy, dzb + (dh + 1.8) / 2))
    # tall side chimney of pale stone on the left wall, capped with a leaf hood
    cx, cy = -w / 2 - 1.1, d / 4
    ztop = z + rise * 0.85
    zz = -0.4
    i = 0
    while zz < ztop:
        wd = 2.6 if zz < 4 else 2.0
        p.box("Stone" if i % 3 else "StoneDark", (wd, 2.2 if zz < 4 else 1.9, 1.0), (cx + r.uniform(-0.05, 0.05) - (0.25 if zz < 4 else 0), cy, zz + 0.5), bevel=0.12, jitter=0.04, rng=r)
        zz += 1.0
        i += 1
    p.tube("Rune", [(cx, cy, 9.8), (cx, cy, 10.0)], [1.25, 1.25], 4)
    p.box("Stone", (2.7, 2.5, 0.5), (cx, cy, zz + 0.25), bevel=0.1)
    for s in (-1, 1):
        p.box("StoneDark", (0.5, 2.0, 1.2), (cx + s * 0.8, cy, zz + 1.0), bevel=0.08)
    eb_prism(p, "Slate", [(-1.6, 0), (1.6, 0), (0, 1.5)], (cx, cy, zz + 1.55), 0, 2.4)
    p.smoke.append((cx, cy, zz + 1.4))
    p.solid((2.6, 2.2, zz + 0.4), (cx - 0.1, cy, zz / 2 - 0.2))
    eb_emblem(p, (0, -fd / 2 - 0.4, z + rise * 0.62), 0, 1.1)
    eb_creeper(p, r, (fw / 2 + 0.2, fd / 2 - 1.0, 4.6), (fw / 2 + 0.2, 1.0, z - 0.3), math.pi / 2, 0.34, 0.6)
    eb_planter(p, r, (fw / 2 - 1.0, -fd / 2 - 1.0, 5.0), 1.3, 0.8)
    p.mark("Npc", -4.6, 0.6, 0.3, math.pi / 2)
    p.mark("Npc", 1.0, 0.8, 9.6, math.pi)
    return p


def eb_houseE(name):
    w, d = 12, 10
    p, k = eb_house(name, 53, w, d, 3, horn=1.1, corners=((-1, -1), (-1, 1), (1, 1)), creep=(-1,))
    r, fw, fd, z, rise = k["r"], k["fw"], k["fd"], k["z"], k["rise"]
    # slim corner spire at the front right, corbelled off the stone storey
    cx, cy, rad = w / 2 + 0.9, -d / 2 - 0.7, 1.9
    p.tube("Bark", [(cx - 0.3, cy + 0.2, -0.4), (cx - 0.1, cy + 0.1, 2.0), (cx, cy, 4.0), (cx, cy, 5.6)], [1.4, 1.05, 1.2, 1.6], 9)
    for sd, a in ((-1, -2.4), (1, 0.6)):
        root(p, (cx, cy, 1.6), (math.cos(a), math.sin(a)), 3.0, 0.65, 9 + sd, drop=0.9)
    p.solid((2.2, 2.2, 5.5), (cx - 0.1, cy, 2.75))
    for i in range(6):
        p.tube("StoneDark", [(cx, cy, 4.8 + i * 0.25), (cx, cy, 5.05 + i * 0.25)], [1.0 + i * 0.18, 1.1 + i * 0.18], 12)
    eb_turret(p, r, cx, cy, rad, z + 2.0, 12.5, z0=6.4, slots=((-1.57, 8.0, 2.2), (0.0, 12.8, 2.2), (-0.8, 17.4, 2.2), (-1.57, 21.4, 2.0)), runes=(11.2, 20.0), mat="Ashlar", blk=2.2, ch=1.4, sharp=15.0)
    eb_emblem(p, (0, -fd / 2 - 0.4, z + rise * 0.6), 0, 0.85)
    eb_bracket(p, (-fw / 2 + 0.2, -fd / 2 - 0.2, 8.4), 0, 1.8, 1.7, 0.8)
    for s in (-1, 1):
        eb_vines(p, r, (s * (fw / 2 + 0.3), -fd / 2, 0), (s * (fw / 2 + 0.3), fd / 2, 0), 14.4, s * math.pi / 2, lo=1.2, hi=2.6)
    p.mark("Npc", -3.0, 0.6, 0.3, math.pi / 2)
    return p


# ---------------------------------------------------------------- shared helpers for the bespoke buildings

def eb_planks(p, r, cx, cy, z, R, rin=0.0, keep=None, bw=1.05, th=0.3, mat="Plank", col=True, seg=(1.6, 3.0)):
    """round plank floor with its top at z, clipped to radius R and open inside rin; keep(x, y) can veto a board"""
    n = int(2 * R / bw)
    y0 = -n * bw / 2
    for i in range(n):
        ya, yb = y0 + i * bw, y0 + (i + 1) * bw
        yc = (ya + yb) / 2
        near = min(abs(ya), abs(yb)) if ya * yb > 0 else 0.0
        hx = math.sqrt(max(0.0, R * R - max(abs(ya), abs(yb)) ** 2))
        if hx < 0.3:
            continue
        ivs = [(-hx, hx)]
        if rin and near < rin:
            hi = math.sqrt(rin * rin - near * near)
            ivs = [(-hx, -hi), (hi, hx)]
        for a, b in ivs:
            x = a
            run = None
            while x < b - 0.05:
                L = min(r.uniform(*seg), b - x)
                if b - x - L < 0.5:
                    L = b - x
                ok = keep is None or keep(cx + x + L / 2, cy + yc)
                if ok:
                    p.box(mat, (L - 0.06, bw - 0.07, th), (cx + x + L / 2, cy + yc, z - th / 2 + r.uniform(-0.015, 0.015)))
                    run = (run[0], x + L) if run else (x, x + L)
                if col and run and (not ok or x + L >= b - 0.05):
                    p.solid((run[1] - run[0], bw, th), (cx + (run[0] + run[1]) / 2, cy + yc, z - th / 2))
                    run = None
                x += L


def eb_place(p, sub, loc, rz):
    """merges a sub piece built in its own frame into p at loc turned by rz, with its colliders, marks, lights and props"""
    M = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, "Z")
    for mat, bm in sub.bms.items():
        b2 = bm.copy()
        bmesh.ops.transform(b2, matrix=M, verts=b2.verts)
        me = bpy.data.meshes.new("eb_tmp")
        b2.to_mesh(me)
        b2.free()
        p.bm(mat).from_mesh(me)
        bpy.data.meshes.remove(me)
    c, s = math.cos(rz), math.sin(rz)

    def tr(x, y, z):
        return (round(loc[0] + x * c - y * s, 4), round(loc[1] + x * s + y * c, 4), round(loc[2] + z, 4))
    for cx, cy, cz, sx, sy, sz, crz, cry in sub.col:
        p.col.append((*tr(cx, cy, cz), sx, sy, sz, round(crz + rz, 4), cry))
    for k, x, y, z, mrz in sub.marks:
        p.marks.append((k, *tr(x, y, z), mrz + rz))
    for n, x, y, z, prz in sub.props:
        p.props.append((n, *tr(x, y, z), prz + rz))
    p.lights += [tr(*l) for l in sub.lights]
    p.spirits += [tr(*l) for l in sub.spirits]
    p.smoke += [tr(*l) for l in sub.smoke]
    for d in (COLLIDERS, PROPS, MARKS):
        d.pop(sub.name, None)


def eb_bed(p, x, y, z, rz, cover="Cloth"):
    """elven bed with a carved root headboard at local +Y"""
    c, s = math.cos(rz), math.sin(rz)

    def at(a, b, h):
        return (x + a * c - b * s, y + a * s + b * c, z + h)
    p.box("Timber", (2.2, 3.8, 0.4), at(0, 0, 0.55), rz=rz, bevel=0.06)
    p.box("Plaster", (2.0, 3.5, 0.35), at(0, -0.05, 0.9), rz=rz, bevel=0.1)
    p.box(cover, (2.12, 2.3, 0.22), at(0, -0.6, 1.08), rz=rz, bevel=0.08)
    p.box("Plaster", (1.5, 0.75, 0.3), at(0, 1.3, 1.15), rz=rz, bevel=0.12)
    for a in (-1.0, 1.0):
        p.tube("Bark", [at(a, 1.8, 0), at(a, 1.85, 1.5), at(a * 0.8, 1.9, 2.3), at(a * 0.3, 1.9, 2.6)], [0.2, 0.18, 0.15, 0.1], 6)
        p.box("Timber", (0.25, 0.25, 0.8), at(a, -1.75, 0.4), rz=rz)
    p.box("Timber", (2.0, 0.18, 1.3), at(0, 1.85, 1.3), rz=rz)
    p.box("Gold", (0.3, 0.06, 0.45), at(0, 1.75, 1.75), rz=rz, ry=0.785)
    p.solid((2.3, 3.9, 1.15), at(0, 0, 0.58), rz)


def eb_table(p, x, y, z, rad=0.9, h=1.5, stools=(), mat="Plank"):
    p.tube("Bark", [(x, y, z), (x, y, z + 0.3), (x, y, z + h - 0.3), (x, y, z + h - 0.15)], [0.5, 0.3, 0.25, 0.45], 7)
    p.tube(mat, [(x, y, z + h - 0.2), (x, y, z + h)], [rad, rad], 12)
    p.solid((rad * 1.6, rad * 1.6, h), (x, y, z + h / 2))
    for a in stools:
        sx, sy = x + math.cos(a) * (rad + 0.8), y + math.sin(a) * (rad + 0.8)
        p.tube("Timber", [(sx, sy, z), (sx, sy, z + 0.85)], [0.32, 0.26], 7)
        p.tube("Plank", [(sx, sy, z + 0.85), (sx, sy, z + 1.0)], [0.45, 0.45], 9)
        p.solid((0.8, 0.8, 1.0), (sx, sy, z + 0.5))
        p.mark("Seat", sx, sy, z + 1.0, a + math.pi / 2)


def eb_shelf(p, x, y, z, rz, w=2.4, h=3.6, rows=(0.9, 1.9, 2.9), props=("EPFlasks", "EPBooks", "EPFlasks")):
    c, s = math.cos(rz), math.sin(rz)

    def at(a, b, hh):
        return (x + a * c - b * s, y + a * s + b * c, z + hh)
    for a in (-w / 2, w / 2):
        p.box("Timber", (0.18, 0.8, h), at(a, 0, h / 2), rz=rz)
    p.box("Timber", (w, 0.12, h), at(0, 0.38, h / 2), rz=rz)
    for i, hh in enumerate((0.15,) + tuple(rows) + (h,)):
        p.box("Plank", (w, 0.8, 0.12), at(0, 0, hh), rz=rz)
    for i, hh in enumerate(rows):
        if i < len(props) and props[i]:
            q = at(0, 0, hh + 0.06)
            p.prop(props[i], q[0], q[1], q[2], rz)
    p.tube("Timber", [at(-w / 2 - 0.1, 0, h), at(0, -0.1, h + 0.5), at(w / 2 + 0.1, 0, h)], [0.12, 0.16, 0.12], 5)
    p.solid((w + 0.2, 0.85, h), at(0, 0, h / 2), rz)


def eb_octroof(p, r, mat, cx, cy, z0, R0, z1, R1, sides=8, row=1.0, flare=0.0, rot=0.0):
    """sloped polygonal roof from corner radius R0 at z0 up to R1 at z1; flare lifts the lowest rows into an upturned eave"""
    half = math.pi / sides
    a0, a1 = R0 * math.cos(half), R1 * math.cos(half)
    phi = math.atan2(a0 - a1, z1 - z0)
    L = math.hypot(a0 - a1, z1 - z0)
    rows = max(2, int(L / row))
    for k in range(sides):
        fa = rot + k * math.tau / sides - math.pi / 2
        n = Vector((math.cos(fa), math.sin(fa), 0))
        t = Vector((-n.y, n.x, 0))
        for i in range(rows):
            u = (i + 0.5) / rows
            ap = a0 + (a1 - a0) * u
            zz = z0 + (z1 - z0) * u
            lift = flare * max(0.0, 0.3 - u) / 0.3
            tilt = phi + lift * 0.5
            chord = 2 * ap * math.tan(half) + 0.2
            m = 2 if chord < 4 else 3
            xs = sorted([r.uniform(-0.25, 0.25) + chord * j / m - chord / 2 for j in range(1, m)])
            xs = [-chord / 2] + xs + [chord / 2]
            for xa, xb in zip(xs, xs[1:]):
                q = Vector((cx, cy, zz + 0.25 + lift * 0.45)) + n * (ap + lift * 0.2) + t * (xa + xb) / 2
                p.box(mat, (xb - xa + 0.12, 0.3, L / rows * 1.5), q, rz=fa + math.pi / 2, rx=-tilt)
        c0 = Vector((cx + math.cos(fa + half) * R0, cy + math.sin(fa + half) * R0, z0 + 0.4))
        c1 = Vector((cx + math.cos(fa + half) * R1, cy + math.sin(fa + half) * R1, z1 + 0.4))
        p.beam("Timber", c0, c1, 0.38, 0.45)
        if flare:
            eb_eave_tip(p, c0, (math.cos(fa + half), math.sin(fa + half)), 0.6 + flare * 0.35)


def eb_octcol(p, cx, cy, z0, R0, z1, R1, sides=8, rot=0.0):
    """one tilted collider slab per face of an eb_octroof"""
    half = math.pi / sides
    a0, a1 = R0 * math.cos(half), R1 * math.cos(half)
    phi = math.atan2(a0 - a1, z1 - z0)
    L = math.hypot(a0 - a1, z1 - z0)
    for k in range(sides):
        fa = rot + k * math.tau / sides - math.pi / 2
        q = Vector((cx, cy, (z0 + z1) / 2 + 0.3)) + Vector((math.cos(fa), math.sin(fa), 0)) * (a0 + a1) / 2
        p.solid((L, (a0 + a1) * math.tan(half) + 0.3, 0.4), q, fa, math.pi / 2 - phi)


def eb_staves(p, r, cx, cy, rad, h, n, gap=None, thick=1.0, mats=("Bark", "BarkDark"), rough=1.0, skirt=0.0):
    """a ring of tall bark staves (a hollow living trunk wall); gap = (angle, number of staves left out)"""
    out = []
    for i in range(n):
        a = (i + 0.5) / n * math.tau + (gap[0] if gap else 0)
        if gap and (i < gap[1] / 2 or i >= n - gap[1] / 2):
            continue
        hh = h + r.uniform(-0.3, 1.4) * rough
        w = math.tau * rad / n + 0.12
        c = Vector((cx + math.cos(a) * rad, cy + math.sin(a) * rad, 0))
        p.box(mats[i % len(mats)] if r.random() > 0.2 else mats[0], (w, thick + r.uniform(-0.1, 0.25), hh), c + UP * (hh / 2 - 0.4), rz=a + math.pi / 2, rx=r.uniform(-0.03, 0.03) * rough, bevel=0.12)
        if skirt:
            p.box(mats[0], (w + 0.2, thick + skirt, 1.4 + r.uniform(0, 1.2)), c + Vector((math.cos(a), math.sin(a), 0)) * skirt / 2 + UP * 0.4, rz=a + math.pi / 2, rx=-0.12, bevel=0.15)
        out.append(a)
    return out


# ---------------------------------------------------------------- 6 root house (apothecary in a hollow giant stump)

def eb_roothouse(name):
    p = EPiece(name)
    r = random.Random(61)
    R, H = 6.5, 9.0
    front = -math.pi / 2
    angles = eb_staves(p, r, 0, 0, R, H, 26, gap=(front, 2), thick=1.1, mats=("Bark", "BarkDark", "Bark"))
    for k, a in enumerate(angles):
        if k % 3 == 1 or r.random() < 0.25:
            hh = r.uniform(2.0, 4.5)
            w_ = math.tau * R / 26 + 0.1
            c = Vector((math.cos(a) * (R + 0.05), math.sin(a) * (R + 0.05), H + 0.2))
            jag = [(-w_ / 2, 0), (w_ / 2, 0), (w_ / 2, hh * r.uniform(0.5, 0.8)), (w_ * r.uniform(-0.2, 0.3), hh), (-w_ / 2, hh * r.uniform(0.3, 0.7))]
            eb_prism(p, "Bark" if k % 2 else "BarkDark", jag, c, a + math.pi / 2, 1.0)
            if r.random() < 0.6:
                p.tube("Moss", [c + UP * hh * 0.45 + Vector((math.cos(a), math.sin(a), 0)) * 0.5, c + UP * hh * 0.5 + Vector((math.cos(a), math.sin(a), 0)) * 0.55], [0.45, 0.3], 6)
    eb_ringcol(p, 0, 0, 0, R, H + 0.4, n=26, thick=1.3, gap=(front, 0.25))
    # pointed door: carved pale-bark arch over the gap, lintel fill above it
    dw = 2 * (R - 0.55) * math.sin(math.tau / 26)
    prof = eb_arch(dw + 0.3, 5.9, 2.4)
    cut = [(-dw / 2 - 0.4, 3.4)] + [pt for pt in prof[1:-1] if pt[1] >= 3.4] + [(dw / 2 + 0.4, 3.4), (dw / 2 + 0.4, H + 0.6), (-dw / 2 - 0.4, H + 0.6)]
    eb_prism(p, "Bark", cut, (0, -R + 0.05, 0), 0, 1.0)
    eb_polyline(p, "BarkPale", (0, -R - 0.55, 0), 0, prof, 0, 0.45, 0.5)
    eb_polyline(p, "BarkPale", (0, -R - 0.55, 0), 0, eb_arch(dw + 1.5, 6.8, 2.9), 0, 0.3, 0.35)
    p.solid((dw + 1.0, 1.4, H + 0.6 - 5.4), (0, -R, (H + 0.6 + 5.4) / 2))
    eb_prism(p, "Plank", eb_arch(2.6, 5.0, 1.8), (-dw / 2 - 0.15, -R + 2.0, 0.3), math.pi / 2, 0.22)
    p.solid((0.3, 2.6, 5.0), (-dw / 2 - 0.15, -R + 2.0, 2.8))
    p.box("Plank", (dw + 1.2, 2.0, 0.3), (0, -R - 0.2, 0.15), bevel=0.06)
    # flared roots between the staves, bracket fungi climbing the trunk, glowing moss
    for k in range(13):
        a = front + 0.62 + k * (math.tau - 1.24) / 12 + r.uniform(-0.08, 0.08)
        big = k % 2 == 0
        d = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-d.y, d.x, 0))
        st = d * (R + 0.25)
        L = r.uniform(4.0, 5.5) if big else r.uniform(2.4, 3.4)
        h0 = r.uniform(4.0, 5.5) if big else r.uniform(2.2, 3.0)
        wob = r.uniform(-0.6, 0.6)
        pts = [st + UP * (h0 + 1.2), st + d * 0.2 + UP * h0, st + d * L * 0.25 + side * wob * 0.3 + UP * h0 * 0.45, st + d * L * 0.55 + side * wob + UP * h0 * 0.12, st + d * L * 0.85 + side * wob * 1.2 + UP * 0.0, st + d * L * 1.05 + side * wob * 1.3 - UP * 0.6]
        rr = 1.25 if big else 0.8
        p.tube("Bark" if k % 3 else "BarkDark", pts, [rr * 0.5, rr, rr * 0.85, rr * 0.62, rr * 0.4, rr * 0.2], 8)
        if big:
            q = st + d * L * 0.4
            p.solid((L * 0.7, rr * 1.6, h0 * 0.5), (q.x, q.y, h0 * 0.25), a)
            p.tube("Moss", [pts[2] + UP * rr * 0.7 - d * 0.3, pts[2] + UP * rr * 0.8 + d * 0.5], [0.5, 0.35], 6)
    for k in range(9):
        a = r.uniform(0, math.tau)
        if abs((a - front + math.pi) % math.tau - math.pi) < 0.6:
            continue
        zz = r.uniform(2.0, 7.5)
        q = Vector((math.cos(a), math.sin(a), 0)) * (R + 0.6)
        rr = r.uniform(0.6, 1.1)
        p.tube("BarkPale", [(q.x, q.y, zz), (q.x, q.y, zz + 0.22), (q.x, q.y, zz + 0.32)], [rr, rr * 0.9, rr * 0.5], 9)
        p.tube("Spirit", [(q.x, q.y, zz - 0.05), (q.x, q.y, zz)], [rr * 0.85, rr * 0.85], 9)
    for k in range(5):
        a = front + 0.9 + k * 1.1
        p.spirit((math.cos(a) * (R + 1.2), math.sin(a) * (R + 1.2), 3.0))
    # round windows inside and out
    for a in (front + 1.05, front - 1.05, 0.0, math.pi, math.pi / 2 + 0.35):
        f = a + math.pi / 2
        eb_rosette(p, (math.cos(a) * (R + 0.6), math.sin(a) * (R + 0.6), 4.6), f, 0.95)
        circ = [(math.cos(k / 10 * math.tau) * 0.85, math.sin(k / 10 * math.tau) * 0.85) for k in range(10)]
        eb_prism(p, "Glow", circ, (math.cos(a) * (R - 0.6), math.sin(a) * (R - 0.6), 4.6), f + math.pi, 0.08)
    # roof: bell-flared leaf shingles, moss, vines dripping off the eave, a crooked stone chimney
    eb_cone(p, r, "Slate", 0, 0, H + 0.2, R + 1.3, 9.5, row=1.0, flare=0.9)
    for k in range(3):
        rr, hh = (R + 1.6) * (1 - k / 3), 3.0
        p.solid((rr * 1.5, rr * 1.5, hh), (0, 0, H + 0.4 + k * 3 + hh / 2))
        p.solid((rr * 1.5, rr * 1.5, hh), (0, 0, H + 0.4 + k * 3 + hh / 2), math.pi / 4)
    eb_cone_moss(p, r, 0, 0, H + 0.2, R + 1.3, 9.5, 22, 0.9)
    for k in range(30):
        a = k / 30 * math.tau + r.uniform(-0.05, 0.05)
        if r.random() < 0.35 or abs((a - front + math.pi) % math.tau - math.pi) < 0.25:
            continue
        hh = r.uniform(1.4, 3.6)
        q = Vector((math.cos(a), math.sin(a), 0)) * (R + 2.6)
        p.card("Vine", (q.x, q.y, H + 0.3 - hh / 2), hh * 0.55, hh, a + math.pi / 2, 0)
    hx, hy = math.cos(math.pi / 2 + 1.0) * (R - 1.6), math.sin(math.pi / 2 + 1.0) * (R - 1.6)
    zz = 0.3
    i = 0
    while zz < 17.0:
        lean = max(0.0, zz - 14.0) * 0.18
        p.box("Stone" if i % 3 else "StoneDark", (1.7 if zz > 3 else 3.2, 1.7 if zz > 3 else 1.6, 0.9), (hx + lean, hy, zz + 0.45), rz=1.0, bevel=0.1, jitter=0.04, rng=r)
        zz += 0.9
        i += 1
    p.box("Stone", (2.1, 2.1, 0.4), (hx + 0.55, hy, zz + 0.2), rz=1.0, bevel=0.1)
    p.smoke.append((hx + 0.6, hy, zz + 0.8))
    p.solid((3.2, 1.8, 3.0), (hx, hy, 1.8), 1.0)
    p.solid((1.7, 1.7, 14.0), (hx, hy, 10.0), 1.0)
    # interior: plank floor, hearth with a brewing cauldron, counter, shelves of flasks, bed, table, herbs
    p.tube("Timber", [(0, 0, -0.1), (0, 0, 0.0)], [R - 0.4, R - 0.4], 16)
    eb_planks(p, r, 0, 0, 0.3, R - 0.4)
    p.solid((dw + 0.6, 1.6, 0.3), (0, -R, 0.15))
    p.box("Stone", (3.4, 1.8, 0.4), (hx, hy, 0.5), rz=1.0, bevel=0.1)
    for s in (-1, 1):
        p.box("Stone", (0.8, 1.5, 2.4), (hx + math.cos(1.0) * s * 1.3, hy + math.sin(1.0) * s * 1.3, 1.6), rz=1.0, bevel=0.1)
    p.box("Stone", (3.6, 1.7, 0.6), (hx, hy, 3.0), rz=1.0, bevel=0.1)
    cxx, cyy = hx + math.cos(1.0 - math.pi / 2) * 1.0, hy + math.sin(1.0 - math.pi / 2) * 1.0
    p.tube("StoneDark", [(cxx, cyy, 0.6), (cxx, cyy, 0.9), (cxx, cyy, 1.9), (cxx, cyy, 2.2)], [0.6, 0.95, 0.95, 0.85], 10)
    p.tube("Spirit", [(cxx, cyy, 2.0), (cxx, cyy, 2.12)], [0.78, 0.78], 10)
    p.box("Glow", (1.0, 0.8, 0.5), (cxx, cyy, 0.7))
    p.fires.append((cxx, cyy, 0.8))
    p.spirit((cxx, cyy, 2.6))
    p.solid((2.0, 2.0, 2.2), (cxx, cyy, 1.4))
    # counter facing the door
    cy0 = 0.6
    p.box("Timber", (4.6, 1.1, 1.3), (0.6, cy0, 0.95), bevel=0.08)
    p.box("Plank", (5.0, 1.4, 0.22), (0.6, cy0, 1.71), bevel=0.06)
    for k in range(4):
        eb_prism(p, "BarkPale", eb_leaf(0.6, 0.95), (-1.0 + k * 1.05, cy0 - 0.58, 0.55), 0, 0.08)
    p.solid((5.0, 1.4, 1.82), (0.6, cy0, 0.91))
    p.mark("Counter", 0.6, cy0, 1.82, 0)
    p.mark("Npc", 0.8, cy0 + 1.7, 0.3, 0)
    p.prop("EPFlasks", -0.6, cy0, 1.82, 0.1)
    p.prop("EPLamp", 2.4, cy0 + 0.1, 1.82, 0)
    p.prop("EPBooks", 1.3, cy0 + 0.2, 1.82, 0.3)
    for a in (0.15, -0.55, math.pi - 0.15, math.pi + 0.55):
        x, y = math.cos(a) * (R - 1.05), math.sin(a) * (R - 1.05)
        eb_shelf(p, x, y, 0.3, a - math.pi / 2 + math.pi, w=2.2)
    eb_bed(p, math.cos(math.pi / 2 - 0.55) * (R - 2.2), math.sin(math.pi / 2 - 0.55) * (R - 2.2), 0.3, -0.55)
    eb_table(p, 3.0, -3.0, 0.3, 0.85, 1.5, stools=(math.pi * 0.25, math.pi * 1.15))
    p.prop("EPLamp", 3.0, -3.0, 1.8, 0)
    p.prop("EPBarrel", -3.6, -3.0, 0.3, 0)
    p.prop("EPCrate", -4.3, -1.3, 0.3, 0.3)
    p.prop("EPPlant", 1.5, -4.8, 0.3, 0)
    # rafters, a ring beam and herbs drying under the roof
    for k in range(8):
        a = k / 8 * math.tau + 0.2
        p.beam("Timber", (math.cos(a) * (R - 0.6), math.sin(a) * (R - 0.6), H - 0.4), (math.cos(a) * 0.4, math.sin(a) * 0.4, H + 8.3), 0.35, 0.45)
    for k in range(10):
        a = k / 10 * math.tau
        b = (k + 1) / 10 * math.tau
        p.beam("Timber", (math.cos(a) * (R - 0.75), math.sin(a) * (R - 0.75), H - 0.6), (math.cos(b) * (R - 0.75), math.sin(b) * (R - 0.75), H - 0.6), 0.35, 0.4)
    for k, a in enumerate((0.4, 1.3, 2.4, 3.3, 4.3, 5.3)):
        x, y = math.cos(a) * (R - 0.75), math.sin(a) * (R - 0.75)
        p.prop("EPHerbs", x, y, H - 0.8, a + math.pi / 2)
    p.box("Cloth", (3.6, 3.0, 0.05), (0.4, -2.0, 0.33), rz=0.2)
    p.box("Gold", (3.0, 2.4, 0.05), (0.4, -2.0, 0.35), rz=0.2)
    p.box("Cloth", (2.4, 1.8, 0.05), (0.4, -2.0, 0.37), rz=0.2)
    elantern(p, (0, -0.8, 6.4), 0.9, chain=2.0, glow="Spirit")
    # outside: lantern bracket, potion sign, steps of root, a herb bundle by the door
    eb_bracket(p, (-dw / 2 - 1.2, -R - 0.6, 6.6), 0, 1.4, 1.6, 0.8)
    sx = dw / 2 + 1.3
    p.beam("Timber", (sx, -R - 0.5, 6.8), (sx + 0.1, -R - 2.6, 6.8), 0.22, 0.26)
    for s in (-1, 1):
        p.box("Gold", (0.06, 0.06, 0.9), (sx, -R - 1.6 + s * 0.8, 6.3))
    p.box("Timber", (0.18, 2.0, 1.5), (sx, -R - 1.6, 5.2), bevel=0.05)
    for f in (math.pi / 2, -math.pi / 2):
        nx = 0.1 if f > 0 else -0.1
        eb_prism(p, "Spirit", [(-0.2, 0), (0.2, 0), (0.45, 0.35), (0.45, 0.75), (0.15, 0.95), (0.15, 1.15), (-0.15, 1.15), (-0.15, 0.95), (-0.45, 0.75), (-0.45, 0.35)], (sx + nx, -R - 1.6, 4.65), f, 0.04)
    p.prop("EPPlant", -dw / 2 - 1.6, -R - 1.5, 0, 0.4)
    p.mark("Door", 0, -R - 3.2, 0, 0)
    return p


# ---------------------------------------------------------------- 7 treetop pod

def eb_pod(name):
    p = EPiece(name)
    r = random.Random(71)
    R, H = 4.2, 5.2
    front = -math.pi / 2
    p.tube("Timber", [(0, 0, -0.45), (0, 0, -0.05)], [R + 0.05, R + 0.15], 18)
    eb_planks(p, r, 0, 0, 0.25, R - 0.2, bw=0.95, seg=(1.4, 2.6))
    angles = eb_staves(p, r, 0, 0, R - 0.35, H, 22, gap=(front, 3), thick=0.5, mats=("Plank", "Plank", "Timber"), rough=0.25)
    eb_ringcol(p, 0, 0, 0.2, R - 0.35, H, n=22, thick=0.7, gap=(front, 0.43))
    for zz in (0.6, H - 0.4):
        for a in angles:
            p.box("Timber", (math.tau * (R - 0.05) / 22 + 0.08, 0.3, 0.35), (math.cos(a) * (R - 0.05), math.sin(a) * (R - 0.05), zz), rz=a + math.pi / 2)
    dw = 2 * (R - 0.6) * math.sin(1.5 * math.tau / 22)
    cut = [(-dw / 2 - 0.3, 3.6)] + [pt for pt in eb_arch(dw, 4.7, 1.6)[1:-1] if pt[1] >= 3.6] + [(dw / 2 + 0.3, 3.6), (dw / 2 + 0.3, H + 0.3), (-dw / 2 - 0.3, H + 0.3)]
    eb_prism(p, "Plank", cut, (0, -R + 0.4, 0), 0, 0.5)
    eb_polyline(p, "Timber", (0, -R + 0.05, 0.2), 0, eb_arch(dw + 0.3, 4.6, 1.6), 0, 0.32, 0.4)
    p.solid((dw + 0.8, 0.8, H + 0.5 - 4.5), (0, -R + 0.4, (H + 0.5 + 4.5) / 2))
    eb_prism(p, "Gold", eb_leaf(0.55, 0.8), (0, -R - 0.05, 4.55), 0, 0.1)
    for a in (0.0, math.pi, math.pi / 2):
        eb_rosette(p, (math.cos(a) * (R + 0.05), math.sin(a) * (R + 0.05), 2.9), a + math.pi / 2, 0.75)
        circ = [(math.cos(k / 10 * math.tau) * 0.7, math.sin(k / 10 * math.tau) * 0.7) for k in range(10)]
        eb_prism(p, "Glow", circ, (math.cos(a) * (R - 0.7), math.sin(a) * (R - 0.7), 2.9), a - math.pi / 2, 0.06)
    eb_cone(p, r, "Slate", 0, 0, H - 0.1, 4.45, 5.6, row=0.85, flare=0.45)
    eb_cone_moss(p, r, 0, 0, H - 0.1, 4.45, 5.6, 10, 0.45)
    for k in range(18):
        a = k / 18 * math.tau
        if r.random() < 0.4 or abs((a - front + math.pi) % math.tau - math.pi) < 0.45:
            continue
        hh = r.uniform(1.0, 2.4)
        p.card("Vine", (math.cos(a) * 4.7, math.sin(a) * 4.7, H - 0.1 - hh / 2), hh * 0.55, hh, a + math.pi / 2, 0)
    for k in range(3):
        rr, hh = 4.4 * (1 - k / 3), 1.9
        p.solid((rr * 1.45, rr * 1.45, hh), (0, 0, H + 0.2 + k * hh + hh / 2))
    eb_bracket(p, (dw / 2 + 0.55, -R + 0.1, 4.3), 0, 0.55, 1.2, 0.6)
    eb_bed(p, -1.4, 1.5, 0.25, math.pi / 2 + 0.5)
    eb_table(p, 2.0, 0.6, 0.25, 0.65, 1.4, stools=(-math.pi * 0.6,))
    p.prop("EPLamp", 2.0, 0.6, 1.65, 0)
    p.prop("EPChest", 0.3, 3.1, 0.25, 0.1)
    p.box("Cloth", (2.4, 2.0, 0.05), (0.2, -1.2, 0.28), rz=0.3)
    p.box("Gold", (1.9, 1.5, 0.05), (0.2, -1.2, 0.3), rz=0.3)
    elantern(p, (0.3, -0.5, H - 1.1), 0.55, chain=0.7)
    p.mark("Npc", 0.8, -1.0, 0.25, 0.4)
    p.mark("Door", 0, -R - 2.0, 0, 0)
    return p


# ---------------------------------------------------------------- 8 tree house

def eb_hut(name):
    """small plank hut for a tree platform, built in its own frame (door at -Y, floor top z=0.25)"""
    p = EPiece(name)
    r = random.Random(81)
    w, d, H = 5.4, 4.6, 5.0
    p.box("Timber", (w + 0.2, d + 0.2, 0.3), (0, 0, 0.1))
    for i in range(int((d - 0.4) / 0.95)):
        p.box("Plank", (w - 0.6, 0.88, 0.2), (0, -d / 2 + 0.7 + i * 0.95, 0.35))
    p.solid((w, d, 0.45), (0, 0, 0.22))
    corners = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    for i in range(4):
        a, b = Vector((*corners[i], 0)), Vector((*corners[(i + 1) % 4], 0))
        t = (b - a).normalized()
        L = (b - a).length
        ang = math.atan2(t.y, t.x)
        u = 0.0
        while u < L - 0.05:
            bw = min(r.uniform(0.7, 0.95), L - u)
            mid = a + t * (u + bw / 2)
            if i == 0 and abs(mid.x) < 1.45:
                p.box("Plank", (bw - 0.05, 0.35, H - 4.6), (mid.x, mid.y, 4.6 + (H - 4.6) / 2 + 0.2), rz=ang)
            else:
                p.box("Plank", (bw - 0.05, 0.35 + r.uniform(0, 0.1), H + r.uniform(-0.1, 0.15)), (mid.x, mid.y, H / 2 + 0.2), rz=ang, rx=r.uniform(-0.02, 0.02))
            u += bw
        m = (a + b) / 2
        if i == 0:
            for s in (-1, 1):
                p.solid(((L - 2.9) / 2, 0.5, H), (s * (2.9 / 2 + (L - 2.9) / 4), m.y, H / 2 + 0.2))
            p.solid((2.9, 0.5, H - 4.6), (0, m.y, 4.6 + (H - 4.6) / 2 + 0.2))
        else:
            p.solid((L + 0.4, 0.5, H), (m.x, m.y, H / 2 + 0.2), ang)
    for x, y in corners:
        p.tube("Bark", [(x, y, 0.0), (x, y, H + 0.4)], [0.3, 0.26], 7)
    for zz in (0.5, H + 0.15):
        for sy in (-1, 1):
            p.box("Timber", (w + 0.5, 0.4, 0.4), (0, sy * d / 2, zz))
        for sx in (-1, 1):
            p.box("Timber", (0.4, d + 0.5, 0.4), (sx * w / 2, 0, zz))
    eb_polyline(p, "Timber", (0, -d / 2 - 0.12, 0.2), 0, eb_arch(2.8, 4.7, 1.4), 0, 0.3, 0.35)
    eb_lancet(p, (w / 2 + 0.15, 0.2, 1.6), math.pi / 2, 1.2, 2.2)
    eb_lancet(p, (-w / 2 - 0.15, -0.6, 1.6), -math.pi / 2, 1.2, 2.2)
    rise = 3.2
    z = H + 0.35
    for e in (-1, 1):
        y = e * (d / 2 - 0.15)
        eb_prism(p, "Plank", [(-w / 2, 0), (w / 2, 0), (0, rise)][::(-1 if e > 0 else 1)], (0, y, z), 0, 0.35)
    eb_rosette(p, (0, -d / 2 - 0.35, z + 1.2), 0, 0.6, rune=False)
    big = (w + 1.6) / 2
    slope = math.atan2(rise + 0.3, big)
    Lr = math.hypot(big, rise + 0.3)
    for s in (-1, 1):
        rows = 4
        for i in range(rows):
            t = (i + 0.5) / rows
            yy = -d / 2 - 1.0
            while yy < d / 2 + 0.95:
                sl = min(r.uniform(1.0, 1.8), d / 2 + 1.0 - yy)
                p.box("Slate", (Lr / rows * 1.45, sl - 0.08, 0.24), (s * big * (1 - t), yy + sl / 2, z - 0.25 + (rise + 0.3) * t + 0.3), ry=s * slope)
                yy += sl
        p.solid((Lr, d + 2.0, 0.35), (s * big / 2, 0, z + (rise + 0.3) / 2), 0.0, s * slope)
        for e in (-1, 1):
            p.beam("Timber", (s * big, e * (d / 2 + 1.05), z - 0.1), (0, e * (d / 2 + 1.05), z + rise + 0.4), 0.3, 0.55)
            eb_eave_tip(p, (s * big, e * (d / 2 + 1.05), z - 0.05), (s, 0), 0.9)
    for e in (-1, 1):
        eb_horn(p, (0, e * (d / 2 + 1.0), z + rise + 0.55), (0, e), 0.7)
    eb_moss(p, r, 0, big, -d / 2, d / 2, z - 0.3, rise + 0.3, 6)
    eb_bed(p, 0.8, 0.6, 0.45, math.pi / 2)
    p.prop("EPChest", -1.8, 1.5, 0.45, 0)
    p.prop("EPLamp", -1.9, 1.5, 1.85, 0)
    elantern(p, (0, -0.4, H - 0.6), 0.5, chain=0.4)
    p.mark("Npc", -1.2, -0.8, 0.45, 0.5)
    return p


def eb_treehouse(name):
    p = EPiece(name)
    r = random.Random(83)
    deck, R, rin = 12.0, 8.6, 2.45
    # living trunk with a root flare, branches and a gold-green canopy
    prof = [(-1.0, 3.6), (0.5, 3.1), (2.0, 2.6), (5.0, 2.3), (9.0, 2.2), (14.0, 2.05), (19.0, 1.8), (24.0, 1.5), (29.0, 1.1), (34.0, 0.6)]
    pts = [Vector((math.sin(z * 0.11) * 0.5 * max(0, z - 13) / 20, math.cos(z * 0.13) * 0.3 * max(0, z - 13) / 20, z)) for z, _ in prof]
    p.tube("Bark", pts, [rr for _, rr in prof], 16)
    for k in range(6):
        a = 0.5 + k * 0.6
        eb_root(p, r, (math.cos(a) * 2.4, math.sin(a) * 2.4), (math.cos(a), math.sin(a)), r.uniform(4.0, 5.4), r.uniform(3.0, 4.2), r.uniform(1.1, 1.4), col=True)
    p.solid((4.2, 4.2, 34.0), (0, 0, 17.0))
    p.solid((4.2, 4.2, 34.0), (0, 0, 17.0), math.pi / 4)
    tips = []
    for k in range(7):
        a = k / 7 * math.tau + r.uniform(-0.3, 0.3)
        zb = r.uniform(19.0, 28.0)
        L = r.uniform(8.0, 12.0) * (1.1 if zb < 22 else 0.8)
        d = Vector((math.cos(a), math.sin(a), 0))
        b0 = Vector((0, 0, zb))
        b1 = b0 + d * L * 0.45 + UP * L * 0.35
        b2 = b0 + d * L + UP * L * 0.45
        p.tube("Bark", [b0, b1, b2], [1.0, 0.6, 0.18], 8)
        side = Vector((-d.y, d.x, 0))
        for sd in (-1, 1):
            c = b1 + side * sd * L * 0.35 + UP * L * 0.3
            p.tube("Bark", [b1, b1.lerp(c, 0.5) + UP * 0.6, c], [0.45, 0.3, 0.1], 6)
            tips.append(c)
        tips.append(b2)
    tips.append(Vector((0, 0, 35.5)))
    for c in tips:
        for i in range(16):
            q = c + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.6))).normalized() * r.uniform(0.5, 4.2)
            s = r.uniform(4.0, 6.5)
            p.card("LeavesGold" if r.random() < 0.28 else ("LeavesDeep" if r.random() < 0.3 else "Leaves"), q, s, s, r.uniform(0, math.tau), r.uniform(-1.2, 0.4))
    for c in tips[1:10:3]:
        elantern(p, tuple(c - UP * 3.2), 0.6, chain=2.0, glow="Spirit")
    # spiral stair around the trunk: 24 treads, 0.5 rise, arriving flush with the deck
    a0, da, nT = -math.pi / 2 - 0.3, 0.3, 24
    ri, ro = rin - 0.15, 5.1
    for i in range(nT):
        a = a0 + i * da
        zt = 0.5 * (i + 1)
        rm = (ri + ro) / 2
        q = Vector((math.cos(a) * rm, math.sin(a) * rm, zt - 0.15))
        p.box("Plank", (ro - ri, da * rm * 1.35, 0.3), q, rz=a, bevel=0.05)
        p.solid((ro - ri, da * rm * 1.3, 0.3), q, a)
        p.beam("Timber", (math.cos(a) * (ri + 0.2), math.sin(a) * (ri + 0.2), zt - 1.6), (math.cos(a) * (ro - 0.4), math.sin(a) * (ro - 0.4), zt - 0.3), 0.2, 0.25)
        if i % 2 == 0 and i < nT - 1:
            po = Vector((math.cos(a) * (ro - 0.15), math.sin(a) * (ro - 0.15), zt))
            p.tube("Bark", [po, po + UP * 2.3], [0.16, 0.13], 6)
            if i + 2 < nT:
                a2 = a + 2 * da
                po2 = Vector((math.cos(a2) * (ro - 0.15), math.sin(a2) * (ro - 0.15), zt + 1.0))
                for hh in (1.1, 2.15):
                    p.beam("Rope", po + UP * hh, po2 + UP * hh, 0.1)
                m = (po + po2) / 2 + UP * 1.1
                p.solid(((po2 - po).length, 0.25, 2.2), (m.x, m.y, m.z), math.atan2(po2.y - po.y, po2.x - po.x), -math.atan2(po2.z - po.z, (po2 - po).xy.length))
    hole0, hole1 = a0 + 15.5 * da, a0 + 22.5 * da

    def inhole(x, y):
        rr = math.hypot(x, y)
        a = (math.atan2(y, x) - hole0) % math.tau
        return rr < 5.3 and a < hole1 - hole0

    # round deck with a rim, posts on the ground outside the stair, braces and a railing
    eb_planks(p, r, 0, 0, deck, R, rin=rin, keep=lambda x, y: not inhole(x, y), bw=1.1)
    for k in range(24):
        a, b = k / 24 * math.tau, (k + 1) / 24 * math.tau
        p.beam("Timber", (math.cos(a) * R, math.sin(a) * R, deck - 0.45), (math.cos(b) * R, math.sin(b) * R, deck - 0.45), 0.45, 0.6)
    for k in range(12):
        a = k / 12 * math.tau
        p.beam("Timber", (math.cos(a) * rin, math.sin(a) * rin, deck - 0.6), (math.cos(a) * R, math.sin(a) * R, deck - 0.6), 0.35, 0.45) if not (hole0 - 0.1 < a % math.tau < hole1 + 0.1 or hole0 - 0.1 < a % math.tau + math.tau < hole1 + 0.1) else None
    for k in range(6):
        a = k / 6 * math.tau + 0.5
        if abs((a - a0 + math.pi) % math.tau - math.pi) < 0.7:
            continue
        b = Vector((math.cos(a) * 7.0, math.sin(a) * 7.0, 0))
        p.tube("Bark", [b - UP * 0.5, b + UP * 4.0 + Vector((math.cos(a), math.sin(a), 0)) * 0.3, b + UP * (deck - 0.6)], [0.55, 0.45, 0.4], 8)
        p.solid((0.9, 0.9, deck), (b.x, b.y, deck / 2 - 0.3))
        d = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-d.y, d.x, 0))
        for sd in (-1, 1):
            p.beam("Timber", b + UP * (deck - 4.0), b + side * sd * 2.4 + UP * (deck - 0.6), 0.25, 0.3)
        p.beam("Timber", b + UP * (deck - 3.4), b + d * 1.5 + UP * (deck - 0.6), 0.25, 0.3)
        root(p, (b.x, b.y, 1.0), (d.x, d.y), 2.0, 0.5, k + 20, drop=0.6)
    for a in (a0 + 0.6, a0 + 1.4):
        p.beam("Bark", (math.cos(a) * 2.0, math.sin(a) * 2.0, deck - 4.5), (math.cos(a) * 7.8, math.sin(a) * 7.8, deck - 0.6), 0.4, 0.45)
    n = 40
    for k in range(n):
        a = k / n * math.tau
        po = Vector((math.cos(a) * (R - 0.2), math.sin(a) * (R - 0.2), deck))
        p.tube("Timber", [po, po + UP * 2.4], [0.14, 0.12], 6)
        b = (k + 1) / n * math.tau
        po2 = Vector((math.cos(b) * (R - 0.2), math.sin(b) * (R - 0.2), deck))
        p.beam("Bark", po + UP * 2.4, po2 + UP * 2.4, 0.22, 0.2)
        p.beam("Timber", po + UP * 1.1, po2 + UP * 1.1, 0.1, 0.1)
        if k % 5 == 0:
            p.box("Gold", (0.3, 0.3, 0.3), po + UP * 2.65, rz=0.785, rx=0.6)
    eb_ringcol(p, 0, 0, deck, R - 0.2, 2.5, n=24, thick=0.3)
    for k in range(9):
        a = hole0 + (hole1 - hole0) * k / 8
        b = hole0 + (hole1 - hole0) * (k + 1) / 8
        if k < 8:
            po, po2 = Vector((math.cos(a) * 5.35, math.sin(a) * 5.35, deck)), Vector((math.cos(b) * 5.35, math.sin(b) * 5.35, deck))
            p.beam("Bark", po + UP * 2.2, po2 + UP * 2.2, 0.2, 0.2)
            p.beam("Timber", po + UP * 1.0, po2 + UP * 1.0, 0.1, 0.1)
            m = (po + po2) / 2
            p.solid(((po2 - po).length + 0.1, 0.3, 2.3), (m.x, m.y, deck + 1.15), math.atan2(po2.y - po.y, po2.x - po.x))
        po = Vector((math.cos(a) * 5.35, math.sin(a) * 5.35, deck))
        p.tube("Timber", [po, po + UP * 2.2], [0.13, 0.11], 6)
    a = hole0
    for t in range(4):
        q0 = Vector((math.cos(a), math.sin(a), 0)) * (rin + 0.1 + t * (5.35 - rin - 0.1) / 3) + UP * deck
        p.tube("Timber", [q0, q0 + UP * 2.2], [0.13, 0.11], 6)
    qa, qb = Vector((math.cos(a), math.sin(a), 0)) * (rin + 0.1) + UP * deck, Vector((math.cos(a), math.sin(a), 0)) * 5.35 + UP * deck
    p.beam("Bark", qa + UP * 2.2, qb + UP * 2.2, 0.2, 0.2)
    p.beam("Timber", qa + UP * 1.0, qb + UP * 1.0, 0.1, 0.1)
    m = (qa + qb) / 2
    p.solid(((qb - qa).length, 0.3, 2.3), (m.x, m.y, deck + 1.15), a)
    for k in range(5):
        a = k / 5 * math.tau + 1.0
        elantern(p, (math.cos(a) * (R + 0.3), math.sin(a) * (R + 0.3), deck + 1.6), 0.55)
        p.beam("Timber", (math.cos(a) * (R - 0.2), math.sin(a) * (R - 0.2), deck + 2.5), (math.cos(a) * (R + 0.35), math.sin(a) * (R + 0.35), deck + 2.7), 0.12)
    for k in range(26):
        a = r.uniform(0, math.tau)
        hh = r.uniform(1.2, 3.2)
        p.card("Vine", (math.cos(a) * (R + 0.15), math.sin(a) * (R + 0.15), deck - 0.5 - hh / 2), hh * 0.55, hh, a + math.pi / 2, 0)
    for k in range(4):
        a = k / 4 * math.tau + 0.9
        eb_planter(p, r, (math.cos(a) * (R - 0.2), math.sin(a) * (R - 0.2), deck - 0.5), 1.3, 0.8)
    hut = eb_hut("_eb_hut")
    ha = math.pi / 4 + 0.15
    eb_place(p, hut, (math.cos(ha) * 5.3, math.sin(ha) * 5.3, deck - 0.2), ha)
    p.prop("EPBarrel", math.cos(-0.25) * 6.8, math.sin(-0.25) * 6.8, deck, 0)
    p.prop("EPCrate", math.cos(2.1) * 6.6, math.sin(2.1) * 6.6, deck, 0.4)
    p.prop("EPPlant", math.cos(-1.9) * 3.2, math.sin(-1.9) * 3.2, 0, 0)
    p.mark("Door", math.cos(a0 - 0.5) * 3.7, math.sin(a0 - 0.5) * 3.7, 0, a0 - 0.5 + math.pi)
    return p


# ---------------------------------------------------------------- 9 tea pavilion

def eb_pavilion(name):
    p = EPiece(name)
    r = random.Random(91)
    R, PH = 7.5, 1.2
    half = math.pi / 8
    corner = [(R / math.cos(half), -math.pi / 2 + (k + 0.5) * math.pi / 4) for k in range(8)]
    for k in range(8):
        (rc, a), (rc2, b) = corner[k], corner[(k + 1) % 8]
        W = Wall((math.cos(a) * rc, math.sin(a) * rc), (math.cos(b) * rc, math.sin(b) * rc))
        ashlar(p, r, "Ashlar" if k % 2 else "Stone", W, -0.6, PH - 0.25, 1.1, ch=(0.7, 0.95), bw=(1.4, 2.6), collide=False)
        p.box("Stone", (W.L + 0.8, 1.3, 0.3), W.at(W.L / 2, -0.15, PH - 0.12), rz=W.ang, bevel=0.08)
    p.add("Timber", [(math.cos(a) * rc * 0.97, math.sin(a) * rc * 0.97, PH - 0.3) for rc, a in corner], [list(range(8))])
    eb_planks(p, r, 0, 0, PH, R - 0.55, bw=1.0, col=False)
    for k in range(4):
        p.solid((2 * R * math.tan(half) + 0.1, 2 * R, PH), (0, 0, PH / 2), k * math.pi / 4)
    for k in range(3):
        sw = 5.0 - k * 0.6
    for k in range(3):
        zt = 0.4 * (k + 1)
        p.box("Ashlar", (5.2, 1.0, zt), (0, -R - 2.9 + k * 1.0 + 0.5, zt / 2), bevel=0.08)
        p.solid((5.2, 1.0, zt), (0, -R - 2.9 + k * 1.0 + 0.5, zt / 2))
    for s in (-1, 1):
        p.box("Stone", (0.9, 3.2, 1.6), (s * 3.05, -R - 1.4, 0.8), bevel=0.12)
        p.solid((0.9, 3.2, 1.6), (s * 3.05, -R - 1.4, 0.8))
        p.tube("Timber", [(s * 3.05, -R - 2.6, 1.6), (s * 3.05, -R - 2.6, 2.0)], [0.2, 0.2], 6)
        elantern(p, (s * 3.05, -R - 2.6, 2.55), 0.55)
    # carved posts: root feet, slim shafts, leaf capitals
    top = PH + 6.6
    pr = R / math.cos(half) - 0.7
    for k, (rc, a) in enumerate(corner):
        x, y = math.cos(a) * pr, math.sin(a) * pr
        d = Vector((math.cos(a), math.sin(a), 0))
        p.tube("Timber", [(x, y, PH), (x, y, PH + 0.6), (x, y, top - 0.9), (x, y, top - 0.3), (x, y, top)], [0.62, 0.42, 0.38, 0.62, 0.75], 8)
        for j in range(3):
            b = a + (j - 1) * 1.2
            root(p, (x, y, PH + 1.0), (math.cos(b), math.sin(b)), 1.4, 0.32, k * 3 + j, drop=0.1, sides=6)
        for j in range(6):
            b = j / 6 * math.tau
            p.card("LeavesGold", (x + math.cos(b) * 0.55, y + math.sin(b) * 0.55, top - 0.75), 1.2, 1.4, b + math.pi / 2, -0.5)
        p.tube("Rune", [(x, y, PH + 2.4), (x, y, PH + 2.55)], [0.41, 0.41], 8)
        p.solid((0.95, 0.95, top - PH), (x, y, (top + PH) / 2))
    for k in range(8):
        (_, a), (_, b) = corner[k], corner[(k + 1) % 8]
        q0 = Vector((math.cos(a) * pr, math.sin(a) * pr, top + 0.2))
        q1 = Vector((math.cos(b) * pr, math.sin(b) * pr, top + 0.2))
        p.beam("Timber", q0, q1, 0.5, 0.6)
        mid = (q0 + q1) / 2
        for s in (-1, 1):
            q = q0 if s < 0 else q1
            p.tube("Bark", [q - UP * 1.6, q.lerp(mid, 0.3) - UP * 0.9, q.lerp(mid, 0.55) - UP * 0.15], [0.16, 0.12, 0.08], 5)
        p.beam("Timber", q0, Vector((0, 0, top + 2.2)) + (q0 - Vector((0, 0, q0.z))) * 0.45, 0.3, 0.4)
    # two-tier roof with upturned eaves, a lantern drum and a crystal finial
    eb_octroof(p, r, "Slate", 0, 0, top + 0.4, R / math.cos(half) + 2.2, top + 3.4, 4.3, row=1.0, flare=1.0)
    eb_octcol(p, 0, 0, top + 0.4, R / math.cos(half) + 2.0, top + 3.4, 4.3)
    dz0, dz1 = top + 3.2, top + 4.8
    for k in range(8):
        (_, a), (_, b) = corner[k], corner[(k + 1) % 8]
        q0 = Vector((math.cos(a) * 3.9, math.sin(a) * 3.9, 0))
        q1 = Vector((math.cos(b) * 3.9, math.sin(b) * 3.9, 0))
        p.tube("Timber", [q0 + UP * dz0, q0 + UP * dz1], [0.22, 0.22], 6)
        m = (q0 + q1) / 2
        ang = math.atan2(q1.y - q0.y, q1.x - q0.x)
        p.box("Plank", ((q1 - q0).length, 0.25, dz1 - dz0), m + UP * (dz0 + dz1) / 2, rz=ang)
        nrm = Vector((math.cos((a + b) / 2), math.sin((a + b) / 2), 0)) if abs(a - b) < math.pi else -Vector((math.cos((a + b) / 2), math.sin((a + b) / 2), 0))
        f = math.atan2(nrm.x, -nrm.y)
        eb_lancet(p, m + nrm * 0.12 + UP * (dz0 + 0.25), f, 0.8, 1.2, mullion=False, sill=False, fw=0.16)
    eb_octroof(p, r, "Slate", 0, 0, dz1, 5.6, dz1 + 4.4, 0.35, row=0.9, flare=0.8)
    p.solid((7.0, 7.0, 3.0), (0, 0, dz1 + 1.2))
    p.tube("Gold", [(0, 0, dz1 + 4.2), (0, 0, dz1 + 4.9)], [0.35, 0.18], 8)
    p.tube("Rune", [(0, 0, dz1 + 4.9), (0, 0, dz1 + 5.5), (0, 0, dz1 + 6.8)], [0.05, 0.42, 0.02], 6)
    p.spirit((0, 0, dz1 + 5.6))
    for k in range(10):
        a = r.uniform(0, math.tau)
        t = r.uniform(0.1, 0.7)
        rr = (R + 2.6) * (1 - t) + 4.0 * t
        p.tube("Moss", [(math.cos(a - 0.08) * rr, math.sin(a - 0.08) * rr, top + 0.9 + 3 * t), (math.cos(a) * rr, math.sin(a) * rr, top + 1.15 + 3 * t), (math.cos(a + 0.08) * rr, math.sin(a + 0.08) * rr, top + 0.9 + 3 * t)], [0.3, 0.5, 0.3], 6)
    for k in range(28):
        a = k / 28 * math.tau
        if r.random() < 0.4:
            continue
        hh = r.uniform(1.0, 2.4)
        rr = (R + 1.6) / math.cos((a + math.pi / 2) % (math.pi / 4) - half)
        if k % 3 == 0:
            hh *= 1.3
        p.card("Wisteria" if k % 3 == 0 else "Vine", (math.cos(a) * rr, math.sin(a) * rr, top + 0.5 - hh / 2), hh * (0.3 if k % 3 == 0 else 0.5), hh, a + math.pi / 2, 0)
    # inside: lanterns from the rafters, three low tea tables with cushions, a tea counter at the back
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        elantern(p, (math.cos(a) * 4.0, math.sin(a) * 4.0, top - 1.2), 0.6, chain=1.0)
    elantern(p, (0, 0, top - 0.2), 1.0, chain=2.5)
    for tx, ty in ((-3.4, -1.6), (3.4, -1.6), (0.0, -3.9)):
        p.tube("Bark", [(tx, ty, PH), (tx, ty, PH + 0.3), (tx, ty, PH + 0.8)], [0.7, 0.4, 0.45], 7)
        p.tube("Plank", [(tx, ty, PH + 0.8), (tx, ty, PH + 1.0)], [1.05, 1.05], 12)
        p.tube("Timber", [(tx, ty, PH + 0.75), (tx, ty, PH + 0.82)], [1.1, 1.1], 12)
        p.solid((1.7, 1.7, 1.0), (tx, ty, PH + 0.5))
        p.prop("EPTea", tx, ty, PH + 1.0, r.uniform(0, 3))
        for j in range(3):
            a = j / 3 * math.tau + (0.5 if tx else -0.5) + math.pi / 2
            cx_, cy_ = tx + math.cos(a) * 1.75, ty + math.sin(a) * 1.75
            p.prop("EPCushion", cx_, cy_, PH, 0)
            p.mark("Seat", cx_, cy_, PH + 0.5, a + math.pi / 2)
    cy0 = 3.9
    p.box("Timber", (5.6, 1.1, 1.4), (0, cy0, PH + 0.7), bevel=0.08)
    p.box("Plank", (6.0, 1.4, 0.22), (0, cy0, PH + 1.5), bevel=0.06)
    for k in range(5):
        eb_prism(p, "BarkPale", eb_leaf(0.7, 1.0), (-2.2 + k * 1.1, cy0 - 0.58, PH + 0.2), 0, 0.08)
    p.solid((6.0, 1.4, 1.61), (0, cy0, PH + 0.8))
    p.mark("Counter", 0, cy0, PH + 1.61, 0)
    p.mark("Npc", 0, cy0 + 1.6, PH, 0)
    p.prop("EPTea", -1.6, cy0, PH + 1.61, 0.3)
    p.prop("EPLamp", 2.0, cy0, PH + 1.61, 0)
    p.prop("EPBasket", 0.6, cy0 + 0.1, PH + 1.61, 0)
    p.prop("EPPlant", -4.6, 3.6, PH, 0.5)
    p.prop("EPPlant", 4.6, 3.6, PH, 2.0)
    p.mark("Door", 0, -R - 4.6, 0, 0)
    return p


# ---------------------------------------------------------------- 10 mage spire

def eb_tower(name):
    p = EPiece(name)
    r = random.Random(101)
    H = 22.0
    z = -0.6
    row = 0
    while z < H - 0.05:
        hh = min(r.uniform(1.0, 1.3), H - z)
        rad = 4.7 - 0.5 * z / H
        n = 14
        for i in range(n):
            a = (i + 0.5 * (row % 2)) / n * math.tau
            p.box("Ashlar" if (i * 7 + row * 3) % 9 else "StoneDark", (math.tau * rad / n - 0.05, 1.0, hh - 0.06), (math.cos(a) * (rad - 0.45), math.sin(a) * (rad - 0.45), z + hh / 2), rz=a + math.pi / 2, bevel=0.1, jitter=0.03, rng=r)
        z += hh
        row += 1
    p.tube("StoneDark", [(0, 0, -0.5), (0, 0, H)], [3.9, 3.5], 12)
    for k, (zz, rr) in enumerate(((0.0, 5.6), (0.9, 5.25))):
        p.tube("StoneDark" if k else "Stone", [(0, 0, zz - 0.4), (0, 0, zz + 0.9)], [rr, rr - 0.15], 16)
    p.solid((5.6 * 1.8, 5.6 * 1.8, 1.8), (0, 0, 0.5))
    p.solid((5.6 * 1.8, 5.6 * 1.8, 1.8), (0, 0, 0.5), math.pi / 4)
    for zz in (4.6, 12.6, 20.0):
        p.tube("Rune", [(0, 0, zz), (0, 0, zz + 0.2)], [4.75 - 0.5 * zz / H, 4.75 - 0.5 * zz / H], 20)
        for k in range(12):
            a = k / 12 * math.tau
            rr = 4.78 - 0.5 * zz / H
            p.box("Rune", (0.2, 0.08, 0.55), (math.cos(a) * rr, math.sin(a) * rr, zz + 0.65), rz=a + math.pi / 2, ry=0.6 if k % 2 else -0.6)
    for k in range(4):
        rr = 4.7 - 0.5 * (k * H / 4) / H
        p.solid((rr * 1.8, rr * 1.8, H / 4), (0, 0, k * H / 4 + H / 8))
        p.solid((rr * 1.8, rr * 1.8, H / 4), (0, 0, k * H / 4 + H / 8), math.pi / 4)
    # balconies on bark corbels with railings
    for bz, br in ((8.4, 6.4), (15.8, 6.0)):
        rad = 4.7 - 0.5 * bz / H
        p.tube("Timber", [(0, 0, bz - 0.4), (0, 0, bz)], [br, br], 20)
        for k in range(16):
            a = k / 16 * math.tau
            p.box("Plank", (math.tau * (br + rad) / 2 / 16 + 0.1, br - rad + 0.2, 0.2), (math.cos(a) * (br + rad) / 2, math.sin(a) * (br + rad) / 2, bz + 0.1), rz=a + math.pi / 2)
        for k in range(10):
            a = k / 10 * math.tau + 0.2
            q0 = Vector((math.cos(a) * (rad + 0.1), math.sin(a) * (rad + 0.1), bz - 2.6))
            q2 = Vector((math.cos(a) * (br - 0.3), math.sin(a) * (br - 0.3), bz - 0.3))
            q1 = Vector((math.cos(a) * (rad + 0.6), math.sin(a) * (rad + 0.6), bz - 0.8))
            p.tube("Bark", [q0, q1, q2], [0.35, 0.3, 0.2], 6)
        n = 24
        for k in range(n):
            a, b = k / n * math.tau, (k + 1) / n * math.tau
            q0 = Vector((math.cos(a) * (br - 0.2), math.sin(a) * (br - 0.2), bz))
            q1 = Vector((math.cos(b) * (br - 0.2), math.sin(b) * (br - 0.2), bz))
            p.tube("Timber", [q0, q0 + UP * 1.9], [0.1, 0.1], 5)
            p.beam("Timber", q0 + UP * 1.9, q1 + UP * 1.9, 0.22, 0.2)
            m = (q0 + q1) / 2
            p.beam("Timber", q0 + UP * 0.4, m + UP * 1.4, 0.07) if k % 2 else p.beam("Timber", m + UP * 1.4, q1 + UP * 0.4, 0.07)
            if k % 6 == 0:
                p.box("Gold", (0.3, 0.3, 0.3), q0 + UP * 2.1, rz=0.785, rx=0.6)
        for k in range(12):
            a = k / 12 * math.tau
            p.solid((math.tau * br / 12 + 0.2, br - rad + 0.6, 0.45), (math.cos(a) * (br + rad) / 2, math.sin(a) * (br + rad) / 2, bz - 0.15), a + math.pi / 2)
            p.solid((math.tau * br / 12 + 0.2, 0.3, 2.0), (math.cos(a) * (br - 0.2), math.sin(a) * (br - 0.2), bz + 1.0), a + math.pi / 2)
        a = -math.pi / 2 + (0.3 if bz < 10 else -0.4)
        f = a + math.pi / 2
        q = Vector((math.cos(a) * (rad + 0.05), math.sin(a) * (rad + 0.05), bz + 0.2))
        eb_shutter(p, q, f, 1.8, 3.4)
        elantern(p, tuple(q + Vector((math.cos(a), math.sin(a), 0)) * 0.6 + UP * 4.2 + Vector((-math.sin(a), math.cos(a), 0)) * 1.4), 0.55)
    # pointed windows spiralling up, the decorative front door
    for k, (a, zz) in enumerate(((-0.6, 3.0), (0.6, 5.5), (1.8, 6.4), (3.0, 3.6), (4.2, 6.0), (2.4, 11.0), (0.2, 12.0), (-1.2, 11.4), (3.6, 13.6), (1.2, 18.0), (-0.4, 19.0), (2.8, 18.8), (4.4, 17.4))):
        rad = 4.7 - 0.5 * zz / H
        eb_lancet(p, (math.cos(a) * (rad + 0.02), math.sin(a) * (rad + 0.02), zz), a + math.pi / 2, 1.0, 2.4, mullion=False, fw=0.22)
    front = -math.pi / 2
    q = Vector((0, -4.75, 0.5))
    eb_shutter(p, q + Vector((0, -0.05, 0)), 0, 2.8, 4.8)
    eb_polyline(p, "Ashlar", q, 0, eb_arch(4.0, 6.0, 2.2), 0.45, 0.7, 0.8)
    for s in (-1, 1):
        p.box("StoneDark", (1.0, 1.0, 3.4), (s * 2.2, -4.9, 2.0), bevel=0.1)
    eb_emblem(p, (0, -4.6, 7.3), 0, 1.1)
    for k in range(3):
        p.box("Ashlar", (4.6 - k * 0.6, 1.0, 0.5), (0, -6.6 + k * 0.7, 0.2 + k * 0.4), bevel=0.08)
        p.solid((4.6 - k * 0.6, 1.0, 0.4 * (k + 1)), (0, -6.6 + k * 0.7, 0.2 * (k + 1)))
    elantern(p, (-2.2, -5.4, 4.3), 0.6)
    elantern(p, (2.2, -5.4, 4.3), 0.6)
    # living roots spiralling up the base and flaring into the ground
    for k in range(5):
        a0 = k / 5 * math.tau + 0.3 + (0.25 if k == 0 else 0)
        pts, rad = [], []
        for j in range(9):
            t = j / 8
            a = a0 + t * 1.6
            zz = -0.4 + t * 11.0
            rr = 4.7 - 0.5 * zz / H + 0.35 + (1.0 - t) * 0.6
            pts.append((math.cos(a) * rr, math.sin(a) * rr, zz))
            rad.append(0.95 * (1 - t) + 0.12)
        if abs((a0 - front + math.pi) % math.tau - math.pi) < 0.8:
            pts, rad = pts[:6], rad[:6]
        p.tube("Bark", pts, rad, 7)
        for j, da in enumerate((-0.35, 0.3)):
            eb_root(p, r, (math.cos(a0 + da) * 5.2, math.sin(a0 + da) * 5.2), (math.cos(a0 + da * 1.5), math.sin(a0 + da * 1.5)), r.uniform(3.0, 4.2) if j else r.uniform(4.0, 5.2), 2.6 if j else 3.4, 1.0 if j else 1.25, col=True)
        p.card("Vine", (pts[4][0] * 1.08, pts[4][1] * 1.08, pts[4][2] - 0.6), 1.2, 2.2, a0 + math.pi / 2, 0)
    # a bartizan rising through the crown on the right flank breaks the round silhouette
    ba = 0.35
    bx, by = math.cos(ba) * 5.3, math.sin(ba) * 5.3
    for k in range(5):
        p.tube("StoneDark" if k % 2 else "Ashlar", [(bx, by, 16.9 + k * 0.24), (bx, by, 17.14 + k * 0.24)], [0.45 + k * 0.27, 0.55 + k * 0.27], 10)
    eb_turret(p, r, bx, by, 1.5, 21.4, 5.4, z0=18.1, slots=((ba, 18.6, 1.8), (ba - 1.2, 18.9, 1.6)), runes=(20.8,), mat="Ashlar", blk=1.4, ch=1.1, flare=0.5)
    p.tube("Bark", [(bx - 0.3, by - 0.9, 15.9), (bx + 0.4, by - 1.1, 16.6), (bx + 0.6, by - 0.5, 17.4), (bx + 0.3, by, 18.0)], [0.4, 0.34, 0.28, 0.2], 6)
    # crown: machicolation ring, gallery, tall cone roof and the glowing crystal
    rad = 4.2
    for k in range(16):
        a = k / 16 * math.tau
        p.box("StoneDark", (0.55, 1.0, 1.1), (math.cos(a) * (rad + 0.25), math.sin(a) * (rad + 0.25), H - 0.4), rz=a, bevel=0.08)
    p.tube("Ashlar", [(0, 0, H), (0, 0, H + 0.6)], [rad + 0.8, rad + 0.8], 20)
    for k in range(16):
        a = k / 16 * math.tau
        p.box("Ashlar", (1.0, 0.7, 1.2), (math.cos(a) * (rad + 0.55), math.sin(a) * (rad + 0.55), H + 1.2), rz=a + math.pi / 2, bevel=0.1)
    p.solid((rad * 2.2, rad * 2.2, 2.0), (0, 0, H + 0.8))
    p.solid((rad * 2.2, rad * 2.2, 2.0), (0, 0, H + 0.8), math.pi / 4)
    eb_cone(p, r, "Slate", 0, 0, H + 1.6, rad + 1.0, 10.5, row=0.9, flare=0.9, tip=False)
    for k in range(3):
        rr = (rad + 0.8) * (1 - k / 3)
        p.solid((rr * 1.45, rr * 1.45, 3.5), (0, 0, H + 1.8 + k * 3.5 + 1.75))
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        q = Vector((math.cos(a) * 3.2, math.sin(a) * 3.2, H + 4.2))
    ct = H + 1.6 + 10.5
    p.tube("Gold", [(0, 0, ct - 1.0), (0, 0, ct + 0.2), (0, 0, ct + 0.6)], [0.4, 0.25, 0.5], 8)
    for k in range(4):
        a = k * math.pi / 2
        p.tube("Gold", [(0, 0, ct + 0.4), (math.cos(a) * 0.7, math.sin(a) * 0.7, ct + 1.1), (math.cos(a) * 0.4, math.sin(a) * 0.4, ct + 1.8)], [0.12, 0.1, 0.05], 5)
    p.tube("Rune", [(0, 0, ct + 0.5), (0, 0, ct + 1.6), (0, 0, ct + 3.6)], [0.05, 0.7, 0.03], 6)
    p.spirit((0, 0, ct + 1.6))
    eb_cone_moss(p, r, 0, 0, H + 1.6, rad + 1.0, 10.5, 14, 0.9)
    for k in range(20):
        a = k / 20 * math.tau
        if r.random() < 0.4:
            continue
        hh = r.uniform(1.2, 3.0)
        p.card("Vine", (math.cos(a) * (rad + 1.3), math.sin(a) * (rad + 1.3), H + 1.4 - hh / 2), hh * 0.5, hh, a + math.pi / 2, 0)
    p.mark("Door", 0, -9.0, 0, 0)
    return p


# ---------------------------------------------------------------- 11 Elder Hall

def eb_window_arch(p, W, u, z0, w, h, dz, thick):
    """stone spandrels that turn a square hole in an ashlar wall into a pointed arch, with a moulded hood"""
    sz = h - dz
    arc = [pt for pt in eb_arch(w, h, dz, 5) if pt[0] <= 1e-6 and pt[1] >= sz - 1e-6]
    eb_prism(p, "Ashlar", arc + [(-w / 2, h)], W.at(u, 0, z0), W.ang, thick)
    eb_prism(p, "Ashlar", [(-x, y) for x, y in arc] + [(w / 2, h)], W.at(u, 0, z0), W.ang, thick)
    eb_polyline(p, "StoneDark", W.at(u, 0, z0), W.ang, eb_arch(w + 0.7, h + 0.55, dz + 0.3, 3), thick / 2 + 0.15, 0.55, 0.45)


def eb_hall(name):
    p = EPiece(name)
    r = random.Random(111)
    w, d, H, T = 30.0, 44.0, 16.0, 1.6
    dw, dh = 5.6, 9.4
    corners = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    winy = [-d / 2 + 6.0 + k * 6.6 for k in range(6)]
    walls = []
    for i in range(4):
        W = Wall(corners[i], corners[(i + 1) % 4])
        walls.append(W)
        holes, arches = [], []
        if i == 0:
            holes.append((W.L / 2 - dw / 2, W.L / 2 + dw / 2, 0.0, dh))
            arches.append((W.L / 2, 0.0, dw, dh, 3.0))
            for u in (W.L / 2 - 8.4, W.L / 2 + 8.4):
                holes.append((u - 1.3, u + 1.3, 4.2, 13.4))
                arches.append((u, 4.2, 2.6, 9.2, 2.2))
        elif i in (1, 3):
            for y in winy:
                u = (y + d / 2) if i == 1 else (d / 2 - y)
                holes.append((u - 1.3, u + 1.3, 4.2, 12.6))
                arches.append((u, 4.2, 2.6, 8.4, 2.1))
        else:
            for u in (W.L / 2 - 7.5, W.L / 2 + 7.5):
                holes.append((u - 1.2, u + 1.2, 5.0, 12.0))
                arches.append((u, 5.0, 2.4, 7.0, 1.9))
        ashlar(p, r, "Stone" if i == 2 else "Ashlar", W, -1.0, 7.0, T, holes, ch=(1.8, 2.4), bw=(3.4, 5.4), back="StoneDark")
        ashlar(p, r, "Stone" if i == 2 else "Ashlar", W, 7.0, H, T, holes, ch=(2.2, 3.0), bw=(4.4, 6.4), back="StoneDark")
        for u, z0, aw, ah, adz in arches:
            eb_window_arch(p, W, u, z0, aw, ah, adz, T)
            if z0 > 0:
                eb_lancet(p, W.at(u, 0, z0), W.ang, aw - 0.1, ah - 0.05, fw=0.26, seg=3)
                p.solid((aw, 0.5, ah), W.at(u, 0, z0 + ah / 2), W.ang)
                p.box("StoneDark", (aw + 0.9, T + 0.5, 0.4), W.at(u, 0, z0 - 0.2), rz=W.ang, bevel=0.08)
        p.box("StoneDark", (W.L + 2.6, 2.4, 0.9), W.at(W.L / 2, -0.3, H + 0.3), rz=W.ang, bevel=0.15)
        if i in (1, 3):
            for y in [-d / 2 + 2.7 + k * 6.6 for k in range(7)]:
                u = (y + d / 2) if i == 1 else (d / 2 - y)
                if not 2.0 < u < W.L - 2.0 and y < 0:
                    continue
                for j, (sz_, hh) in enumerate(((2.4, 6.0), (2.0, 5.0), (1.6, 4.0))):
                    p.box("Stone", (sz_, sz_, hh), W.at(u, -1.0 - sz_ / 2 + 0.4, -1.0 + sum((6.0, 5.0, 4.0)[:j]) + hh / 2), rz=W.ang, bevel=0.15, jitter=0.05, rng=r)
                q = W.at(u, -1.0 - 0.8 + 0.4, 14.0)
                p.add("Ashlar", [q + Vector((x, y, 0)) for x, y in ((-0.9, -0.9), (0.9, -0.9), (0.9, 0.9), (-0.9, 0.9))] + [q + UP * 3.6], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])
                eb_prism(p, "Gold", eb_leaf(0.5, 0.9), q + UP * 3.5, W.ang, 0.1)
                q = W.at(u, -2.0, 0)
                p.solid((2.4, 2.4, 14.0), (q.x, q.y, 6.0), W.ang)
                ph = r.uniform(0, 6)
                pts = [W.at(u + math.sin(k * 1.1 + ph) * 0.5, -2.3 - 0.6 * (1 - k / 6), -0.5 + k * 2.4) for k in range(7)]
                p.tube("Bark", pts, [1.0 - k * 0.13 for k in range(7)], 6)
                dd = -W.n
                root(p, (pts[0].x, pts[0].y, 1.6), (dd.x, dd.y), 3.4, 0.8, int(u * 10), drop=0.8, sides=6)
                p.card("Vine", pts[4] - W.n * 0.6 - UP * 0.8, 1.3, 2.6, W.ang, 0)
    # steep roof over the nave, lined inside; gables with a rose window over the door
    rise = w * 0.72
    big_roof(p, r, "Slate", w, d, H + 0.6, rise, slate=(2.4, 3.8), row=2.0)
    eb_merge(p, "Iron", "Timber")
    gable(p, "Ashlar", w, d, H + 0.6, rise, thick=T)
    for e in (-1, 1):
        y = e * (d / 2 - T / 2)
        p.solid((w * 0.7, T, rise * 0.4), (0, y, H + 0.6 + rise * 0.2))
        p.solid((w * 0.35, T, rise * 0.4), (0, y, H + 0.6 + rise * 0.6))
    half = w / 2 + 1.0
    slope = math.atan2(rise, half)
    for s in (-1, 1):
        xm = s * (half - 0.4) / 2
        p.box("Plank", ((half - 0.4) / math.cos(slope), d - 2 * T, 0.12), (xm, 0, H + 0.6 + rise * (1 - abs(xm) / half) - 0.3), ry=s * slope)
    eb_rosette(p, (0, -d / 2 - T / 2 - 0.1, H + 5.6), 0, 3.4)
    eb_rosette(p, (0, d / 2 + T / 2 + 0.1, H + 4.6), math.pi, 2.4)
    for e in (-1, 1):
        eb_horn(p, (0, e * (d / 2 + 1.4), H + 0.6 + rise + 0.4), (0, e), 1.35)
        for s in (-1, 1):
            eb_eave_tip(p, (s * half, e * (d / 2 + 1.2), H + 0.7), (s, 0), 1.8)
    eb_moss(p, r, 0, half, -d / 2, d / 2, H + 0.6, rise, 6)
    for s in (-1, 1):
        eb_vines(p, r, (s * (half - 0.3), -d / 2, 0), (s * (half - 0.3), d / 2, 0), H + 0.6, s * math.pi / 2, lo=1.5, hi=3.5)
    # twin front spires
    for s in (-1, 1):
        cx, cy = s * (w / 2 + 0.8), -d / 2 + 1.2
        tt, sh = 27.0, 19.0
        eb_turret(p, r, cx, cy, 3.4, tt, sh, z0=-1.0, slots=tuple((-math.pi / 2 if j % 2 == 0 else (0.0 if s > 0 else math.pi), 7.0 + j * 5.0, 2.8) for j in range(4)), runes=(5.6, 16.6, 25.4), mat="Stone", blk=2.8, ch=2.6, flare=0.25, tip=False, row=1.4, sw=1.8, sharp=15.0)
        for j in range(4):
            a = j * math.pi / 2 + math.pi / 4
            q = Vector((cx + math.cos(a) * 3.2, cy + math.sin(a) * 3.2, tt + 1.6))
            eb_prism(p, "Slate", [(-1.0, 0), (1.0, 0), (0, 2.4)], q, a + math.pi / 2, 1.4)
            eb_lancet(p, q + Vector((math.cos(a), math.sin(a), 0)) * 0.72, a + math.pi / 2, 0.7, 1.4, mullion=False, sill=False, fw=0.14)
        ct = tt + 0.3 + sh
        p.tube("Gold", [(cx, cy, ct - 0.8), (cx, cy, ct + 0.4)], [0.35, 0.2], 6)
        p.tube("Rune", [(cx, cy, ct + 0.3), (cx, cy, ct + 1.3), (cx, cy, ct + 3.0)], [0.05, 0.55, 0.02], 6)
        p.spirit((cx, cy, ct + 1.3))
    # steps down to the ground and the great door, its leaves swung open against the inside
    for k in range(3):
        top = 0.3 - 0.5 * k
        p.box("Ashlar", (dw + 6 + k * 1.6, 1.3, 1.0), (0, -d / 2 - T / 2 - 0.65 - 1.25 * k, top - 0.5), bevel=0.1, jitter=0.03, rng=r)
        p.solid((dw + 6 + k * 1.6, 1.3, 1.0), (0, -d / 2 - T / 2 - 0.65 - 1.25 * k, top - 0.5))
    arc = [pt for pt in eb_arch(dw, dh, 3.0, 5) if pt[0] <= 1e-6 and pt[1] >= dh - 3.0 - 1e-6]
    leaf = [(0.0, 0.0), (dw / 2, 0.0)] + [(x + dw / 2, y) for x, y in reversed(arc)]
    for s in (-1, 1):
        x = s * (dw / 2 + 0.2)
        y0 = -d / 2 + T / 2 + 0.05
        eb_prism(p, "Plank", leaf, (x, y0, 0.3), math.pi / 2, 0.3)
        p.solid((0.4, dw / 2, dh - 1.0), (x, y0 + dw / 4, 0.3 + (dh - 1.0) / 2))
        for zz in (1.6, 5.4):
            p.box("Gold", (0.42, dw / 2 - 0.3, 0.25), (x, y0 + dw / 4, zz))
        elantern(p, (s * (dw / 2 + 2.4), -d / 2 - 1.6, 6.8), 0.9)
        p.beam("Timber", (s * (dw / 2 + 2.4), -d / 2 - 0.8, 8.4), (s * (dw / 2 + 2.4), -d / 2 - 1.6, 8.4), 0.2)
    # archivolts, jamb shafts and a pointed gable over the portal
    fy = -d / 2 - T / 2
    for k in range(1, 4):
        eb_polyline(p, "Ashlar" if k % 2 else "StoneDark", (0, fy, 0), 0, eb_arch(dw + 1.0 * k, dh + 0.7 * k, 3.0 + 0.45 * k, 4), 0.25 + 0.35 * k, 0.6, 0.6)
        for s in (-1, 1):
            x = s * (dw / 2 + 0.5 * k)
            p.tube("Ashlar", [(x, fy - 0.25 - 0.35 * k, 0.3), (x, fy - 0.25 - 0.35 * k, dh - 3.0 + 0.25 * k)], [0.3, 0.3], 7)
            p.box("Gold", (0.75, 0.75, 0.35), (x, fy - 0.25 - 0.35 * k, dh - 3.0 + 0.25 * k + 0.1))
    gw = dw / 2 + 3.6
    eb_prism(p, "Ashlar", [(-gw, dh + 0.4), (gw, dh + 0.4), (0, dh + 6.2)], (0, fy - 0.9, 0), 0, 0.8)
    eb_polyline(p, "StoneDark", (0, fy - 1.35, 0), 0, [(-gw - 0.3, dh + 0.2), (0, dh + 6.6), (gw + 0.3, dh + 0.2)], 0, 0.45, 0.5)
    for s in (-1, 1):
        q = Vector((s * (gw + 0.4), fy - 1.0, 0))
        p.box("Ashlar", (1.2, 1.4, dh + 1.2), q + UP * (dh + 1.2) / 2, bevel=0.1)
        p.add("Ashlar", [q + Vector((x, y, dh + 1.2)) for x, y in ((-0.7, -0.7), (0.7, -0.7), (0.7, 0.7), (-0.7, 0.7))] + [q + UP * (dh + 4.4)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])
        eb_prism(p, "Gold", eb_leaf(0.5, 0.9), q + UP * (dh + 4.3), 0, 0.1)
        p.solid((1.2, 1.4, dh + 1.2), (q.x, q.y, (dh + 1.2) / 2))
    eb_emblem(p, (0, fy - 1.4, dh + 3.6), 0, 1.25)
    # a fleche on the ridge: an open timber lantern and a needle spire
    fz = H + 0.6 + rise - 1.0
    for k in range(8):
        a, b = k / 8 * math.tau, (k + 1) / 8 * math.tau
        q0, q1 = Vector((math.cos(a) * 2.0, math.sin(a) * 2.0, fz)), Vector((math.cos(b) * 2.0, math.sin(b) * 2.0, fz))
        p.tube("Timber", [q0, q0 + UP * 4.2], [0.2, 0.2], 6)
        m = (q0 + q1) / 2
        p.box("Glow", ((q1 - q0).length - 0.4, 0.1, 2.4), m + UP * 2.2, rz=math.atan2(q1.y - q0.y, q1.x - q0.x))
    p.tube("Timber", [(0, 0, fz - 0.5), (0, 0, fz + 0.3)], [2.6, 2.6], 8)
    p.tube("Timber", [(0, 0, fz + 4.1), (0, 0, fz + 4.6)], [2.5, 2.5], 8)
    eb_cone(p, r, "Slate", 0, 0, fz + 4.4, 2.4, 11.0, row=1.1, flare=0.3, tip=False)
    p.tube("Gold", [(0, 0, fz + 15.0), (0, 0, fz + 16.2)], [0.25, 0.12], 6)
    p.tube("Rune", [(0, 0, fz + 16.0), (0, 0, fz + 16.8), (0, 0, fz + 18.2)], [0.04, 0.45, 0.02], 6)
    p.spirit((0, 0, fz + 16.8))
    p.lights.append((0, -2.4, fz + 2.2))
    p.solid((4.6, 4.6, 15.0), (0, 0, fz + 7.0))
    # interior floor
    ix, iy = w / 2 - T / 2, d / 2 - T / 2
    p.box("StoneDark", (2 * ix, 2 * iy, 0.2), (0, 0, 0.1))
    nx, ny = int(2 * ix / 4.0), int(2 * iy / 4.0)
    for i in range(nx):
        for j in range(ny):
            p.box("Stone", (2 * ix / nx - 0.08, 2 * iy / ny - 0.08, 0.3), (-ix + (i + 0.5) * 2 * ix / nx, -iy + (j + 0.5) * 2 * iy / ny, 0.15 + r.uniform(-0.02, 0.02)))
    p.solid((2 * ix, 2 * iy, 0.3), (0, 0, 0.15))
    p.solid((dw + 0.4, T + 0.2, 0.3), (0, -d / 2, 0.15))
    p.box("Cloth", (4.2, 2 * iy - 12, 0.06), (0, -3.5, 0.33))
    p.box("Gold", (4.8, 2 * iy - 12, 0.04), (0, -3.5, 0.32))
    # tree-trunk columns branching into a living vault
    cols = [-d / 2 + 6.0 + k * 6.6 for k in range(6)]
    cx = 8.4
    for s in (-1, 1):
        for k, y in enumerate(cols):
            x = s * cx
            p.tube("Bark", [(x, y, 0.3), (x, y, 1.2), (x, y, 6.0), (x, y, 10.5), (x, y, 12.0)], [1.35, 1.0, 0.9, 0.95, 1.15], 7)
            for j in range(2):
                a = j * math.pi + 0.4 + k
                root(p, (x + math.cos(a) * 0.7, y + math.sin(a) * 0.7, 1.4), (math.cos(a), math.sin(a)), 1.9, 0.5, k * 4 + j, drop=0.1, sides=5)
            p.solid((2.1, 2.1, 12.0), (x, y, 6.0))
            top = Vector((x, y, 11.8))
            mid = Vector((0, y, 19.2))
            p.tube("Bark", [top, top + Vector((-s * 2.4, 0, 3.0)), top + Vector((-s * 5.6, 0, 5.8)), mid], [0.75, 0.6, 0.45, 0.35], 6)
            wall = Vector((s * (ix - 0.3), y, 15.0))
            p.tube("Bark", [top, top + Vector((s * 2.2, 0, 1.6)), wall], [0.7, 0.5, 0.45], 6)
            if k < 5:
                nxt = Vector((x, cols[k + 1], 11.8))
                m = (top + nxt) / 2 + UP * 4.0
                p.tube("Bark", [top, top.lerp(m, 0.5) + UP * 0.8, m], [0.6, 0.45, 0.32], 6)
                p.tube("Bark", [nxt, nxt.lerp(m, 0.5) + UP * 0.8, m], [0.6, 0.45, 0.32], 6)
                for j in range(9):
                    q = m + Vector((r.uniform(-1.5, 1.5) - s * r.uniform(0, 4), r.uniform(-2.5, 2.5), r.uniform(-0.6, 1.8)))
                    sz_ = r.uniform(2.6, 4.2)
                    p.card("LeavesGold" if j % 3 == 0 else "Leaves", q, sz_, sz_, r.uniform(0, math.tau), r.uniform(-1.3, -0.3))
                p.spirit((m.x - s * 2.0, m.y, m.z - 1.0))
            if k % 2 == 1:
                p.prop("EPBanner", x - s * 1.05, y, 4.2, -s * math.pi / 2)
    for k in range(5):
        y = (cols[k] + cols[k + 1]) / 2
        elantern(p, (0, y, 10.5), 1.0)
        p.box("Gold", (0.12, 0.12, 6.4), (0, y, 14.8))
    # benches along the nave
    for s in (-1, 1):
        for y in sorted([c + 2.0 for c in cols[:4]] + [c + 4.6 for c in cols[:4]]):
            x0, x1 = s * 2.8, s * 6.8
            xm = (x0 + x1) / 2
            L = abs(x1 - x0)
            p.box("Plank", (L, 1.2, 0.22), (xm, y, 1.25), bevel=0.05)
            p.box("Plank", (L, 0.2, 1.1), (xm, y + 0.65, 2.0), rx=-0.15, bevel=0.04)
            for xx in (x0 + s * 0.3, x1 - s * 0.3):
                p.tube("Bark", [(xx, y + 0.3, 0.3), (xx, y, 1.2), (xx, y + 0.7, 2.6)], [0.22, 0.2, 0.16], 6)
            p.solid((L, 1.3, 1.05), (xm, y, 0.83))
            p.solid((L, 0.3, 1.2), (xm, y + 0.7, 2.0))
            for j in range(3):
                p.mark("Seat", x0 + s * (0.7 + j * 1.3), y - 0.1, 1.36, 0)
    # dais, root throne, crossed swords and rune circle on the back wall
    dy = iy - 4.5
    for k in range(3):
        p.box("Ashlar", (16.0 - k * 2.4, 8.0 - k * 1.6, 0.5), (0, iy - 4.0 + k * 0.8, 0.3 + 0.25 + k * 0.5), bevel=0.1)
        p.solid((16.0 - k * 2.4, 8.0 - k * 1.6, 0.5), (0, iy - 4.0 + k * 0.8, 0.3 + 0.25 + k * 0.5))
    tz = 1.8
    ty = iy - 2.2
    p.box("BarkDark", (3.0, 2.2, 1.4), (0, ty, tz + 0.7), bevel=0.15)
    p.box("RockFar", (2.6, 1.8, 0.25), (0, ty - 0.1, tz + 1.5), bevel=0.08)
    for s in (-1, 1):
        p.tube("Bark", [(s * 1.6, ty - 1.2, tz), (s * 1.8, ty - 0.6, tz + 1.4), (s * 1.6, ty - 0.4, tz + 2.3), (s * 1.3, ty + 0.4, tz + 2.6)], [0.5, 0.4, 0.35, 0.3], 7)
        for j in range(3):
            off = s * (0.3 + j * 0.55)
            pts = [(off, ty + 0.9, tz), (off * 1.1, ty + 1.0, tz + 2.5), (off * 1.5, ty + 0.9 - j * 0.1, tz + 4.5 + j * 0.3), (off * 2.6, ty + 0.6, tz + 6.4 - j * 0.6), (off * 3.6, ty + 0.3, tz + 6.8 - j)]
            p.tube("Bark", pts, [0.45, 0.4, 0.32, 0.2, 0.08], 7)
        root(p, (s * 1.6, ty - 0.8, tz + 0.8), (s, -0.6), 2.6, 0.55, 3 + s, drop=0.0)
    p.box("BarkDark", (2.8, 0.6, 3.6), (0, ty + 0.9, tz + 3.0), bevel=0.15)
    eb_prism(p, "Gold", eb_leaf(1.4, 2.0), (0, ty + 0.5, tz + 5.0), 0, 0.15)
    eb_prism(p, "Spirit", eb_leaf(0.7, 1.2), (0, ty + 0.4, tz + 5.35), 0, 0.1)
    for j in range(8):
        sz_ = r.uniform(2.0, 3.2)
        p.card("LeavesGold", (r.uniform(-2.6, 2.6), ty + r.uniform(0.2, 1.2), tz + r.uniform(6.0, 7.4)), sz_, sz_, r.uniform(0, 3), r.uniform(-0.6, 0.3))
    p.spirit((0, ty - 0.6, tz + 4.5))
    p.solid((3.2, 2.4, 1.5), (0, ty, tz + 0.75))
    p.solid((3.0, 0.8, 5.5), (0, ty + 0.9, tz + 2.75))
    p.mark("Npc", 0, ty - 1.9, tz, 0)
    bw_ = d / 2 - T / 2 - 0.1
    for s in (-1, 1):
        base = Vector((s * 3.2, bw_, tz + 6.6))
        up = Vector((-s * 0.75, 0, 1)).normalized()
        sword(p, base, up=up, side=Vector((up.z, 0, -up.x)), L=9.0, wid=0.6, gem=True)
    eb_runering(p, (0, bw_ + 0.05, tz + 10.2), 0, 3.6, 16, th=0.2)
    eb_runering(p, (0, bw_ + 0.05, tz + 10.2), 0, 2.6, 12, th=0.12)
    p.prop("EPBanner", -6.0, bw_ - 0.15, 7.0, 0)
    p.prop("EPBanner", 6.0, bw_ - 0.15, 7.0, 0)
    p.prop("EPPlant", -4.4, iy - 7.5, 0.3, 0.2)
    p.prop("EPPlant", 4.4, iy - 7.5, 0.3, 1.2)
    p.mark("Door", 0, -d / 2 - 5.2, 0, 0)
    return p


# ---------------------------------------------------------------- 12 market stall

def eb_stall(name):
    p = EPiece(name)
    r = random.Random(121)
    w, d = 7.0, 4.4
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (w / 2 - 0.3), sy * (d / 2 - 0.3)
            top = 5.4 if sy < 0 else 6.4
            p.tube("Bark", [(x, y, -0.3), (x + sx * 0.25, y, 1.6), (x + sx * 0.1, y, 3.6), (x - sx * 0.35, y, top - 0.5), (x - sx * 0.9, y + 0.1 * sy, top)], [0.38, 0.3, 0.27, 0.22, 0.1], 7)
            root(p, (x, y, 0.9), (sx, sy * 0.6), 1.6, 0.4, int(sx + 2 * sy + 5), drop=0.3, sides=6)
            p.solid((0.7, 0.7, top), (x, y, top / 2))
    # curved canopy: a leaf-shaped cloth sheet sagging between ridge poles, its front edge curling up
    nu, nv = 10, 6
    vs, fs = [], []
    for i in range(nu + 1):
        u = i / nu
        for j in range(nv + 1):
            v = j / nv
            x = (u - 0.5) * (w + 1.6)
            y = -d / 2 - 1.1 + v * (d + 2.0)
            z = 5.3 + v * 1.4 - math.sin(u * math.pi) * 0.25 * (1 - abs(v - 0.5) * 1.4) + (1 - v) ** 3 * 0.9 + abs(u - 0.5) ** 3 * 2.4
            vs.append(Vector((x, y, z)))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            fs.append((i, [a, a + nv + 1, a + nv + 2, a + 1]))
    for mat in ("Cloth", "Sail"):
        sub = [f for i, f in fs if (i % 2 == 0) == (mat == "Cloth")]
        used = sorted({k for f in sub for k in f})
        idx = {k: n for n, k in enumerate(used)}
        top = [vs[k] for k in used]
        bot = [v - UP * 0.12 for v in top]
        m = len(top)
        p.add(mat, top + bot, [[idx[k] for k in f] for f in sub] + [[idx[k] + m for k in reversed(f)] for f in sub])
    for j in (0, nv):
        p.tube("Timber", [vs[i * (nv + 1) + j] + UP * 0.05 for i in range(nu + 1)], [0.14] * (nu + 1), 6)
    for i in range(0, nu + 1, 2):
        q = vs[i * (nv + 1)]
        p.box("Gold", (0.2, 0.2, 0.35), q - UP * 0.2)
    for k in range(14):
        i = r.randint(0, nu)
        q = vs[i * (nv + 1) + nv] + UP * 0.3
        s = r.uniform(1.6, 2.6)
        p.card("LeavesGold" if k % 2 else "Vine", q, s, s, r.uniform(0, 3), r.uniform(-0.8, 0.2))
    p.solid((w + 1.6, d + 2.0, 0.4), (0, 0, 6.2), 0.0, 0.0)
    # counter with carved leaf panels; goods on it, a back shelf, herbs under the canopy
    cy = -d / 2 + 0.7
    p.box("Timber", (w - 1.4, 1.1, 1.5), (0, cy, 0.75), bevel=0.08)
    p.box("Plank", (w - 1.0, 1.5, 0.22), (0, cy - 0.05, 1.6), bevel=0.06)
    for k in range(5):
        eb_prism(p, "BarkPale", eb_leaf(0.7, 1.0), (-2.2 + k * 1.1, cy - 0.58, 0.25), 0, 0.08)
    eb_prism(p, "Rune", [(-0.05, 0), (0.05, 0), (0.05, 0.6), (0, 0.7), (-0.05, 0.6)], (0, cy - 0.65, 0.45), 0, 0.04)
    p.solid((w - 1.0, 1.5, 1.71), (0, cy, 0.85))
    p.mark("Counter", 0, cy, 1.71, 0)
    p.mark("Npc", 0.4, cy + 1.6, 0, 0)
    p.prop("EPFlasks", -1.7, cy, 1.71, 0.05)
    p.prop("EPBasket", 0.4, cy - 0.05, 1.71, 0)
    p.prop("EPBasket", 1.9, cy + 0.1, 1.71, 1.2)
    p.prop("EPHerbs", -1.6, d / 2 - 0.6, 5.0, 0)
    p.prop("EPHerbs", 1.7, -d / 2 + 0.2, 4.6, 0)
    p.prop("EPCrate", 2.4, d / 2 - 1.0, 0, 0.2)
    p.prop("EPBarrel", -2.6, d / 2 - 0.9, 0, 0)
    p.box("Timber", (w - 1.6, 0.6, 0.12), (0, d / 2 - 0.4, 2.6))
    p.box("Timber", (w - 1.6, 0.6, 0.12), (0, d / 2 - 0.4, 3.7))
    for s in (-1, 1):
        p.box("Timber", (0.15, 0.6, 3.0), (s * (w / 2 - 0.9), d / 2 - 0.4, 2.1))
    for k in range(9):
        x = -2.6 + k * 0.62
        hh = r.uniform(0.4, 0.7)
        zz = 2.66 if k % 2 else 3.76
        p.tube(["Spirit", "Glow", "Rune"][k % 3] if k % 2 == 0 else "Plank", [(x, d / 2 - 0.4, zz), (x, d / 2 - 0.4, zz + hh * 0.7), (x, d / 2 - 0.4, zz + hh)], [0.18, 0.2, 0.08], 6)
    p.solid((w - 1.4, 0.7, 3.8), (0, d / 2 - 0.4, 1.9))
    for s in (-1, 1):
        elantern(p, (s * (w / 2 + 0.2), -d / 2 - 0.4, 4.0), 0.55, chain=0.8)
    p.spirit((0, cy - 0.6, 2.4))
    return p


# ---------------------------------------------------------------- 13 leaf shrine

def eb_leafroof(p, mat, cx, cy, z, L, W, ridge, curl, th=0.3, nu=12, nv=8):
    """a leaf-shaped roof (midrib along Y): pointed tips curling up, edges lifting"""
    top, bot = [], []
    for i in range(nu + 1):
        u = i / nu * 2 - 1
        hw = W / 2 * max(0.04, (1 - u * u)) ** 0.7
        for j in range(nv + 1):
            v = j / nv * 2 - 1
            zz = z + ridge * (1 - abs(v) ** 1.2) + curl * u ** 4 + 0.35 * abs(v) ** 4
            q = Vector((cx + v * hw, cy + u * L / 2, zz))
            top.append(q)
            bot.append(q - UP * th)
    fs = []
    m = len(top)
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            f = [a, a + 1, a + nv + 2, a + nv + 1]
            fs.append(f)
            fs.append([k + m for k in reversed(f)])
    for i in range(nu):
        for j in (0, nv):
            a, b = i * (nv + 1) + j, (i + 1) * (nv + 1) + j
            fs.append([a, b, b + m, a + m] if j else [b, a, a + m, b + m])
    p.add(mat, top + bot, fs)
    mid = [top[i * (nv + 1) + nv // 2] + UP * 0.05 for i in range(nu + 1)]
    p.tube("Timber", mid, [0.12] + [0.22] * (nu - 1) + [0.12], 6)
    for i in range(2, nu - 1, 2):
        for s in (-1, 1):
            a = top[i * (nv + 1) + nv // 2]
            b = top[(i + 1) * (nv + 1) + (nv if s > 0 else 0)]
            p.beam("Timber", a + UP * 0.05, a.lerp(b, 0.85) + UP * 0.05, 0.1, 0.1)
    return top


def eb_shrine(name):
    p = EPiece(name)
    r = random.Random(131)
    for k, (rr, zz) in enumerate(((4.0, 0.0), (3.4, 0.5))):
        n = 14
        for i in range(n):
            a = (i + 0.5 * k) / n * math.tau
            p.box("Stone" if (i + k) % 3 else "StoneDark", (math.tau * rr / n + 0.05, 1.4, 0.55), (math.cos(a) * (rr - 0.6), math.sin(a) * (rr - 0.6), zz + 0.0), rz=a + math.pi / 2, bevel=0.12, jitter=0.03, rng=r)
        p.tube("Stone", [(0, 0, zz - 0.25), (0, 0, zz + 0.22)], [rr - 1.2, rr - 1.2], 14)
        p.solid((rr * 1.75, rr * 1.75, zz + 0.28), (0, 0, (zz + 0.28) / 2))
        p.solid((rr * 1.75, rr * 1.75, zz + 0.28), (0, 0, (zz + 0.28) / 2), math.pi / 4)
    fl = 0.78
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 2.3, sy * 2.3
            p.tube("Bark", [(x, y, fl - 0.2), (x + sx * 0.25, y + sy * 0.25, 1.8), (x + sx * 0.05, y + sy * 0.05, 3.6), (x - sx * 0.35, y - sy * 0.1, 5.0), (x - sx * 0.9, y - sy * 0.2, 5.6)], [0.36, 0.3, 0.26, 0.22, 0.1], 7)
            root(p, (x, y, fl + 0.6), (sx, sy), 1.3, 0.3, int(3 * sx + sy + 9), drop=0.2, sides=6)
            p.solid((0.65, 0.65, 5.0), (x, y, fl + 2.3))
    eb_leafroof(p, "Slate", 0, 0, 5.3, 8.4, 6.6, 1.4, 1.1)
    p.solid((5.4, 6.0, 1.2), (0, 0, 6.0))
    for k in range(6):
        hh = r.uniform(1.0, 2.0)
        a = r.uniform(0, math.tau)
        p.card("Vine", (math.cos(a) * 2.8, math.sin(a) * 3.4, 5.2 - hh / 2), hh * 0.5, hh, a + math.pi / 2, 0)
    elantern(p, (0, -1.2, 4.6), 0.55, chain=0.9, glow="Spirit")
    # the rune stone at the back, the sword in the stone in front: swords and magic
    p.box("StoneDark", (1.6, 1.2, 0.6), (0, 1.3, fl + 0.3), bevel=0.12)
    eb_prism(p, "Stone", [(-0.6, 0), (0.6, 0), (0.7, 1.6), (0.45, 2.6), (0, 3.0), (-0.5, 2.5), (-0.7, 1.4)], (0, 1.3, fl + 0.5), 0, 0.8)
    eb_prism(p, "Rune", eb_leaf(0.6, 1.4), (0, 0.87, fl + 1.1), 0, 0.05)
    for k, (a, b) in enumerate((((-0.35, 2.75), (0.35, 2.75)), ((-0.25, 2.95), (0.0, 3.2)), ((0.0, 3.2), (0.25, 2.95)))):
        p.beam("Rune", (a[0], 0.86, fl + a[1]), (b[0], 0.86, fl + b[1]), 0.07, 0.05)
    p.solid((1.6, 1.2, 3.6), (0, 1.3, fl + 1.8))
    p.spirit((0, 0.4, fl + 2.0))
    p.tube("Rock", [(0, -1.3, fl - 0.2), (0, -1.3, fl + 0.3), (0, -1.3, fl + 0.8), (0, -1.3, fl + 1.0)], [1.1, 1.0, 0.65, 0.25], 7)
    p.tube("Moss", [(0, -1.3, fl + 0.45), (0, -1.3, fl + 0.7)], [0.95, 0.7], 7)
    sword(p, (0, -1.3, fl + 0.6), L=4.2, wid=0.32, gem=True)
    p.solid((1.8, 1.8, 1.0), (0, -1.3, fl + 0.4))
    p.prop("EPBowl", -1.3, -2.0, fl, 0.3)
    p.prop("EPBowl", 1.4, -1.8, fl, 1.1)
    p.prop("EPLamp", 1.2, 0.9, fl, 0)
    p.prop("EPPlant", -2.4, 0.4, fl, 0.6)
    p.box("Stone", (3.0, 1.1, 0.42), (0, -4.25, 0.21), bevel=0.08)
    p.solid((3.0, 1.1, 0.42), (0, -4.25, 0.21))
    return p


# ---------------------------------------------------------------- loose props

def eb_props():
    out = []
    p = EPiece("EPBarrel")
    p.tube("Plank", [(0, 0, 0), (0, 0, 0.45), (0, 0, 1.2), (0, 0, 1.95), (0, 0, 2.4)], [0.78, 0.92, 0.98, 0.92, 0.78], 12)
    for z in (0.4, 1.95):
        p.tube("Timber", [(0, 0, z), (0, 0, z + 0.18)], [0.95, 0.95], 12)
    p.tube("Timber", [(0, 0, 2.38), (0, 0, 2.46)], [0.7, 0.7], 12)
    p.solid((1.9, 1.9, 2.4), (0, 0, 1.2))
    out.append(p)
    p = EPiece("EPCrate")
    p.box("Plank", (1.9, 1.9, 1.7), (0, 0, 0.85), bevel=0.06)
    for x in (-0.95, 0.95):
        for y in (-0.95, 0.95):
            p.box("Timber", (0.26, 0.26, 1.8), (x, y, 0.9), bevel=0.04)
    for z in (0.12, 1.62):
        for s in (-0.97, 0.97):
            p.box("Timber", (2.0, 0.2, 0.24), (0, s, z))
            p.box("Timber", (0.2, 2.0, 0.24), (s, 0, z))
    p.beam("Timber", (-0.9, -0.99, 0.25), (0.9, -0.99, 1.5), 0.18, 0.12)
    p.solid((1.95, 1.95, 1.75), (0, 0, 0.87))
    out.append(p)
    p = EPiece("EPFlasks")
    r = random.Random(5)
    for i in range(7):
        x = -1.2 + i * 0.4 + r.uniform(-0.05, 0.05)
        hh = r.uniform(0.35, 0.75)
        mat = ["Spirit", "Glow", "Rune", "Water"][i % 4]
        p.tube(mat, [(x, 0, 0), (x, 0, hh * 0.15), (x, 0, hh * 0.6), (x, 0, hh * 0.75), (x, 0, hh)], [0.1, 0.17, 0.17, 0.07, 0.06], 7)
        p.tube("Plank", [(x, 0, hh), (x, 0, hh + 0.1)], [0.07, 0.07], 6)
    p.spirit((0, -0.3, 0.4))
    out.append(p)
    p = EPiece("EPBooks")
    r = random.Random(6)
    x = -0.7
    while x < 0.7:
        t = r.uniform(0.14, 0.26)
        hh = r.uniform(0.55, 0.8)
        p.box(r.choice(["ClothRed", "Cloth", "Timber", "RockFar"]), (t, 0.55, hh), (x + t / 2, 0, hh / 2), ry=r.uniform(-0.06, 0.06))
        x += t + 0.02
    for k in range(3):
        p.box(["Cloth", "ClothRed", "Sail"][k], (0.75, 0.55, 0.14), (1.2, 0, 0.07 + k * 0.15), rz=r.uniform(-0.3, 0.3))
    out.append(p)
    p = EPiece("EPPlant")
    r = random.Random(7)
    p.tube("StoneDark", [(0, 0, 0), (0, 0, 0.2), (0, 0, 0.9), (0, 0, 1.05)], [0.45, 0.6, 0.72, 0.62], 10)
    p.tube("Moss", [(0, 0, 0.85), (0, 0, 1.0)], [0.62, 0.62], 10)
    for k in range(7):
        a = k / 7 * math.tau
        p.card("Fern" if k % 3 else "FlowerPink", (math.cos(a) * 0.4, math.sin(a) * 0.4, 1.6), 1.5, 1.4, a + math.pi / 2, r.uniform(-0.5, 0.3))
    p.solid((1.4, 1.4, 1.05), (0, 0, 0.52))
    out.append(p)
    p = EPiece("EPCushion")
    p.tube("RockFar", [(0, 0, 0), (0, 0, 0.18), (0, 0, 0.42), (0, 0, 0.5)], [0.75, 0.82, 0.75, 0.5], 10)
    for k in range(4):
        a = k / 4 * math.tau + 0.785
        p.box("Gold", (0.16, 0.16, 0.16), (math.cos(a) * 0.78, math.sin(a) * 0.78, 0.3))
    out.append(p)
    p = EPiece("EPHerbs")
    r = random.Random(8)
    p.beam("Timber", (-1.3, 0, 0), (1.3, 0, 0), 0.14)
    for k in range(5):
        x = -1.0 + k * 0.5
        p.beam("Rope", (x, 0, 0), (x, 0, -0.5), 0.05)
        p.tube(r.choice(["Moss", "Rope", "Moss"]), [(x, 0, -0.45), (x, 0, -0.75), (x, 0, -1.3)], [0.12, 0.22, 0.12], 6)
        p.card("Fern" if k % 2 else "LeavesGold", (x, 0, -1.0), 0.7, 0.9, r.uniform(0, 3), 0)
    out.append(p)
    p = EPiece("EPChest")
    p.box("Plank", (1.8, 1.1, 0.85), (0, 0, 0.43), bevel=0.06)
    p.tube("Plank", [(-0.92, 0, 0.85), (0.92, 0, 0.85)], [0.55, 0.55], 10)
    for x in (-0.6, 0.6):
        p.tube("Gold", [(x, 0, 0.85), (x + 0.08, 0, 0.85)], [0.58, 0.58], 10)
        p.box("Gold", (0.08, 1.16, 0.9), (x + 0.04, 0, 0.45))
    p.box("Rune", (0.22, 0.08, 0.28), (0, -0.58, 0.85))
    p.solid((1.9, 1.15, 1.4), (0, 0, 0.7))
    out.append(p)
    p = EPiece("EPBanner")
    p.tube("Timber", [(-0.95, 0, 4.3), (0.95, 0, 4.3)], [0.09, 0.09], 6)
    for x in (-1.0, 1.0):
        p.box("Gold", (0.18, 0.18, 0.18), (x, 0, 4.3), rz=0.785)
    eb_prism(p, "Cloth", [(-0.8, 0), (0.8, 0), (0.8, -2.8), (0, -3.5), (-0.8, -2.8)][::-1], (0, 0, 4.2), 0, 0.06)
    eb_prism(p, "Gold", [(-0.85, 0), (0.85, 0), (0.85, -0.18), (-0.85, -0.18)], (0, -0.02, 4.05), 0, 0.08)
    eb_prism(p, "Gold", eb_leaf(0.9, 1.5), (0, -0.06, 1.75), 0, 0.04)
    eb_prism(p, "Rune", [(-0.06, 0), (0.06, 0), (0.05, 0.8), (0, 0.98), (-0.05, 0.8)], (0, -0.09, 2.15), 0, 0.04)
    p.box("Gold", (0.5, 0.05, 0.08), (0, -0.1, 2.12))
    p.box("Timber", (0.07, 0.05, 0.3), (0, -0.1, 1.94))
    p.box("Gold", (0.14, 0.05, 0.14), (0, -0.1, 1.76), ry=0.785)
    out.append(p)
    p = EPiece("EPBasket")
    r = random.Random(9)
    p.tube("Rope", [(0, 0, 0), (0, 0, 0.1), (0, 0, 0.45), (0, 0, 0.5)], [0.5, 0.58, 0.68, 0.7], 10)
    for k in range(9):
        a, rr = r.uniform(0, math.tau), r.uniform(0, 0.45)
        p.tube(["ClothRed", "Gold", "Moss"][k % 3], [(math.cos(a) * rr, math.sin(a) * rr, 0.4), (math.cos(a) * rr, math.sin(a) * rr, 0.62)], [0.17, 0.12], 6)
    out.append(p)
    p = EPiece("EPBowl")
    p.tube("Stone", [(0, 0, 0), (0, 0, 0.12), (0, 0, 0.3), (0, 0, 0.42)], [0.25, 0.32, 0.55, 0.62], 10)
    p.tube("Water", [(0, 0, 0.33), (0, 0, 0.37)], [0.52, 0.52], 10)
    p.card("FlowerWhite", (0, 0, 0.5), 0.7, 0.7, 0.4, -1.4)
    p.box("Glow", (0.15, 0.15, 0.2), (0.3, 0.1, 0.48))
    out.append(p)
    p = EPiece("EPLogs")
    r = random.Random(10)
    for row, n in enumerate((4, 3, 2)):
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.78
            L = r.uniform(2.6, 3.2)
            y0 = r.uniform(-0.2, 0.2)
            p.tube("BarkDark" if (i + row) % 3 == 0 else "Bark", [(x, y0 - L / 2, 0.38 + row * 0.66), (x, y0 + L / 2, 0.38 + row * 0.66)], [0.38, 0.38], 7)
            p.tube("BarkPale", [(x, y0 - L / 2 - 0.02, 0.38 + row * 0.66), (x, y0 - L / 2 + 0.03, 0.38 + row * 0.66)], [0.33, 0.33], 7)
    p.tube("Moss", [(0, -1.0, 2.0), (0, 0.2, 2.1), (0.2, 1.0, 1.9)], [0.3, 0.45, 0.2], 6)
    p.solid((3.2, 3.0, 2.2), (0, 0, 1.1))
    out.append(p)
    p = EPiece("EPTea")
    p.tube("Plank", [(0, 0, 0), (0, 0, 0.08)], [0.75, 0.75], 10)
    p.tube("RockFar", [(0, 0, 0.08), (0, 0, 0.2), (0, 0, 0.5), (0, 0, 0.62)], [0.22, 0.34, 0.32, 0.12], 8)
    p.tube("Gold", [(0, 0, 0.62), (0, 0, 0.72)], [0.1, 0.05], 6)
    p.beam("RockFar", (0.3, 0, 0.35), (0.6, 0, 0.55), 0.07)
    p.tube("RockFar", [(-0.3, 0.1, 0.42), (-0.15, 0.15, 0.5), (-0.1, 0.15, 0.55)], [0.05, 0.08, 0.04], 5)
    for k in range(3):
        a = k / 3 * math.tau + 0.4
        p.tube("Sail", [(math.cos(a) * 0.5, math.sin(a) * 0.5, 0.08), (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.26)], [0.09, 0.11], 7)
    out.append(p)
    p = EPiece("EPLamp")
    p.tube("Timber", [(0, 0, 0), (0, 0, 0.1)], [0.35, 0.35], 8)
    elantern(p, (0, 0, 0.62), 0.5)
    out.append(p)
    p = EPiece("EPSword")
    sword(p, (0, 0, 0), L=3.4, wid=0.26, gem=True)
    out.append(p)
    return out


EB_SIMILAR = {"Iron": "Gold", "BarkDark": "Bark", "BarkPale": "Timber", "RockFar": "Cloth", "ClothRed": "Cloth", "Sail": "Plaster", "Plaster": "Sail",
              "StoneDark": "Stone", "Cobble": "Stone", "Rock": "Stone", "Ashlar": "Stone", "Stone": "Ashlar", "LeavesDeep": "Leaves", "LeavesGold": "Leaves",
              "FlowerWhite": "FlowerPink", "Fern": "Vine", "Wisteria": "FlowerPink", "Rope": "Timber", "Spirit": "Rune", "Water": "Rune", "Brass": "Gold"}


def eb_compact(p, most=13):
    """merges the smallest materials into a look-alike one until the piece has at most `most` MeshParts"""
    if "Iron" in p.bms:
        eb_merge(p, "Iron", "Gold" if "Gold" in p.bms else "Timber")
    while len(p.bms) > most:
        tris = {m: sum(len(f.verts) - 2 for f in bm.faces) for m, bm in p.bms.items()}
        cand = sorted((t, m) for m, t in tris.items() if m in EB_SIMILAR and EB_SIMILAR[m] in p.bms and t + tris[EB_SIMILAR[m]] < 19000)
        if not cand:
            break
        eb_merge(p, cand[0][1], EB_SIMILAR[cand[0][1]])


def build_pieces():
    out = [eb_houseA("EHouseA"), eb_houseB("EHouseB"), eb_houseC("EHouseC"), eb_houseD("EHouseD"), eb_houseE("EHouseE"),
           eb_roothouse("ERootHouse"), eb_pod("EPod"), eb_treehouse("ETreeHouse"), eb_pavilion("EPavilion"), eb_tower("ETower"),
           eb_hall("EHall"), eb_stall("EStall"), eb_shrine("EShrine")]
    for p in out:
        eb_compact(p, 13 if p.name != "EHall" else 14)
    return out + eb_props()
