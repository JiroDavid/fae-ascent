"""Helpers for housesa.py (seven tier 3 houses). Runs after craft_lib.py, craft_props.py and craft_build.py in the same
globals: A = the current house, M = its plot frame (origin at the plot centre on the plot floor, front door towards -Y).
Houses have thinner walls than the halls: coursed stone about 0.9 thick and a plaster lining, so a 20 x 24 room fits a
small plot. Every colour comes from city_palette.py through craft_lib's names."""
import sys as _sys

_sys.path.insert(0, ART + r"\plan")
import fterrain as TER  # noqa: E402

MANA = hexc(CITY_TEAL[3])
MANA2 = hexc(CITY_TEAL[1])
PAPER = hexc(CITY_PLASTER[0])
LINEN = hexc(CITY_TRIM[0])
GREENS = tints(*CITY_LAWN, CITY_GREEN_ROOF[1], CITY_GREEN_ROOF[3])
BOOKS = [NAVY, WINE, hexc(CITY_TEAL[2]), hexc(CITY_TIMBER[2]), GOLD, hexc(CITY_GREEN_ROOF[0]), hexc(CITY_TERRA[3])]
FIRE = hexc(CITY_TERRA[4])
CRUST = tints(CITY_GOLD, CITY_TERRA[4], CITY_TIMBER[2])
INSET = 1.3
THICK = 0.9


def hstart(name, pid, seed):
    a = start(name, pid, seed)
    a.plot = pid
    return a


def G(x, y):
    """Ground height under local (x, y), relative to the plot floor (the levelled plots have a platform at 0)."""
    p = PLOTS[A.plot]
    if p.get("levelled"):
        return 0.0
    w = M @ Vector((x, y, 0))
    return TER.h(w.x, w.y) - p["floor"]


def ground_low(pts, step=2.0):
    lo = 0.0
    n = len(pts)
    for i in range(n):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % n])
        k = max(1, int((b - a).length / step))
        for j in range(k + 1):
            q = a.lerp(b, j / k)
            lo = min(lo, G(q.x, q.y))
    return lo


def IW(x, y, yaw):
    """A frame on an inside wall face at local (x, y): yaw 0 back wall, PI front wall, PI/2 west wall, -PI/2 east wall.
    Local -Y points into the room."""
    return M @ frame(x, y, 0, yaw)


# -- shell ---------------------------------------------------------------------------------------------------------------
def footing(OUT, d1=1.1, d2=0.95, z_lo=None):
    A.use("Stone_Base")
    z_lo = (ground_low(offset(OUT, d1)) - 0.65) if z_lo is None else z_lo
    extrude(A.stonework, M, offset(OUT, d1), "z", z_lo, 0.5, LIMED[0])
    extrude(A.stonework, M, offset(OUT, d2), "z", 0.5, 1.15, LIMED[1])
    return z_lo


def hdress(f, x, sill, spring, w, rad=1.6, glass=True, jamb_from=None, sill_stone=True, base=1.0, colours=LIME, key=None):
    """arch_dress() for a house wall: the same voussoirs, keystone, jambs and sill, standing out about half as far."""
    g = A.stonework
    half = w / 2
    if glass:
        n = 10
        pts = [(x - half, sill), (x + half, sill)] + [(x + half * math.cos(PI * i / n), spring + half * math.sin(PI * i / n)) for i in range(n + 1)]
        extrude(A.glow, f, pts, "y", 0.12, 0.24, GLOW)
        A.box(A.R["Body_Frame"], f, (x, 0.2, (sill + spring) / 2 + half * 0.3), (0.3, 0.6, spring - sill + half * 0.6 - 0.4), OAK)
        for s_ in (-1, 1):
            A.box(A.R["Body_Frame"], f, (x + s_ * (w / 4 + 0.025), 0.2, spring), (w / 2 - 0.25, 0.5, 0.3), OAK)
    rr = half + rad / 2
    nv = max(7, round(PI * rr / 1.25))
    nv += 1 - nv % 2
    for i in range(nv + 1):
        t = PI * i / nv
        A.box(g, f, (x + math.cos(t) * rr, -0.55, spring + math.sin(t) * rr), (1.4, 1.2 + 0.2 * (i % 2), rad), rng.choice(colours), 0.1,
              Matrix.Rotation(PI / 2 - t, 3, "Y"))
    k0, k1 = snap(spring + half - 0.1, base), snap(spring + rr + 0.6 + rad / 2, base)
    A.box(g, f, (x, -0.65, (k0 + k1) / 2), (1.8, 1.6, k1 - k0), TRIM[0], 0.12)
    A.box(A.props, f, (x, -1.55, spring + rr + 0.35), (0.6, 0.25, 0.6), key or GOLD)
    j0 = sill if jamb_from is None else jamb_from
    nj = max(1, round((spring - j0) / 1.7))
    hj = (spring - j0) / nj
    for s in (-1, 1):
        for k in range(nj):
            wd = rad * (1.1 if (k + (s > 0)) % 2 == 0 else 0.9)
            b0, b1 = snap(j0 + k * hj + 0.07, base), snap(j0 + (k + 1) * hj - 0.07, base)
            A.box(g, f, (x + s * (half + rad / 2), -0.55, (b0 + b1) / 2), (wd, 1.3, b1 - b0), rng.choice(colours), 0.1)
    if sill_stone:
        A.box(g, f, (x, -0.775, sill - 0.375), (w + 2 * rad * 1.05 + 0.6, 1.55, 0.75), TRIM[1], 0.12)


def hwalls(OUT, OPEN, z0, z1, thick=THICK, big=3.0, courses=(1.5, 1.75, 2.0), colours=LIME, edges=None, extra_holes=None, qp=1.0, key=None):
    """walls() for a house: thinner coursed stone, smaller quoins."""
    n = len(OUT)
    for i in range(n):
        if edges is not None and i not in edges:
            continue
        F = Face(OUT[i], OUT[(i + 1) % n])
        ops = [o for o in OPEN if edge_of(OUT, o[0]) == i]
        hl = [hole(F, o, z0) for o in ops] + list((extra_holes or {}).get(i, []))
        masonry(F.f, -F.L / 2, F.L / 2, z0 + 0.09 * (i % 2), z1 - 0.09 * (i % 2), hl, thick=thick, big=big, courses=courses, colours=colours, out_max=0.15)
        for o in ops:
            pt, kind, w, sill, spring, rad = o
            if kind in ("door", "open"):
                hdress(F.f, F.lx(pt), sill, spring, w, rad, glass=False, jamb_from=max(sill, z0 + 0.02), sill_stone=False, base=z0, colours=colours, key=key)
            else:
                hdress(F.f, F.lx(pt), sill, spring, w, rad, base=z0, colours=colours, key=key)
    for i in range(n):
        if edges is not None and (i not in edges or (i - 1) % n not in edges):
            continue
        a, v, c = OUT[i - 1], OUT[i], OUT[(i + 1) % n]
        if turn(a, v, c) > 0:
            quoins(v, Face(a, v).n, Face(v, c).n, z0, z1, 2.6, 1.6, qp)


def hlinings(OUT, OPEN, z0, z1, colour=PLASTER_IN, inset=INSET, tl=1.1, wains=4.0, edges=None, extra=None, stagger=0.0):
    """Plaster linings inset from the outline with the openings cut through, a panelled wainscot; reflex corners kept clean."""
    ROOM = offset(OUT, -inset)
    n = len(ROOM)
    for i in range(n):
        if edges is not None and i not in edges:
            continue
        a, b, c, d = ROOM[i - 1], ROOM[i], ROOM[(i + 1) % n], ROOM[(i + 2) % n]
        F = Face(b, c)
        Fo = Face(OUT[i], OUT[(i + 1) % n])
        holes = []
        for o in OPEN:
            if edge_of(OUT, o[0]) == i:
                holes.append(hole(F, (tuple(Vector(o[0]) - Fo.n * inset),) + tuple(o[1:]), z0))
        holes += list((extra or {}).get(i, []))
        rs, re = turn(a, b, c) < 0, turn(b, c, d) < 0
        x0, x1 = -F.L / 2, F.L / 2 + (-tl if re else tl)
        holed_wall(A.body, F.f, x0, x1, -tl, 0.0, z0 + stagger * (i % 2), z1 - stagger * (i % 2), holes, colour)
        if wains:
            ws, we = x0 + (tl + 0.3 if rs else 0.3), F.L / 2 - (tl + 0.3 if re else 0.3)
            low = [(h[0] - 0.1, h[1] + 0.1, z0 - 0.1, z0 + wains + 0.1) for h in holes if h[2] < z0 + wains]
            holed_wall(A.body, F.f, ws, we, 0.0, 0.22, z0, z0 + wains - 0.4, low, OAK2)
            holed_wall(A.body, F.f, ws, we, 0.0, 0.4, z0 + wains - 0.4, z0 + wains, low, OAK)
            k = int((we - ws) // 3.2)
            for j in range(k):
                px = ws + 1.6 + j * (we - ws) / k
                if not any(h[0] - 1.2 < px < h[1] + 1.2 for h in low):
                    A.box(A.body, F.f, (px, 0.3, z0 + (wains - 0.4) / 2), (2.2, 0.16, wains - 1.6), LIGHTWOOD)
    return ROOM


def upper(R, z0, h, bays, shutters=None, flowers=False, posts=True, skip=()):
    """A half-timbered storey on rectangle R = (x0, y0, x1, y1): plaster walls 1 thick inside the line, timbers outside,
    posts and window glow inside. bays: one string per face (0 front, 1 east, 2 back, 3 west)."""
    o = rect(*R)
    bi = A.R["Body_Interior"]
    for i in range(4):
        if i in skip:
            continue
        F = Face(o[i], o[(i + 1) % 4], z0)
        side = i in (1, 3)
        L = F.L - (2.3 if side else 0.0)
        A.box(A.body, F.f, (0, 0.675, h / 2), (L, 0.95, h), PLASTERS[i % 2])
        if not bays.get(i):
            continue
        A.timber(F.f, F.L, h, bays[i], shutters, flowers and i == 0, side)
        n = len(bays[i])
        step = F.L / n
        if posts:
            for k in range(n + 1):
                x = -F.L / 2 + k * step
                if side and k in (0, n):
                    continue
                lim = L / 2 - 0.4 if side else L / 2 - 1.6
                A.box(bi, F.f, (max(-lim, min(lim, x)), 1.32, h / 2), (0.7, 0.34, h - 0.2), OAK)
        for k, kind in enumerate(bays[i]):
            if kind in "ws":
                x = -F.L / 2 + (k + 0.5) * step
                w = min(step - 2.0, 4.4 if kind == "w" else 2.8)
                tall = h * (0.46 if kind == "w" else 0.34)
                A.box(A.glow, F.f, (x, 1.21, h * 0.57), (w, 0.1, tall), GLOW)
                for s in (-1, 1):
                    A.box(bi, F.f, (x + s * (w / 2 + 0.2), 1.27, h * 0.57), (0.4, 0.22, tall + 0.8), OAK2)
                    A.box(bi, F.f, (x, 1.32, h * 0.57 + s * (tall / 2 + 0.2)), (w, 0.4, 0.4), OAK2)


def belt(OUT, z, h=0.6):
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.35, 1.05, z, z + h, TRIM)


def planks(x0, x1, y0, y1, z_top, w=1.25, g=None, along="x"):
    """A plank floor: boards along x (or y) in rows, ends staggered, top at z_top."""
    g = g or A.R["Stone_Base"]
    if along == "y":
        n = max(1, round((x1 - x0) / w))
        for k in range(n):
            xa, xb = x0 + k * (x1 - x0) / n, x0 + (k + 1) * (x1 - x0) / n
            cut = [y0] + sorted(rng.uniform(y0 + 2, y1 - 2) for _ in range(2)) + [y1]
            for j, (a, b) in enumerate(zip(cut, cut[1:])):
                if b - a > 0.6:
                    A.box(g, M, ((xa + xb) / 2, (a + b) / 2, z_top - 0.17), (xb - xa - 0.1, b - a - 0.1, 0.34), (LIGHTWOOD, OAK2, TIMBER)[(k + j) % 3])
        return
    n = max(1, round((y1 - y0) / w))
    for k in range(n):
        ya, yb = y0 + k * (y1 - y0) / n, y0 + (k + 1) * (y1 - y0) / n
        cut = [x0] + sorted(rng.uniform(x0 + 2, x1 - 2) for _ in range(2)) + [x1]
        for j, (a, b) in enumerate(zip(cut, cut[1:])):
            if b - a > 0.6:
                A.box(g, M, ((a + b) / 2, (ya + yb) / 2, z_top - 0.17), (b - a - 0.1, yb - ya - 0.1, 0.34), (LIGHTWOOD, OAK2, TIMBER)[(k + j) % 3])


def deck(x0, x1, y0, y1, z_top, holes=(), joists="x", jspan=None, th=0.6):
    """An upper floor: a slab with rectangular holes (hx0, hx1, hy0, hy1) and joists under it, in Body_Interior."""
    b = A.R["Body_Interior"]
    rects = [(x0, x1, y0, y1)]
    for hx0, hx1, hy0, hy1 in holes:
        out = []
        for a0, a1, b0, b1 in rects:
            if hx1 <= a0 or hx0 >= a1 or hy1 <= b0 or hy0 >= b1:
                out.append((a0, a1, b0, b1))
                continue
            cx0, cx1, cy0, cy1 = max(a0, hx0), min(a1, hx1), max(b0, hy0), min(b1, hy1)
            for r in ((a0, cx0, b0, b1), (cx1, a1, b0, b1), (cx0, cx1, b0, cy0), (cx0, cx1, cy1, b1)):
                if r[1] - r[0] > 0.05 and r[3] - r[2] > 0.05:
                    out.append(r)
        rects = out
    for a0, a1, b0, b1 in rects:
        A.box(b, M, ((a0 + a1) / 2, (b0 + b1) / 2, z_top - th / 2), (a1 - a0, b1 - b0, th), OAK2)
    # joists across the short way, stopped at the holes
    if joists == "x":
        k = int((x1 - x0 - 1.0) / 2.6)
        for j in range(k + 1):
            x = x0 + 0.8 + j * (x1 - x0 - 1.6) / max(1, k)
            spans = [jspan or (y0 + 0.3, y1 - 0.3)]
            for hx0, hx1, hy0, hy1 in holes:
                if hx0 - 0.4 < x < hx1 + 0.4:
                    spans = [p for s0, s1 in spans for p in ((s0, min(s1, hy0 - 0.05)), (max(s0, hy1 + 0.05), s1)) if p[1] - p[0] > 0.5]
            for s0, s1 in spans:
                A.box(b, M, (x, (s0 + s1) / 2, z_top - th - 0.4), (0.6, s1 - s0, 0.8), OAK)
    else:
        k = int((y1 - y0 - 1.0) / 2.6)
        for j in range(k + 1):
            y = y0 + 0.8 + j * (y1 - y0 - 1.6) / max(1, k)
            spans = [jspan or (x0 + 0.3, x1 - 0.3)]
            for hx0, hx1, hy0, hy1 in holes:
                if hy0 - 0.4 < y < hy1 + 0.4:
                    spans = [p for s0, s1 in spans for p in ((s0, min(s1, hx0 - 0.05)), (max(s0, hx1 + 0.05), s1)) if p[1] - p[0] > 0.5]
            for s0, s1 in spans:
                A.box(b, M, ((s0 + s1) / 2, y, z_top - th - 0.4), (s1 - s0, 0.6, 0.8), OAK)


def spiral(cx, cy, r, z0, z1, n, a0, per_turn=12, r_in=0.7, exits=(), g=None):
    """A spiral stair of n oak wedges round an oak post, rising counter-clockwise from angle a0; a rail of balusters on
    the outer edge except on the first steps and the exit steps (indices in exits)."""
    g = g or A.R["Body_Interior"]
    rise = (z1 - z0) / n
    da = 2 * PI / per_turn
    tops = []
    for i in range(n):
        a, b = a0 + i * da, a0 + (i + 1) * da
        top = z0 + (i + 1) * rise
        bot = z0 - 0.25 if i == 0 else top - 0.55
        pts = [(cx + r_in * math.cos(a), cy + r_in * math.sin(a))] + [(cx + r * math.cos(a + (b - a) * k / 3), cy + r * math.sin(a + (b - a) * k / 3)) for k in range(4)] \
            + [(cx + r_in * math.cos(b), cy + r_in * math.sin(b))]
        extrude(g, M, pts, "z", bot, top, LIGHTWOOD if i % 2 else OAK2)
        tops.append((a, b, top))
    A.tube(g, M, cx, cy, z0 - 0.3, z1 + 3.6, r_in + 0.05, r_in + 0.05, OAK, 12)
    A.tube(A.props, M, cx, cy, z1 + 3.6, z1 + 4.2, r_in + 0.3, r_in + 0.1, GOLD, 12)
    for i, (a, b, top) in enumerate(tops):
        if i < 3 or i in exits or i - 1 in exits:
            continue
        m = (a + b) / 2
        A.box(g, M, (cx + (r - 0.25) * math.cos(m), cy + (r - 0.25) * math.sin(m), top + 1.65), (0.3, 0.3, 3.3), OAK)
        if i + 1 < len(tops) and i + 1 not in exits:
            m2 = (tops[i + 1][0] + tops[i + 1][1]) / 2
            A.beam(M, (cx + (r - 0.25) * math.cos(m), cy + (r - 0.25) * math.sin(m), top + 3.3),
                   (cx + (r - 0.25) * math.cos(m2), cy + (r - 0.25) * math.sin(m2), tops[i + 1][2] + 3.3), 0.35, 0.35, OAK2, (0, 0, 1), g)
    return rise


def railing(pts, z, g=None, h=3.2, closed=False):
    """A timber balustrade along a polyline of local (x, y) points standing on z."""
    g = g or A.R["Body_Interior"]
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if closed else [])
    for si, (a, b) in enumerate(segs):
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        if L < 0.3:
            continue
        f = M @ frame((a.x + b.x) / 2, (a.y + b.y) / 2, z, math.atan2(b.y - a.y, b.x - a.x))
        A.box(g, f, (0, 0, h - 0.2 + 0.08 * (si % 2)), (L + 0.5, 0.5, 0.4), OAK2)
        A.box(g, f, (0, 0, 0.9), (L, 0.3, 0.3), OAK2)
        n = max(1, round(L / 1.2))
        for k in range(n + 1):
            if (k == 0 and si > 0) or (k == n and closed and si == len(segs) - 1):
                continue
            A.box(g, f, (-L / 2 + k * L / n, 0, (h - 0.4) / 2 + 0.02), (0.7 if k in (0, n) else 0.28, 0.7 if k in (0, n) else 0.28, h - 0.44), OAK)


def stair(x, y, length, z0, z1, w=4.0, yaw=0.0, rail=1, g=None):
    """A straight solid stair from local (x, y) rising along its +Y (turned by yaw) from z0 to z1 over length."""
    g = g or A.R["Body_Interior"]
    f = M @ frame(x, y, 0, yaw)
    n = max(2, math.ceil((z1 - z0) / 1.1))
    rise, tread = (z1 - z0) / n, length / n
    for k in range(n):
        top = z0 + (k + 1) * rise
        A.box(g, f, (0, (k + 0.5) * tread, (z0 - 0.3 + top) / 2), (w, tread, top - z0 + 0.3), LIGHTWOOD if k % 2 else OAK2)
        A.box(A.props, f, (0, (k + 0.06) * tread, top + 0.04), (w - 0.3, 0.3, 0.1), OAK)
    if rail:
        s = rail
        for k in range(0, n, 2):
            top = z0 + (k + 1) * rise
            A.box(g, f, (s * (w / 2 - 0.25), (k + 0.5) * tread, top + 1.7), (0.3, 0.3, 3.4), OAK)
        A.beam(f, (s * (w / 2 - 0.25), 0.2, z0 + rise + 3.3), (s * (w / 2 - 0.25), length, z1 + 3.3), 0.4, 0.45, OAK2, (1, 0, 0), g)
        A.beam(f, (s * (w / 2 + 0.2), 0.0, z0 + 0.4), (s * (w / 2 + 0.2), length, z1 - 0.3), 1.1, 0.4, OAK, (1, 0, 0), g)
    return rise, tread


def stoop(x, y_wall, w, depth=2.4, flights=(0,), tread=1.15, zlo=None):
    """A stone landing at the floor in front of a door (wall's outer face line y_wall, front towards -y) and steps down to
    the ground: flight 0 straight out to the front, -1 / 1 along the facade to the west / east."""
    A.use("Stone_Base")
    zt = FL - 0.03
    pts = [(x - w / 2 - 6, y_wall - depth - 6), (x + w / 2 + 6, y_wall - depth - 6), (x + w / 2 + 6, y_wall), (x - w / 2 - 6, y_wall)]
    lo = ground_low(pts) if zlo is None else zlo
    A.box(A.stonework, M, (x, y_wall - depth / 2, (zt + lo - 0.9) / 2), (w, depth, zt - lo + 0.9), TRIM[1], 0.1)
    for fl in flights:
        if fl == 0:
            gy = G(x, y_wall - depth - 2.0)
            n = max(1, math.ceil((zt - gy) / 0.8) - 1)
            rise = (zt - gy) / (n + 1)
            yy = y_wall - depth
            for k in range(n):
                top = zt - (k + 1) * rise
                A.box(A.stonework, M, (x, yy - tread / 2, (top + lo - 1.0 - 0.07 * k) / 2), (w + 0.8 + 0.8 * k, tread, top - lo + 1.0 + 0.07 * k),
                      TRIM[0] if k % 2 else LIMED[0], 0.1)
                yy -= tread
        else:
            ex = x + fl * w / 2
            gx = G(ex + fl * 3.0, y_wall - depth / 2)
            n = max(1, math.ceil((zt - gx) / 0.8) - 1)
            rise = (zt - gx) / (n + 1)
            xx = ex
            for k in range(n):
                top = zt - (k + 1) * rise
                A.box(A.stonework, M, (xx + fl * tread / 2, y_wall - (depth - 0.1 * (k + 1)) / 2, (top + lo - 1.0 - 0.07 * k) / 2),
                      (tread, depth - 0.1 * (k + 1), top - lo + 1.0 + 0.07 * k), TRIM[0] if k % 2 else LIMED[0], 0.1)
                xx += fl * tread
    return lo


def threshold(x, y, w, yaw=0.0, inset=INSET, out=0.85):
    """The door sill through the wall (outline point x, y; local +Y of yaw into the room), top at FL."""
    f = M @ frame(x, y, 0, yaw)
    A.box(A.R["Stone_Base"], f, (0, (inset - out) / 2, FL - 0.2), (w + 0.6, inset + out, 0.4), TRIM[0])


def wall_mana(f, x, z, reach=3.2):
    """An iron bracket from a wall face (f, -Y out) carrying a mana-crystal lantern."""
    A.box(A.props, f, (x, -0.9, z + 0.5), (0.9, 0.6, 2.4), IRON)
    A.beam(f, (x, -0.9, z + 1.4), (x, -reach, z + 1.4), 0.3, 0.3, IRON, (1, 0, 0), A.props)
    A.beam(f, (x, -0.9, z - 0.3), (x, -(reach - 0.5), z + 1.3), 0.16, 0.16, IRON, (1, 0, 0), A.props)
    mana_lantern(f, x, -reach, z + 1.25, 0.75)


# -- roofs ---------------------------------------------------------------------------------------------------------------
def _tile_row(r, m, rows, point, width_at, tile, colours, kick=True):
    for i in range(rows):
        y0, z0_ = point(i / rows)
        y1, z1_ = point((i + 1) / rows)
        w0, w1 = width_at(i / rows), width_at((i + 1) / rows)
        verts = [(-w0 + 0.2, y0, z0_ - 0.55), (-w1 + 0.2, y1, z1_ - 0.55), (-w1 + 0.2, y1, z1_ - 0.2), (-w0 + 0.2, y0, z0_ - 0.2),
                 (w0 - 0.2, y0, z0_ - 0.55), (w1 - 0.2, y1, z1_ - 0.55), (w1 - 0.2, y1, z1_ - 0.2), (w0 - 0.2, y0, z0_ - 0.2)]
        A.add(r, m, verts, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], TIMBER_DARK)
        t2 = min(1.0, (i + 1.4) / rows)
        y2, z2 = point(t2)
        along = Vector((0, y2 - y0, z2 - z0_))
        length = along.length
        u = along / length
        normal = Vector((1, 0, 0)).cross(u)
        if normal.z < 0:
            normal = -normal
        wa, wb = w0, width_at(t2)
        x = -w0 - (tile * 0.4 if i % 2 else 0)
        while x < w0 - 0.05:
            wide = tile * rng.uniform(0.85, 1.15)
            a, c = max(x, -w0), min(x + wide, w0)
            x += wide
            if c - a < 0.4:
                continue
            a1, c1 = max(a, -wb), min(c, wb)
            if c1 - a1 < 0.15:
                mid = max(-wb, min(wb, (a + c) / 2))
                a1, c1 = mid - 0.07, mid + 0.07
            base = Vector((0, y0, z0_))
            pts = [(a + 0.06, 0.0, 0.28), (c - 0.06, 0.0, 0.28), (c1 - 0.06, length, 0.02), (a1 + 0.06, length, 0.02)]
            verts = [base + Vector((px, 0, 0)) + u * al + normal * off for px, al, off in pts]
            verts += [base + Vector((px, 0, 0)) + u * al + normal * (off - 0.2) for px, al, off in pts]
            A.add(r, m, verts, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], rng.choice(colours))


def hip_roof(cx, cy, z, w, d, rise, colours=None, tile=2.6, ridge_cap=True):
    """A hipped roof over the eave rectangle w x d centred on (cx, cy), eaves at z; a pyramid when w == d."""
    colours = colours or TERRA
    r = A.roof
    hw, hd = w / 2, d / 2
    run = min(hw, hd)
    for side in range(4):
        yaw = side * PI / 2
        ex, ey = [(cx, cy - hd), (cx + hw, cy), (cx, cy + hd), (cx - hw, cy)][side]
        half_e = hw if side % 2 == 0 else hd
        half_r = max(0.0, half_e - run)
        m = M @ frame(ex, ey, 0, yaw)
        rows = max(4, round(math.hypot(run, rise) / 2.2))

        def point(t, run=run):
            return run * t, z + rise * t + 0.6 * max(0.0, 1 - t / 0.14) ** 2

        def width_at(t, he=half_e, hr=half_r):
            return max(0.08, he - (he - hr) * t)
        _tile_row(r, m, rows, point, width_at, tile, colours)
        ye, ze = point(0)
        A.box(r, m, (0, ye + 0.1, ze - 0.35), (2 * half_e - 0.5, 0.35, 0.55), TIMBER)
        if side % 2 == 0:
            for s in (-1, 1):
                A.beam(m, (s * (half_e - 0.15), 0.15, z + 0.25), (s * max(half_r, 0.01), run, z + rise + 0.05), 0.75, 0.5, TIMBER, (0, -1, 1), r)
    if ridge_cap and abs(hw - hd) > 0.2:
        L = 2 * abs(hw - hd)
        f = M @ frame(cx, cy, 0, 0 if hw > hd else PI / 2)
        A.box(r, f, (0, 0, z + rise + 0.1), (L + 0.6, 0.9, 0.6), colours[-1])
    A.box(r, M, (cx, cy, z + rise + 0.6), (0.6, 0.6, 1.4), GOLD) if abs(hw - hd) <= 0.2 else None


def dome(cx, cy, z, r, colours=None, rings=7, n=24, ribs=8):
    """A ribbed dome of stacked frusta, ribs and a gold finial."""
    colours = colours or TEAL
    g = A.roof
    for k in range(rings):
        a0, a1 = PI / 2 * k / rings, PI / 2 * (k + 1) / rings
        A.tube(g, M, cx, cy, z + r * math.sin(a0), z + r * math.sin(a1), r * math.cos(a0), max(0.15, r * math.cos(a1)), colours[k % len(colours)], n)
    for j in range(ribs):
        t = 2 * PI * (j + 0.5) / ribs
        for k in range(rings):
            a0, a1 = PI / 2 * k / rings, PI / 2 * (k + 1) / rings
            p0 = (cx + math.cos(t) * (r * math.cos(a0) + 0.1), cy + math.sin(t) * (r * math.cos(a0) + 0.1), z + r * math.sin(a0) + 0.05)
            p1 = (cx + math.cos(t) * (r * math.cos(a1) + 0.1), cy + math.sin(t) * (r * math.cos(a1) + 0.1), z + r * math.sin(a1) + 0.05)
            if k < rings - 1:
                A.beam(M, p0, p1, 0.4, 0.3, TEALD[0], (math.cos(t), math.sin(t), 0), g)
    A.tube(g, M, cx, cy, z + r - 0.1, z + r + 0.6, 0.5, 0.35, GOLD, 8)
    A.box(g, M, (cx, cy, z + r + 1.4), (0.25, 0.25, 1.6), GOLD)


def round_tower(cx, cy, r, z0, z1, slits=(), n=20, colours=None):
    """A coursed round drum on a solid core, openings at (angle, za, zb) left out and dressed."""
    colours = colours or LIME
    A.tube(A.stonework, M, cx, cy, z0, z1, r - 0.6, r - 0.6, CORE_C, n + 4)
    chord = 2 * (r + 0.6) * math.tan(PI / n) * 1.02
    z, row = z0, 0
    while z < z1 - 0.2:
        h = min(rng.choice((1.5, 1.75, 2.0)), z1 - z)
        if z1 - z - h < 0.8:
            h = z1 - z
        for i in range(n):
            t = (i + 0.5 * (row % 2)) * 2 * PI / n
            if any(abs(math.atan2(math.sin(t - a), math.cos(t - a))) * r < 1.5 and za - 0.2 < z + h and z < zb + 0.2 for a, za, zb in slits):
                continue
            o = rng.uniform(0.0, 0.25)
            A.box(A.stonework, M @ frame(cx, cy, 0, t), (r - 0.2 + o / 2, 0, z + h / 2), (1.2 + o, chord, h - 0.14 - 0.12 * (i % 2)), rng.choice(colours), 0.1)
        z += h
        row += 1
    for a, za, zb in slits:
        tf = M @ frame(cx, cy, 0, a)
        A.box(A.glow, tf, (r - 0.55, 0, (za + zb) / 2), (0.3, 1.6, zb - za), GLOW)
        A.box(A.stonework, tf, (r + 0.15, 0, zb + 0.35), (1.4, 3.6, 0.7), TRIM[0], 0.1)
        A.box(A.stonework, tf, (r + 0.15, 0, za - 0.3), (1.6, 3.4, 0.6), TRIM[1], 0.1)
        for s in (-1, 1):
            A.box(A.stonework, tf @ frame(0, s * 1.5, 0), (r + 0.1, 0, (za + zb) / 2), (1.2, 0.8, zb - za), TRIM[0], 0.08)


# -- furniture -----------------------------------------------------------------------------------------------------------
def chair(x, y, yaw=0.0, z=FL, back=True, cushion=None):
    """A chair, its own Seat mesh, seat top 2.2 over z, facing local -Y."""
    g = A.piece("Seat")
    f = F_(x, y, z, yaw)
    A.box(g, f, (0, 0, 2.02), (2.0, 2.0, 0.36), LIGHTWOOD)
    legs(g, f, 2.0, 2.0, 1.84, 0.32, 0.3)
    A.box(g, f, (0, 0, 0.7), (1.4, 0.25, 0.25), OAK2)
    if cushion:
        A.box(g, f, (0, -0.05, 2.25), (1.6, 1.6, 0.1), cushion)
    if back:
        for s in (-1, 1):
            A.box(g, f, (s * 0.84, 0.84, 3.6), (0.3, 0.3, 2.8), OAK)
        A.box(g, f, (0, 0.84, 4.75), (2.0, 0.3, 0.5), OAK2)
        A.box(g, f, (0, 0.84, 3.6), (1.4, 0.2, 0.35), OAK2)
    return g


def armchair(x, y, yaw=0.0, z=FL, colour=None):
    g = A.piece("Seat")
    f = F_(x, y, z, yaw)
    c = colour or WINE
    A.box(g, f, (0, 0.1, 1.0), (3.4, 3.0, 1.6), OAK2)
    A.box(g, f, (0, -0.1, 2.0), (2.4, 2.4, 0.4), c)
    A.box(g, f, (0, 1.35, 3.6), (3.4, 0.6, 3.6), c)
    for s in (-1, 1):
        A.box(g, f, (s * 1.45, 0.1, 2.7), (0.6, 3.0, 1.1), c)
        A.box(g, f, (s * 1.45, -0.25, 3.33), (0.8, 2.4, 0.16), OAK)
    A.box(A.props, f, (0, 1.68, 5.0), (2.8, 0.1, 0.3), GOLD)
    return g


def dtable(x, y, w, d, yaw=0.0, z=FL, h=3.4, piece=True, round_=False, cloth=None):
    """A table (its own Counter mesh when it matters), top at z + h."""
    g = A.piece("Counter") if piece else A.R["Body_Interior"]
    f = F_(x, y, z, yaw)
    if round_:
        A.tube(g, f, 0, 0, h - 0.4, h, w / 2, w / 2, LIGHTWOOD, 16)
        A.tube(g, f, 0, 0, 0.0, h - 0.4, 0.5, 0.4, OAK, 8)
        A.tube(g, f, 0, 0, 0.0, 0.3, 1.4, 1.2, OAK2, 8)
        if cloth:
            A.tube(A.props, f, 0, 0, h, h + 0.08, w / 2 - 0.5, w / 2 - 0.5, cloth, 16)
        return g, f
    A.box(g, f, (0, 0, h - 0.2), (w, d, 0.4), LIGHTWOOD)
    legs(g, f, w, d, h - 0.4, 0.45, 0.4)
    A.box(g, f, (0, 0, 0.8), (w - 1.0, 0.3, 0.3), OAK2)
    if cloth:
        A.box(A.props, f, (0, 0, h + 0.04), (min(1.6, w * 0.3), d + 0.3, 0.08), cloth)
    return g, f


def bed(x, y, yaw=0.0, z=FL, double=False, cover=NAVY, canopy=False):
    """A bed (its own Bed mesh): head against the wall towards local +Y."""
    g = A.piece("Bed")
    f = F_(x, y, z, yaw)
    W, L = (5.4 if double else 3.6), 7.8
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(g, f, (sx * (W / 2 - 0.25), sy * (L / 2 - 0.25), 0.75), (0.5, 0.5, 1.5), OAK)
    A.box(g, f, (0, 0, 1.3), (W - 0.2, L - 0.2, 0.6), OAK2)
    A.box(g, f, (0, 0.05, 2.0), (W - 0.6, L - 0.7, 0.8), LINEN)
    A.box(g, f, (0, -L * 0.14, 2.35), (W - 0.2, L * 0.6, 0.35), cover)
    A.box(A.props, f, (0, -L * 0.14 + L * 0.3 - 0.4, 2.56), (W - 0.1, 0.5, 0.1), GOLD)
    for s in ((-1, 1) if double else (0,)):
        A.box(g, f, (s * W / 4, L / 2 - 1.3, 2.6), (W / 2 - 0.5 if double else W - 1.0, 1.3, 0.5), PAPER)
    A.box(g, f, (0, L / 2 - 0.15, 2.6), (W + 0.2, 0.3, 5.2), OAK)
    A.box(g, f, (0, L / 2 - 0.35, 4.4), (W - 0.6, 0.12, 1.2), OAK2)
    A.box(g, f, (0, -L / 2 + 0.15, 1.6), (W + 0.2, 0.3, 3.2), OAK)
    if canopy:
        for sx in (-1, 1):
            for sy in (-1, 1):
                A.box(g, f, (sx * (W / 2 + 0.05), sy * (L / 2 - 0.05), 4.6), (0.4, 0.4, 9.2), OAK)
        A.box(A.props, f, (0, 0, 9.35), (W + 0.6, L + 0.4, 0.3), OAK2)
        A.box(A.props, f, (0, 0, 9.7), (W, L - 0.4, 0.4), cover)
    return g


def chest(x, y, yaw=0.0, z=FL, w=3.2, colour=None, gold=False):
    f = F_(x, y, z, yaw)
    p = A.props
    A.box(p, f, (0, 0, 0.9), (w, 1.9, 1.8), colour or OAK2)
    A.box(p, f, (0, 0, 2.05), (w + 0.24, 2.2, 0.5), OAK)
    for s in (-1, 1):
        A.box(p, f, (s * (w / 2 - 0.4), 0, 1.25), (0.3, 2.1, 2.1), IRON)
    A.box(p, f, (0, -1.02, 1.6), (0.5, 0.12, 0.6), GOLD)
    if gold:
        for k in range(6):
            A.props.blob(f @ Vector((rng.uniform(-w / 2 + 0.6, w / 2 - 0.6), rng.uniform(-0.5, 0.5), 2.45)), 0.32, GOLD, 0.6)


def wardrobe(f, x, w=4.0, h=8.0, depth=1.8, z0=FL):
    """A tall cupboard against a wall frame (-Y into the room), standing on z0."""
    b = A.R["Body_Interior"]
    f = f @ frame(0, 0, z0)
    A.box(b, f, (x, -depth / 2, h / 2), (w, depth, h), OAK2)
    A.box(b, f, (x, -depth / 2 - 0.05, h + 0.2), (w + 0.5, depth + 0.4, 0.4), OAK)
    for s in (-1, 1):
        A.box(A.props, f, (x + s * w / 4, -depth - 0.06, h / 2), (w / 2 - 0.5, 0.12, h - 1.4), LIGHTWOOD)
        A.box(A.props, f, (x + s * 0.3, -depth - 0.18, h / 2), (0.2, 0.15, 0.7), GOLD)


def bookcase(f, x, L, z0=FL, H=9.0, depth=1.3, shelves=5, glow_book=False):
    """A tall bookcase on a wall frame (-Y into the room) packed with books."""
    b = A.R["Body_Interior"]
    A.box(b, f, (x, -0.15, z0 + H / 2), (L, 0.3, H), OAK)
    for s in (-1, 1):
        A.box(b, f, (x + s * (L / 2 - 0.2), -depth / 2, z0 + H / 2), (0.4, depth, H), OAK2)
    A.box(b, f, (x, -depth / 2 - 0.05, z0 + H + 0.2), (L + 0.4, depth + 0.3, 0.4), OAK)
    gap = (H - 0.6) / shelves
    for k in range(shelves):
        z = z0 + 0.3 + k * gap
        A.box(b, f, (x, -depth / 2 - 0.02, z), (L - 0.8, depth - 0.34, 0.25), OAK2)
        xx = x - L / 2 + 0.55
        while xx < x + L / 2 - 0.9:
            bw = rng.uniform(0.3, 0.6)
            bh = rng.uniform(gap * 0.5, gap * 0.8)
            if rng.random() < 0.08:
                xx += 0.6
                continue
            A.box(A.props, f, (xx + bw / 2, -depth / 2 - 0.1, z + 0.125 + bh / 2), (bw - 0.06, depth - 0.6, bh), rng.choice(BOOKS))
            xx += bw
    if glow_book:
        A.box(A.glow, f, (x, -depth / 2 - 0.1, z0 + 0.3 + 2 * gap + 0.9), (0.5, depth - 0.7, 1.4), MANA)


def jars(f, x, L, z, depth=1.2, colours=None, glow=0):
    """A shelf with jars and bottles on a wall frame."""
    b = A.R["Body_Interior"]
    A.box(b, f, (x, -depth / 2, z), (L, depth, 0.25), OAK2)
    for s in (-1, 1):
        A.beam(f, (x + s * (L / 2 - 0.5), -0.1, z - 1.2), (x + s * (L / 2 - 0.5), -depth + 0.2, z - 0.15), 0.3, 0.3, OAK, (1, 0, 0), b)
    xx, k = x - L / 2 + 0.4, 0
    while xx < x + L / 2 - 0.7:
        r = rng.uniform(0.25, 0.42)
        hgt = rng.uniform(0.7, 1.3)
        cols = colours or [hexc(CITY_TEAL[0]), hexc(CITY_GREEN_ROOF[1]), GOLD, WINE, LINEN]
        if glow and k % 4 == 1:
            A.tube(A.glow, f, xx + r, -depth / 2, z + 0.13, z + 0.13 + hgt, r, r * 0.8, MANA, 8)
        else:
            A.tube(A.props, f, xx + r, -depth / 2, z + 0.13, z + 0.13 + hgt, r, r * 0.8, rng.choice(cols), 8)
            A.tube(A.props, f, xx + r, -depth / 2, z + 0.13 + hgt, z + 0.33 + hgt, r * 0.45, r * 0.45, OAK2, 6)
        xx += 2 * r + 0.15
        k += 1


def hearth(f, w=7.0, h=9.0, z0=FL, depth=2.2, mantel_swords=True, fire=FIRE):
    """A stone fireplace against a wall frame f (origin on the wall face, -Y into the room): hearth slab, jambs, oak
    mantel, a tapered hood, a fire with logs, crossed swords over the mantel."""
    s = A.R["Stone_Chimney"]
    A.box(s, f, (0, -depth / 2 - 0.5, z0 + 0.15), (w + 1.6, depth + 1.0, 0.3), LIMED[0], 0.08)
    for k in (-1, 1):
        A.box(s, f, (k * (w / 2 - 0.75), -depth / 2, z0 + 2.7), (1.5, depth, 5.1), LIME[2 + (k > 0)], 0.1)
    A.box(s, f, (0, -depth / 2, z0 + 5.75), (w, depth, 1.1), LIME[0], 0.1)
    A.box(A.R["Body_Interior"], f, (0, -depth / 2 - 0.25, z0 + 6.55), (w + 1.0, depth + 0.6, 0.5), OAK)
    hood = [(-w / 2 + 0.3, -depth + 0.1, z0 + 6.8), (w / 2 - 0.3, -depth + 0.1, z0 + 6.8), (w / 2 - 0.3, 0.0, z0 + 6.8), (-w / 2 + 0.3, 0.0, z0 + 6.8),
            (-w / 2 + 1.3, -depth + 0.8, z0 + h), (w / 2 - 1.3, -depth + 0.8, z0 + h), (w / 2 - 1.3, 0.0, z0 + h), (-w / 2 + 1.3, 0.0, z0 + h)]
    A.add(s, f, hood, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], LIME[1])
    A.box(s, f, (0, -0.3, z0 + 2.6), (w - 2.8, 0.6, 5.0), CORE_C)
    for k in range(3):
        lf = f @ frame(0.9 * (k - 1), -1.0 - 0.2 * (k % 2), z0 + 0.65 + 0.35 * (k == 1)) @ Matrix.Rotation(PI / 2, 4, "Y")
        A.tube(A.props, lf, 0, 0, -1.2, 1.2, 0.35, 0.35, TIMBER, 7)
    A.box(A.glow, f, (0, -1.1, z0 + 1.35), (w - 3.6, 0.9, 1.3), fire)
    for k in range(4):
        A.glow.blob(f @ Vector((rng.uniform(-1.2, 1.2), -1.0 + rng.uniform(-0.2, 0.2), z0 + 1.8 + 0.3 * k)), 0.4 - 0.06 * k, fire, 1.4)
    for k in (-1, 1):
        A.tube(A.props, f, k * (w / 2 - 0.4), -depth - 0.1, z0 + 6.8, z0 + 7.5, 0.25, 0.25, LINEN, 6)
        A.box(A.glow, f, (k * (w / 2 - 0.4), -depth - 0.1, z0 + 7.75), (0.18, 0.18, 0.5), GLOW)
    if mantel_swords:
        crossed_swords(f @ frame(0, -depth + 0.8, 0), 0, z0 + h - 1.0, 0.9)


# -- sword x magic motifs ------------------------------------------------------------------------------------------------
def _sword_outline(L=4.0, s=1.0):
    """A sword in the x-z plane pointing to +x (pommel at 0)."""
    b = 0.22 * s
    return [(0.0, -0.2 * s), (0.9 * s, -0.12 * s), (0.9 * s, -0.7 * s), (1.15 * s, -0.7 * s), (1.15 * s, -b), (L * s, -b), (L * s + 0.6 * s, 0.0),
            (L * s, b), (1.15 * s, b), (1.15 * s, 0.7 * s), (0.9 * s, 0.7 * s), (0.9 * s, 0.12 * s), (0.0, 0.2 * s)]


def _rot(pts, a, cx=0.0, cz=0.0):
    c, s = math.cos(a), math.sin(a)
    return [(cx + c * x - s * z, cz + s * x + c * z) for x, z in pts]


def crossed_swords(f, x, z, s=1.0, shield_col=NAVY):
    """Two blades crossed over a round shield, flat on a wall frame f (-Y away from the wall)."""
    extrude(A.props, f, circle(x, z, 1.5 * s, 16), "y", -0.3, -0.05, shield_col)
    extrude(A.props, f, circle(x, z, 0.45 * s, 8), "y", -0.42, -0.25, GOLD)
    for k, a in enumerate((PI / 4 + PI, -PI / 4 + PI)):
        pts = _rot(_sword_outline(3.4, s), a)
        start = (x - math.cos(a) * 2.0 * s, z - math.sin(a) * 2.0 * s)
        pts = [(start[0] + px, start[1] + pz) for px, pz in pts]
        extrude(A.props, f, pts, "y", -0.62 - 0.14 * k, -0.48 - 0.14 * k, BLADE)


def sword_vane(x, y, z, yaw=0.0, s=1.0):
    """A weather vane on a ridge: iron mast, compass arms, a gilded sword pointing into the wind."""
    r = A.roof
    f = M @ frame(x, y, z, yaw)
    A.box(r, f, (0, 0, 1.6 * s), (0.3 * s, 0.3 * s, 3.2 * s), IRON)
    A.box(r, f, (0, 0, 0.2 * s), (0.9 * s, 0.9 * s, 0.4 * s), GOLD)
    for a in (0.0, PI / 2):
        A.box(r, f, (0, 0, 2.2 * s), (2.6 * s, 0.14 * s, 0.14 * s), IRON, 0.0, Matrix.Rotation(a, 3, "Z"))
    pts = _sword_outline(3.2, s * 0.85)
    pts = [(px - 1.9 * s, pz + 3.5 * s) for px, pz in pts]
    extrude(r, f, pts, "y", -0.09 * s, 0.09 * s, GOLD)
    A.add(r, f, [(-2.1 * s, -0.08 * s, 3.5 * s), (-3.0 * s, -0.08 * s, 4.2 * s), (-3.0 * s, -0.08 * s, 2.8 * s),
                 (-2.1 * s, 0.08 * s, 3.5 * s), (-3.0 * s, 0.08 * s, 4.2 * s), (-3.0 * s, 0.08 * s, 2.8 * s)],
          [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], NAVY)
    A.box(r, f, (0, 0, 4.25 * s), (0.45 * s, 0.45 * s, 0.45 * s), GOLD)


def crystal(g, m, x, y, z, rad=0.5, tall=1.2, colour=None):
    """A closed octahedral mana crystal."""
    v = [(x, y, z - tall / 2), (x + rad, y, z), (x, y + rad, z), (x - rad, y, z), (x, y - rad, z), (x, y, z + tall / 2)]
    A.add(g, m, v, [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)], colour or MANA)


def mana_lantern(m, x, y, z, s=1.0):
    """A hanging iron lantern with a glowing mana crystal: top of the hook at z."""
    p = A.props
    A.box(p, m, (x, y, z - 0.2 * s), (1.6 * s, 1.6 * s, 0.4 * s), IRON)
    A.tube(p, m, x, y, z - 0.6 * s, z - 0.2 * s, 0.5 * s, 0.9 * s, GOLD, 8)
    crystal(A.glow, m, x, y, z - 1.7 * s, 0.45 * s, 1.5 * s)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(p, m, (x + sx * 0.62 * s, y + sy * 0.62 * s, z - 1.6 * s), (0.18 * s, 0.18 * s, 2.0 * s), IRON)
    A.box(p, m, (x, y, z - 2.75 * s), (1.5 * s, 1.5 * s, 0.3 * s), IRON)
    A.tube(p, m, x, y, z - 3.3 * s, z - 2.9 * s, 0.15 * s, 0.4 * s, GOLD, 6)


def lamp_post(x, y, z=None, h=9.0):
    """A street lamp post with a mana-crystal lantern on a scrolled arm."""
    z = G(x, y) - 0.4 if z is None else z
    p = A.props
    f = M @ frame(x, y, z)
    A.tube(p, f, 0, 0, 0.0, 1.0, 0.9, 0.75, LIMED[0], 8)
    A.tube(p, f, 0, 0, 1.0, h, 0.28, 0.24, IRON, 8)
    A.box(p, f, (0.9, 0, h - 0.3), (2.2, 0.25, 0.25), IRON)
    A.beam(f, (0.1, 0, h - 1.6), (1.6, 0, h - 0.35), 0.2, 0.2, IRON, (0, 1, 0), p)
    A.tube(p, f, 0, 0, h, h + 0.5, 0.35, 0.15, GOLD, 6)
    mana_lantern(f, 1.8, 0, h - 0.4, 0.75)


def runes(f, x, z, w=4.0):
    """A carved rune lintel: a trim stone band proud of the wall with small glowing glyph strokes."""
    A.box(A.props, f, (x, -0.2, z), (w, 0.5, 1.0), TRIM[0])
    k = int(w / 0.9)
    for i in range(k):
        cx = x - w / 2 + (i + 0.5) * w / k
        kind = (i * 7 + 3) % 4
        g = A.glow
        if kind == 0:
            A.box(g, f, (cx, -0.5, z), (0.12, 0.12, 0.6), MANA)
            A.box(g, f, (cx + 0.12, -0.5, z + 0.18), (0.3, 0.12, 0.12), MANA)
        elif kind == 1:
            A.box(g, f, (cx, -0.5, z), (0.12, 0.12, 0.6), MANA, 0.0, Matrix.Rotation(0.5, 3, "Y"))
            A.box(g, f, (cx + 0.15, -0.5, z - 0.05), (0.12, 0.12, 0.4), MANA)
        elif kind == 2:
            A.box(g, f, (cx, -0.5, z + 0.2), (0.45, 0.12, 0.12), MANA)
            A.box(g, f, (cx, -0.5, z - 0.1), (0.12, 0.12, 0.45), MANA)
        else:
            A.box(g, f, (cx - 0.12, -0.5, z), (0.12, 0.12, 0.55), MANA, 0.0, Matrix.Rotation(-0.4, 3, "Y"))
            A.box(g, f, (cx + 0.14, -0.5, z), (0.12, 0.12, 0.55), MANA, 0.0, Matrix.Rotation(0.4, 3, "Y"))


def leaf(g, centre, r, colour, squash=1.0):
    """A randomly turned icosphere clump (turned so two clumps never share a face plane)."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=r)
    tmp.verts.ensure_lookup_table()
    rot = (Matrix.Rotation(rng.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(rng.uniform(0, 6.28), 3, "X"))
    c = Vector(centre)
    verts = [c + Vector((q.x, q.y, q.z * squash)) for q in (rot @ v.co for v in tmp.verts)]
    tmp.verts.index_update()
    faces = [[v.index for v in f.verts] for f in tmp.faces]
    tmp.free()
    g.add(verts, faces, colour)


def planter(x, y, z, w=4.0, d=1.6, glow=True, yaw=0.0, h=1.6):
    """A stone planter box with herbs; glowing mana buds among them."""
    f = M @ frame(x, y, z, yaw)
    p = A.props
    A.box(p, f, (0, 0, h / 2), (w, d, h), LIME[3], 0.08)
    A.box(p, f, (0, 0, h + 0.1), (w + 0.3, d + 0.3, 0.2), TRIM[0])
    A.box(p, f, (0, 0, h + 0.15), (w - 0.5, d - 0.5, 0.12), TIMBER_DARK)
    for k in range(max(3, int(w * 1.6))):
        leaf(p, f @ Vector((rng.uniform(-w / 2 + 0.5, w / 2 - 0.5), rng.uniform(-d / 2 + 0.4, d / 2 - 0.4), h + 0.5)), rng.uniform(0.4, 0.65), rng.choice(GREENS), 1.1)
    if glow:
        for k in range(max(2, int(w))):
            leaf(A.glow, f @ Vector((rng.uniform(-w / 2 + 0.6, w / 2 - 0.6), rng.uniform(-d / 2 + 0.4, d / 2 - 0.4), h + 1.05 + rng.uniform(0, 0.3))), 0.2, MANA)


def flowerbox(f, x, z, w):
    """A window box of herbs and flowers on a wall frame (-Y out)."""
    A.box(A.props, f, (x, -1.3, z), (w + 0.8, 1.0, 0.9), LIGHTWOOD)
    for i in range(int(w / 0.7)):
        px = x - w / 2 + 0.35 + i * 0.7
        leaf(A.props, f @ Vector((px, -1.3, z + 0.65)), rng.uniform(0.4, 0.55), rng.choice(GREENS), 0.9)
        if i % 2 == 0:
            leaf(A.props, f @ Vector((px + 0.2, -1.55, z + 0.95)), 0.25, rng.choice((WINE, GOLD, LINEN, hexc(CITY_TERRA[4]))))


def sconce(f, x, z):
    A.box(A.props, f, (x, -0.3, z), (0.6, 0.6, 1.2), IRON)
    A.box(A.props, f, (x, -0.85, z + 0.35), (0.9, 0.9, 0.2), GOLD)
    A.box(A.glow, f, (x, -0.85, z + 0.95), (0.45, 0.45, 1.0), GLOW)


def kitchen(f, x, L, z0=FL, depth=2.4, pots=True, shelf=True):
    """A kitchen run on a wall frame: a counter (Counter mesh) with a stone basin, crockery shelf and hanging pans."""
    g = A.piece("Counter")
    A.box(g, f, (x, -depth / 2, z0 + 1.6), (L, depth, 3.2), OAK2)
    A.box(g, f, (x, -depth / 2 - 0.1, z0 + 3.4), (L + 0.3, depth + 0.4, 0.4), LIGHTWOOD)
    n = max(2, round(L / 2.4))
    for k in range(n):
        A.box(A.props, f, (x - L / 2 + (k + 0.5) * L / n, -depth - 0.06, z0 + 1.6), (L / n - 0.5, 0.12, 2.4), LIGHTWOOD)
    A.box(A.props, f, (x - L / 4, -depth / 2, z0 + 3.75), (2.6, 1.6, 0.3), LIME[2])
    A.box(A.props, f, (x - L / 4, -depth / 2, z0 + 3.86), (2.0, 1.1, 0.12), WATER)
    if shelf:
        jars(f, x + L / 6, L * 0.55, z0 + 6.6, 1.0, [LINEN, hexc(CITY_TEAL[0]), WINE, LIGHTWOOD])
    if pots:
        A.box(A.props, f, (x, -1.0, z0 + 9.0), (L * 0.7, 0.25, 0.25), IRON)
        for k in range(4):
            px = x - L * 0.3 + k * L * 0.2
            A.box(A.props, f, (px, -1.0, z0 + 8.4), (0.1, 0.1, 1.1), IRON)
            A.tube(A.props, f, px, -1.0, z0 + 7.1, z0 + 7.9, 0.55 + 0.1 * (k % 2), 0.6, IRON if k % 2 else hexc(CITY_TERRA[3]), 10)
        for k in range(3):
            A.tube(A.props, f, x + L * 0.15 + k * 1.2, -depth / 2, z0 + 3.6, z0 + 4.4, 0.5, 0.45, rng.choice((IRON, LINEN, hexc(CITY_TERRA[2]))), 8)
    return g


def herbs_hanging(x0, x1, y, z, n=None):
    """Bundles of herbs drying from a beam (bottom at z - 2)."""
    n = n or int((x1 - x0) / 1.1)
    A.box(A.props, M, ((x0 + x1) / 2, y, z), (x1 - x0, 0.25, 0.25), OAK)
    for k in range(n):
        x = x0 + 0.5 + k * (x1 - x0 - 1.0) / max(1, n - 1)
        A.box(A.props, M, (x, y, z - 0.6), (0.08, 0.08, 0.95), hexc("C9B07A"))
        A.tube(A.props, M, x, y, z - 2.2, z - 1.1, 0.12, 0.5, rng.choice(GREENS), 6)


def cauldron(x, y, z=FL, glow=True):
    f = F_(x, y, z)
    A.tube(A.props, f, 0, 0, 0.0, 0.5, 0.5, 0.6, IRON, 8)
    A.tube(A.props, f, 0, 0, 0.5, 2.0, 1.2, 1.4, IRON, 12)
    A.tube(A.props, f, 0, 0, 2.0, 2.3, 1.45, 1.45, IRON, 12)
    if glow:
        A.tube(A.glow, f, 0, 0, 2.05, 2.35, 1.15, 1.15, MANA, 12)
        for k in range(3):
            A.glow.blob(f @ Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 2.5 + 0.3 * k)), 0.22, MANA)


def slab4(g, pts, th, colour, m=None):
    """A closed slab on four local corner points (in order round the face), thickened th along its normal (half each way)."""
    p = [Vector(q) for q in pts]
    n = (p[1] - p[0]).cross(p[3] - p[0]).normalized() * (th / 2)
    A.add(g, m or M, [tuple(q - n) for q in p] + [tuple(q + n) for q in p],
          [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], colour)


def hstack(x0, y0, x1, y1, z0, z1, pots=2):
    """A coursed stone chimney stack with a slim cap and teal pots (cap reaches 0.8 beyond the stone)."""
    A.use("Stone_Chimney")
    A.box(A.stonework, M, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0 - 0.5, y1 - y0 - 0.5, z1 - z0), CORE_C)
    o = rect(x0, y0, x1, y1)
    for i in range(4):
        F = Face(o[i], o[(i + 1) % 4])
        masonry(F.f, -F.L / 2, F.L / 2, z0 + 0.04 * (i % 2), z1 - 0.04 * (i % 2), thick=0.7, big=2.2, courses=(1.25, 1.5, 1.75), colours=LIME + LIMED, out_max=0.1)
    for i in range(4):
        a, v, c = o[i - 1], o[i], o[(i + 1) % 4]
        quoins(v, Face(a, v).n, Face(v, c).n, z0, z1, 1.6, 1.0, 0.75)
    extrude(A.stonework, M, offset(o, 0.85), "z", z1, z1 + 0.7, TRIM[0])
    extrude(A.stonework, M, offset(o, 0.5), "z", z1 + 0.7, z1 + 1.1, TRIM[1])
    for k in range(pots):
        cx = (x0 + x1) / 2 + ((k - (pots - 1) / 2) * (x1 - x0) * 0.45 if x1 - x0 >= y1 - y0 else 0)
        cy = (y0 + y1) / 2 + ((k - (pots - 1) / 2) * (y1 - y0) * 0.45 if x1 - x0 < y1 - y0 else 0)
        A.tube(A.roof, M, cx, cy, z1 + 1.1, z1 + 2.4, 0.6, 0.5, TEAL[k % 3], 10)
        A.tube(A.roof, M, cx, cy, z1 + 2.4, z1 + 2.7, 0.7, 0.7, TEALD[0], 10)


def report_fit():
    inv = M.inverted()
    lo, hi = [1e9] * 3, [-1e9] * 3
    for _, g in A.groups():
        for v in g.bm.verts:
            p = inv @ v.co
            for i in range(3):
                lo[i], hi[i] = min(lo[i], p[i]), max(hi[i], p[i])
    p = PLOTS[A.plot]
    c = M @ Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0))
    w, d = hi[0] - lo[0], hi[1] - lo[1]
    print(f"FIT {A.name} plot {A.plot} local x {lo[0]:.2f}..{hi[0]:.2f} y {lo[1]:.2f}..{hi[1]:.2f} z {lo[2]:.2f}..{hi[2]:.2f}"
          f" (limits x +-{p['w'] / 2 - 2} y +-{p['d'] / 2 - 2} top {p['max_height']})")
    print(f"FITBOX {A.plot} {c.x - w / 2:.3f} {c.y - d / 2:.3f} {c.x + w / 2:.3f} {c.y + d / 2:.3f} {p['floor'] + lo[2]:.3f} {p['floor'] + hi[2]:.3f} {math.degrees(p['yaw']):.3f}")
