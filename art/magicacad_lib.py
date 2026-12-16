"""Helpers for magicacad.py (the Magic Academy). Exec'd after craft_lib, craft_props, craft_build and housesb_lib, so A is
the academy and M its compound frame (origin at the compound centre on the terrace floor, main gate towards local -Y)."""


PROF = {} if "prof" in sys.argv else None
PROFB = [0]
FRONT = [None]


class TGroup(Group):
    """A Group that keeps a running triangle count so a Roll can start a new mesh well before 15000 triangles."""

    def __init__(self, name):
        super().__init__(name)
        self.tris = 0

    def add(self, verts, faces, color, bevel=0.0):
        if bevel > 0 and FRONT[0] is not None and len(faces) == 6:
            # a wall stone: chamfer only the face that looks out, the rest is buried in the wall
            vs = [self.bm.verts.new(v) for v in verts]
            fs = [self.bm.faces.new([vs[i] for i in f]) for f in faces]
            bmesh.ops.recalc_face_normals(self.bm, faces=fs)
            front = max(fs, key=lambda f: f.normal.dot(FRONT[0]))
            res = bmesh.ops.bevel(self.bm, geom=list(front.edges), offset=bevel, segments=1, affect="EDGES", profile=0.5)
            island, todo = set(res["faces"]), list(res["faces"])
            while todo:
                f = todo.pop()
                for e in f.edges:
                    for g in e.link_faces:
                        if g not in island:
                            island.add(g)
                            todo.append(g)
            for f in island:
                for loop in f.loops:
                    loop[self.col] = color
            t = 24
        else:
            Group.add(self, verts, faces, color, bevel)
            t = None
        t = t or sum(len(f) - 2 for f in faces) + (len(faces) * 6 if bevel > 0 else 0)
        self.tris += t
        if PROF is not None and bevel > 0:
            PROFB[0] += t
        if PROF is not None:
            fr, names = sys._getframe(1), []
            while fr and len(names) < 3:
                nm = fr.f_code.co_name
                if nm not in names and nm not in ("add", "box", "blob", "tube", "beam", "pick", "extrude", "<module>"):
                    names.append(nm)
                fr = fr.f_back
            k = "/".join(names)
            PROF[k] = PROF.get(k, 0) + t


class TRoll(Roll):
    TLIMIT = 12500

    def fresh(self):
        self.cur = TGroup(self.name + (str(len(self.parts) + 1) if self.parts else ""))
        self.parts.append(self.cur)

    def pick(self):
        if self.cur.tris > self.TLIMIT:
            self.fresh()
        return self.cur


class TPiece(TGroup):
    pass


KEYS = ("Stone_Walls", "Stone_Base", "Stone_Chimney", "Stone_Wall", "Stone_Towers", "Stone_Gate", "Stone_Hall", "Stone_Lecture",
        "Stone_Library", "Stone_Obs", "Stone_Dorms", "Stone_Grounds", "Body_Frame", "Body_Interior", "Body_Roofs", "Body_Garden",
        "Roof", "Props", "Props_Spires", "Props_Garden", "Props_Floating", "Glow", "Glow_Floating")


class Acad(Bldg):
    def __init__(self, name):
        City.__init__(self, name, 1024)
        for g in (self.body, self.roof, self.glow, self.stonework, self.props):
            g.bm.free()
        self.R = {k: TRoll(name + "_" + k) for k in KEYS}
        self.extra, self.count = [], {}
        self.roof, self.props, self.glow = self.R["Roof"], self.R["Props"], self.R["Glow"]
        self.spires = self.R["Props_Spires"]
        self.use("Stone_Walls", "Body_Frame")

    def piece(self, kind):
        n = self.count[kind] = self.count.get(kind, 0) + 1
        g = TGroup(f"{self.name}_{kind}_{n}")
        self.extra.append(g)
        return g

    def cloth(self, name):
        g = TGroup(f"{self.name}_Props_{name}_Banner")
        self.extra.append(g)
        return g


# -- magic colours (all from the city palette) ----------------------------------------------------------------------------
MANA = hexc(CITY_TEAL[3])
MANA2 = hexc(CITY_TEAL[1])
STARW = hexc(CITY_PLASTER[0])
HEDGE = tints(CITY_LAWN[3], CITY_LAWN[1], CITY_LAWN[0])
LAWN = tints(*CITY_LAWN)
POTIONS = [hexc(CITY_TEAL[3]), hexc(CITY_WINE), hexc(CITY_GOLD), hexc(CITY_NAVY), hexc(CITY_LAWN[0]), hexc(CITY_TEAL[0])]
PARCH = hexc(CITY_PLASTER[1])


def octa(g, m, c, r, colour, squash=1.7):
    x, y, z = c
    v = [(x + r, y, z), (x, y + r, z), (x - r, y, z), (x, y - r, z), (x, y, z + r * squash), (x, y, z - r * squash * 0.6)]
    A.add(g, m, v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], colour)


def nub(g, m, base, out, size, colour):
    b, o = Vector(base), Vector(out).normalized()
    u = Vector((0, 0, 1))
    side = o.cross(u)
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    v = [b - side * size * 0.45 - u * size * 0.25 - o * size * 0.25, b + side * size * 0.45 - u * size * 0.25 - o * size * 0.25,
         b + u * size * 0.5 - o * size * 0.35, b + o * size * 0.95 + u * size * 0.55]
    A.add(g, m, v, [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)], colour)


def needle(g, m, z0, z1, rc, sides, rot, colour, r1=0.06):
    n = sides
    verts = [(math.cos(rot + 2 * PI * i / n) * rc, math.sin(rot + 2 * PI * i / n) * rc, z0) for i in range(n)]
    verts += [(math.cos(rot + 2 * PI * i / n) * r1, math.sin(rot + 2 * PI * i / n) * r1, z1) for i in range(n)]
    faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    A.add(g, m, verts, faces, colour)


def pinnacle(x, y, z0, s, h, tip=None):
    """A slender pinnacle: base, shaft with gablets, a teal needle with crockets and a gold finial (no collide)."""
    g = A.spires
    m = M @ frame(x, y, 0)
    hs = h * 0.32
    zt = z0 + hs
    A.box(g, m, (0, 0, z0 + 0.35), (2 * s + 0.5, 2 * s + 0.5, 0.7), TRIM[0])
    A.box(g, m, (0, 0, (z0 + 0.7 + zt) / 2), (2 * s, 2 * s, zt - z0 - 0.7), rng.choice(LIME))
    for k in range(4):
        fk = m @ frame(0, 0, 0, k * PI / 2)
        extrude(g, fk, [(-s * 0.9, zt - 0.1), (s * 0.9, zt - 0.1), (0, zt + s * 1.6)], "y", -s - 0.3, -s + 0.7, TRIM[k % 2])
    rc = s * 0.92 / math.cos(PI / 4)
    needle(g, m, zt - 0.3, z0 + h, rc, 4, PI / 4, tip or rng.choice(TEAL))
    for i in range(4):
        a = PI / 4 + PI / 2 * i
        for j in range(3):
            t = (j + 0.8) / 3.9
            z = zt - 0.3 + (z0 + h - zt + 0.3) * t
            rr = rc * (1 - t) + 0.06 * t
            nub(g, m, (math.cos(a) * rr, math.sin(a) * rr, z), (math.cos(a), math.sin(a), 0.2), max(0.42, s * 0.42), GOLD if j == 2 else TRIM[j % 2])
    fr = max(0.26, s * 0.3)
    octa(g, m, (0, 0, z0 + h + 0.15 + fr), fr, GOLD)


def spire(cx, cy, z0, r, h, colours, sides=0, prof=None, rot=0.0, tile=2.4, g=None, finial="star", crockets=0, core=True):
    """A tiled roof on a round (sides=0) or polygonal base over a closed core (castle.py spire, magic finials)."""
    g = g or A.roof
    prof = prof or (lambda t: (1 - t) ** 1.15)

    def pt(t, s, lift):
        rr = max(0.05, r * prof(t) + 0.12 + lift)
        if not sides:
            a = rot + 2 * PI * s
            return (cx + math.cos(a) * rr, cy + math.sin(a) * rr, z0 + h * t + lift * 0.4)
        k = int(math.floor(s * sides)) % sides
        u = s * sides - math.floor(s * sides)
        c0 = (math.cos(rot + 2 * PI * k / sides), math.sin(rot + 2 * PI * k / sides))
        c1 = (math.cos(rot + 2 * PI * (k + 1) / sides), math.sin(rot + 2 * PI * (k + 1) / sides))
        nn = (math.cos(rot + 2 * PI * (k + 0.5) / sides), math.sin(rot + 2 * PI * (k + 0.5) / sides))
        base = max(0.05, r * prof(t) + 0.12)
        x = (c0[0] * (1 - u) + c1[0] * u) * base + nn[0] * lift
        y = (c0[1] * (1 - u) + c1[1] * u) * base + nn[1] * lift
        return (cx + x, cy + y, z0 + h * t + lift * 0.4)

    if core:
        nc = sides or 16
        verts = []
        for k in range(7):
            t = k / 6
            for i in range(nc):
                rr = max(0.05, r * prof(t) - 0.2)
                a = rot + 2 * PI * i / nc
                verts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z0 - 0.15 + h * t * 0.985))
        faces = [(k * nc + i, k * nc + (i + 1) % nc, (k + 1) * nc + (i + 1) % nc, (k + 1) * nc + i) for k in range(6) for i in range(nc)]
        faces += [tuple(range(nc - 1, -1, -1)), tuple(range(6 * nc, 7 * nc))]
        A.add(g, M, verts, faces, colours[0])
    slant = math.hypot(r, h)
    rows = max(6, round(slant / 2.5))
    for row in range(rows):
        t0, t1 = row / rows, min(1.0, (row + 1.35) / rows)
        rr0 = r * prof(t0)
        if sides:
            per = max(1, round(2 * rr0 * math.sin(PI / sides) / tile))
            count = per * sides
        else:
            count = max(7, round(2 * PI * rr0 / tile))
        for i in range(count):
            s0 = (i + (0.5 * (row % 2) if not sides else 0.0)) / count
            s1 = s0 + 0.94 / count if not sides else (i + 0.97) / count
            if sides:
                s0 = (i + 0.03) / count
            outline = [(t0, s0), (t0, s1), (t1, s1), (t1, s0)]
            lift = [0.32, 0.32, 0.05, 0.05]
            verts = [pt(t, s, l) for (t, s), l in zip(outline, lift)] + [pt(t, s, l - 0.22) for (t, s), l in zip(outline, lift)]
            A.add(g, M, verts, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)], rng.choice(colours))
    if crockets and sides:
        for k in range(sides):
            a = rot + 2 * PI * k / sides
            for j in range(crockets):
                t = (j + 0.7) / (crockets + 0.6)
                rr = r * prof(t) + 0.45
                nub(A.spires, M, (cx + math.cos(a) * rr, cy + math.sin(a) * rr, z0 + h * t), (math.cos(a), math.sin(a), 0.25),
                    0.55 + 0.5 * (1 - t), GOLD if j % 2 else TRIM[0])
            A.beam(M, (cx + math.cos(a) * (r * prof(0.02) + 0.25), cy + math.sin(a) * (r * prof(0.02) + 0.25), z0 + h * 0.02),
                   (cx + math.cos(a) * (r * prof(0.9) + 0.2), cy + math.sin(a) * (r * prof(0.9) + 0.2), z0 + h * 0.9), 0.5, 0.45,
                   TEALD[k % 3], (math.cos(a), math.sin(a), 0), A.spires)
    top = z0 + h
    if finial:
        A.tube(A.props, M, cx, cy, top - 0.6, top + 3.2, 0.22, 0.18, IRON, 6)
        octa(A.props, M, (cx, cy, top + 0.4), 0.8, GOLD, 1.3)
        if finial == "star":
            fm = M @ frame(cx, cy, 0, rot)
            extrude(A.props, fm, star(0, top + 4.4, 1.5, 0.6, 4), "y", -0.15, 0.15, GOLD)
            crystal(A.glow, M, cx, cy, top + 4.4, 0.45, 0.8, MANA)
        else:
            octa(A.props, M, (cx, cy, top + 3.3), 0.45, GOLD, 1.3)
    return top


def hip(cx, cy, z, w, d, rise, colours, over=1.0, tile=3.6, crest=True):
    """A tiled hipped roof (ridge along X when w >= d, else along Y) over a closed core that is the ceiling inside."""
    tile *= 1.25
    if d > w:
        return hip_y(cx, cy, z, w, d, rise, colours, over, tile, crest)
    hw, hd = w / 2 + over, d / 2 + over
    R = hd

    def c(t, sx, sy):
        return Vector((cx + sx * (hw - R * t), cy + sy * (hd - R * t), z - 0.4 + rise * t))
    _hip(c, colours, tile, rise, R, crest)


def hip_y(cx, cy, z, w, d, rise, colours, over=1.0, tile=3.6, crest=True):
    hw, hd = w / 2 + over, d / 2 + over
    R = hw

    def c(t, sx, sy):
        return Vector((cx + sx * (hw - R * t), cy + sy * (hd - R * t), z - 0.4 + rise * t))
    _hip(c, colours, tile, rise, R, crest)


def _hip(c, colours, tile, rise, R, crest):
    base = [c(0, -1, -1), c(0, 1, -1), c(0, 1, 1), c(0, -1, 1)]
    top = [c(1, -1, -1), c(1, 1, -1), c(1, 1, 1), c(1, -1, 1)]
    dz = Vector((0, 0, -0.5))
    r0, r1 = (top[0] + top[3]) / 2, (top[1] + top[2]) / 2
    if (top[0] - top[1]).length < (top[0] - top[3]).length:
        r0, r1 = (top[0] + top[1]) / 2, (top[2] + top[3]) / 2
        verts = [v + dz for v in base] + [r0 + dz, r1 + dz]
        A.add(A.R["Body_Roofs"], M, verts, [(3, 2, 1, 0), (0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], colours[0])
    else:
        verts = [v + dz for v in base] + [r0 + dz, r1 + dz]
        A.add(A.R["Body_Roofs"], M, verts, [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)], colours[0])
    sides = [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]
    slant = math.hypot(R, rise)
    rows = max(6, round(slant / 2.5))
    for row in range(rows):
        t0, t1 = row / rows, min(1.0, (row + 1.35) / rows)
        for (ax, ay), (bx, by) in sides:
            pa0, pb0, pa1, pb1 = c(t0, ax, ay), c(t0, bx, by), c(t1, ax, ay), c(t1, bx, by)
            nrm = (pb0 - pa0).cross(pa1 - pa0)
            if nrm.length < 1e-6:
                nrm = (pb0 - pa0).cross(pb1 - pa0)
            nrm.normalize()
            if nrm.z < 0:
                nrm = -nrm
            L = (pb0 - pa0).length
            k = max(1, round(L / tile))
            for i in range(k):
                u0, u1 = (i + 0.03) / k, (i + 0.97) / k
                q = [pa0.lerp(pb0, u0), pa0.lerp(pb0, u1), pa1.lerp(pb1, u1), pa1.lerp(pb1, u0)]
                if (q[2] - q[3]).length < 0.05 and (q[1] - q[0]).length < 0.05:
                    continue
                lift = [0.32, 0.32, 0.05, 0.05]
                verts = [p + nrm * l for p, l in zip(q, lift)] + [p + nrm * (l - 0.22) for p, l in zip(q, lift)]
                A.add(A.roof, M, verts, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(j, (j + 1) % 4, (j + 1) % 4 + 4, j + 4) for j in range(4)], rng.choice(colours))
    ridge = (r0 + r1) / 2
    L = (r1 - r0).length
    if L > 0.5:
        yaw = math.atan2(r1.y - r0.y, r1.x - r0.x)
        A.box(A.roof, M, (ridge.x, ridge.y, ridge.z + 0.3), (L + 1.4, 1.1, 0.7), TEALD[0], 0.0, Matrix.Rotation(yaw, 3, "Z"))
        if crest:
            n = max(2, int(L / 3.0))
            for k in range(n + 1):
                p = r0.lerp(r1, k / n)
                A.box(A.props, M, (p.x, p.y, p.z + 1.1), (0.3, 0.3, 1.0), GOLD)
                octa(A.props, M, (p.x, p.y, p.z + 1.75), 0.32, GOLD, 1.4)
            for p in (r0, r1):
                A.box(A.props, M, (p.x, p.y, p.z + 1.8), (0.35, 0.35, 3.0), IRON)
                octa(A.props, M, (p.x, p.y, p.z + 3.6), 0.6, GOLD, 1.5)
    return ridge.z


def dome(cx, cy, z0, r, rise, colours, ribs=12, rows=7, rib_colour=None, g=None):
    """A ribbed dome of curved tiles over a closed core, gold ribs from the base to the crown."""
    g = g or A.roof

    def p(t, a, lift=0.0):
        ang = t * PI / 2
        rr = (r + lift) * math.cos(ang)
        return (cx + math.cos(a) * rr, cy + math.sin(a) * rr, z0 + (rise + lift) * math.sin(ang))
    n = 24
    verts = [p(k / 6, 2 * PI * i / n, -0.3) for k in range(6) for i in range(n)] + [(cx, cy, z0 + rise - 0.3)]
    faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(5) for i in range(n)]
    faces += [(5 * n + i, 5 * n + (i + 1) % n, 6 * n) for i in range(n)] + [tuple(range(n - 1, -1, -1))]
    A.add(A.R["Body_Roofs"], M, verts, faces, colours[0])
    for row in range(rows):
        t0, t1 = row / rows * 0.92, min(0.94, (row + 1.3) / rows * 0.92)
        count = max(ribs, round(ribs * 3 * math.cos(t0 * PI / 2)) // ribs * ribs)
        for i in range(count):
            a0 = 2 * PI * (i + 0.04) / count
            a1 = 2 * PI * (i + 0.96) / count
            outline = [(t0, a0), (t0, a1), (t1, a1), (t1, a0)]
            lift = (0.3, 0.3, 0.05, 0.05)
            vs = [p(t, a, l) for (t, a), l in zip(outline, lift)] + [p(t, a, l - 0.22) for (t, a), l in zip(outline, lift)]
            A.add(g, M, vs, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)], rng.choice(colours))
    for i in range(ribs):
        a = 2 * PI * (i + 0.5 / 3) / ribs
        for k in range(6):
            q0, q1 = p(k / 6 * 0.95, a, 0.32), p((k + 1) / 6 * 0.95, a, 0.32)
            A.beam(M, q0, q1, 0.5, 0.42, rib_colour or GOLD, (math.cos(a), math.sin(a), 0.3), A.props)
    return z0 + rise


# -- shells ----------------------------------------------------------------------------------------------------------------
def course_ring(OUT, z, h, d_in, d_out, colours=None):
    ring(A.stonework, OUT, d_in, d_out, z, z + h, colours or TRIM)


def crenels(OUT, z, out=1.0, depth=1.4, merlon=2.6, gap=2.0, h=2.4, closed=True, colours=None):
    """Merlons on the outer edge of a run of wall faces (OUT is the inner wall line, stones outside it)."""
    n = len(OUT)
    for i in range(n if closed else n - 1):
        F = Face(OUT[i], OUT[(i + 1) % n])
        k = max(1, int(F.L // (merlon + gap)))
        step = F.L / k
        for q in range(k):
            x = -F.L / 2 + (q + 0.5) * step
            A.box(A.stonework, F.f, (x, -out, z + h / 2), (merlon, depth, h + 0.05 * (q % 2)), rng.choice(colours or LIME))


def drum(cx, cy, r, z0, z1, n=16, holes=None, colours=LIME, thick=1.4):
    return round_walls(cx, cy, r, z0, z1, n, thick, holes, colours)


def lancet(F, x, sill, spring, w, colour=None, depth=0.9):
    """Glass, stone surround and a mullion for an arched window in a masonry hole on face F (-y outward)."""
    arch_dress(F.f, x, sill, spring, w, 1.4, glass=True, tracery=True, base=sill - 3)


def wall_rune_band(F, x0, x1, z, n=None):
    """A line of glowing runes along a wall face (-y outward)."""
    L = x1 - x0
    n = n or max(2, int(L / 2.2))
    for k in range(n):
        px = x0 + (k + 0.5) * L / n
        A.box(A.glow, F.f, (px, -0.15, z), (0.16, 0.12, 0.9), MANA, 0.0, Matrix.Rotation(0.35 * (1 if k % 2 else -1), 3, "Y"))
        A.box(A.glow, F.f, (px + 0.2, -0.3, z + 0.12 * (k % 3 - 1)), (0.6, 0.12, 0.14), MANA)


# -- magic dressing --------------------------------------------------------------------------------------------------------
def magic_banner(name, f, x, y, z, w=3.6, h=8.0, colour=None):
    """A blue banner with a gold star and a mana crystal on an iron pole, all one swappable Banner mesh (f: -y outward)."""
    g = A.cloth(name)
    colour = colour or NAVY
    extrude(g, f, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z - h), (x, z - h + w * 0.32), (x - w / 2, z - h)], "y", y - 0.08, y + 0.08, colour)
    extrude(g, f, [(x - w / 2 + 0.25, z - 0.3), (x + w / 2 - 0.25, z - 0.3), (x + w / 2 - 0.25, z - 0.6), (x - w / 2 + 0.25, z - 0.6)], "y", y - 0.14, y - 0.08, GOLD)
    extrude(g, f, star(x, z - h * 0.4, w * 0.36, w * 0.15, 4), "y", y - 0.16, y - 0.08, GOLD)
    extrude(g, f, [(x, z - h * 0.4 + 0.75), (x + 0.4, z - h * 0.4), (x, z - h * 0.4 - 0.75), (x - 0.4, z - h * 0.4)], "y", y - 0.24, y - 0.16, MANA)
    extrude(g, f, star(x, z - h * 0.72, 0.4, 0.17, 4), "y", y - 0.14, y - 0.08, STARW)
    A.box(A.props, f, (x, y, z + 0.25), (w + 1.2, 0.4, 0.4), IRON)
    for s in (-1, 1):
        A.props.blob(f @ Vector((x + s * (w / 2 + 0.75), y, z + 0.25)), 0.4, GOLD)


def blade_post(x, y, z=0.0, h=11.0, yaw=0.0):
    """A lantern post shaped like a sword stood on its point, a glowing mana lantern hung from the crossguard."""
    f = wf(x, y, z, yaw)
    g = A.R["Stone_Grounds"]
    A.box(g, f, (0, 0, 0.5), (2.0, 2.0, 1.0), LIMED[0], 0.1)
    A.box(g, f, (0, 0, 1.3), (1.4, 1.4, 0.6), TRIM[0])
    A.add(A.props, f, [(-0.35, -0.12, 1.6), (0.35, -0.12, 1.6), (0.35, -0.12, h - 2.4), (-0.35, -0.12, h - 2.4),
                       (-0.35, 0.12, 1.6), (0.35, 0.12, 1.6), (0.35, 0.12, h - 2.4), (-0.35, 0.12, h - 2.4)], BOXF, BLADE)
    A.box(A.props, f, (0, 0, h - 2.2), (3.6, 0.5, 0.45), GOLD)
    A.box(A.props, f, (0, 0, h - 1.3), (0.4, 0.4, 1.4), LEATHER[0])
    octa(A.props, f, (0, 0, h - 0.3), 0.45, GOLD, 1.2)
    for s in (-1, 1):
        mana_lantern(f, s * 1.5, 0, h - 2.0, 0.55, hang=True)
    crystal(A.glow, f, 0, 0, h + 0.7, 0.35, 0.7, MANA)


def floating_book(x, y, z, yaw=0.0, tilt=0.0, open_=None, size=1.0, colour=None):
    """A hovering book (no collide): closed, or open with glowing pages; a faint glyph underneath."""
    g = A.R["Props_Floating"]
    f = wf(x, y, z, yaw) @ Matrix.Rotation(tilt, 4, "X")
    s = size
    colour = colour or rng.choice(CLOTHS + [OAK2])
    if open_ is None:
        open_ = rng.random() < 0.45
    if open_:
        for side in (-1, 1):
            q = f @ Matrix.Rotation(side * 0.25, 4, "Y")
            A.box(g, q, (side * 0.75 * s, 0, 0), (1.5 * s, 2.0 * s, 0.12 * s), colour)
            A.box(A.R["Glow_Floating"], q, (side * 0.72 * s, 0, 0.12 * s), (1.3 * s, 1.8 * s, 0.12 * s), PARCH)
    else:
        A.box(g, f, (0, 0, 0), (1.4 * s, 2.0 * s, 0.5 * s), colour)
        A.box(g, f, (0.08 * s, 0, 0), (1.3 * s, 1.85 * s, 0.36 * s), PARCH)
        A.box(A.props if False else g, f, (-0.7 * s, 0, 0), (0.12 * s, 2.04 * s, 0.56 * s), GOLD)


def spell_circle(x, y, z, r, yaw=0.0, rings=2, points=6, g=None):
    """A glowing magic circle inlaid in a floor: rings of short segments, a star of lines and rune ticks (no collide)."""
    g = g or A.glow
    f = wf(x, y, z, yaw)
    for k in range(rings):
        rr = r * (1 - 0.18 * k)
        n = max(16, int(2 * PI * rr / 1.6))
        for i in range(n):
            t = 2 * PI * i / n
            A.box(g, f, (math.cos(t) * rr, math.sin(t) * rr, 0.04 + 0.02 * k + 0.012 * (i % 2)), (2 * PI * rr / n + 0.06, 0.22, 0.08), MANA, 0.0,
                  Matrix.Rotation(t + PI / 2, 3, "Z"))
    rr = r * (1 - 0.18 * (rings - 1)) - 0.3
    pts = [(math.cos(PI / 2 + 2 * PI * i / points) * rr, math.sin(PI / 2 + 2 * PI * i / points) * rr) for i in range(points)]
    step = 2 if points in (5, 7) else 1
    for i in range(points):
        a, b = pts[i], pts[(i + step + (1 if points == 6 else 0)) % points]
        L = math.dist(a, b)
        A.box(g, f, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.16 + 0.012 * i), (L, 0.16, 0.06), MANA2, 0.0,
              Matrix.Rotation(math.atan2(b[1] - a[1], b[0] - a[0]), 3, "Z"))
    for i in range(points * 2):
        t = 2 * PI * (i + 0.5) / (points * 2)
        rr2 = r * (1 - 0.09)
        A.box(g, f, (math.cos(t) * rr2, math.sin(t) * rr2, 0.3), (0.5, 0.18, 0.06), GOLD, 0.0, Matrix.Rotation(t, 3, "Z"))


def floating_lantern(x, y, z, s=1.0):
    """A hovering paper-and-gold lantern with a glowing core (no collide)."""
    g = A.R["Props_Floating"]
    m = wf(x, y, z, rng.uniform(0, PI))
    A.box(g, m, (0, 0, 0.9 * s), (1.0 * s, 1.0 * s, 0.25 * s), GOLD)
    A.box(g, m, (0, 0, -0.9 * s), (1.0 * s, 1.0 * s, 0.25 * s), GOLD)
    A.tube(A.R["Glow_Floating"], m, 0, 0, -0.78 * s, 0.78 * s, 0.6 * s, 0.6 * s, STARW, 8)
    octa(g, m, (0, 0, -1.4 * s), 0.25 * s, GOLD, 1.5)


def potion(m, x, y, z, kind=0, colour=None):
    """A glass potion bottle on a shelf or table (in frame m)."""
    c = colour or rng.choice(POTIONS)
    g = A.props
    if kind == 0:
        A.tube(g, m, x, y, z, z + 0.7, 0.4, 0.45, c, 8)
        A.tube(g, m, x, y, z + 0.7, z + 1.1, 0.18, 0.14, TRIM[0], 6)
        A.tube(g, m, x, y, z + 1.1, z + 1.25, 0.2, 0.2, OAK2, 6)
    elif kind == 1:
        A.props.blob(m @ Vector((x, y, z + 0.45)), 0.45, c)
        A.tube(g, m, x, y, z + 0.8, z + 1.3, 0.14, 0.12, TRIM[0], 6)
    else:
        A.tube(g, m, x, y, z, z + 1.0, 0.28, 0.28, c, 6)
        A.tube(g, m, x, y, z + 1.0, z + 1.15, 0.32, 0.32, GOLD, 6)


def potion_shelf(f, x, length, z0, levels=4, gap=1.9, depth=1.3):
    """Shelves of potions, jars and herb bundles on a wall (f: wall frame, -y into the room)."""
    b = A.R["Body_Interior"]
    for k in range(levels):
        z = z0 + k * gap
        A.box(b, f, (x, -depth / 2, z), (length, depth, 0.25), OAK2)
        xx = x - length / 2 + 0.6
        while xx < x + length / 2 - 0.6:
            r = rng.random()
            if r < 0.6:
                potion(f, xx, -depth / 2, z + 0.13, rng.randrange(3))
            elif r < 0.8:
                A.tube(A.props, f, xx, -depth / 2, z + 0.13, z + 1.0, 0.4, 0.4, rng.choice([TERRA[1], LIMED[0], PARCH]), 8)
            else:
                A.box(A.props, f, (xx, -depth / 2, z + 0.65), (0.25, 0.9, 1.0), rng.choice(CLOTHS))
            xx += rng.uniform(0.8, 1.1)
    for s in (-1, 1):
        A.box(b, f, (x + s * (length / 2 + 0.15), -depth / 2, z0 + (levels - 1) * gap / 2 + 0.2), (0.3, depth, (levels - 1) * gap + 1.2), OAK)


def herb_rack(f, x, length, z):
    """A beam with drying herb bundles hanging from it (f: wall frame, -y into the room)."""
    A.box(A.props, f, (x, -0.9, z), (length, 0.4, 0.4), OAK)
    n = int(length / 0.8)
    for k in range(n):
        px = x - length / 2 + 0.4 + k * length / n
        A.box(A.props, f, (px, -0.9, z - 0.5), (0.08, 0.08, 0.7), ROPE)
        A.props.blob(f @ Vector((px, -0.9, z - 1.2)), rng.uniform(0.3, 0.45), rng.choice(LEAF + [GOLD, WINE]), 1.6)


def cauldron(x, y, z, r=1.8, colour=None):
    """An iron cauldron on stubby legs over a glowing fire, bubbling potion (Counter piece, its brew glows)."""
    g = A.piece("Counter")
    f = wf(x, y, z)
    for k in range(3):
        t = 2 * PI * k / 3
        A.box(g, f, (math.cos(t) * r * 0.7, math.sin(t) * r * 0.7, 0.4), (0.5, 0.5, 0.8), IRON)
    rings = [(0.6, r * 0.55), (1.2, r * 0.95), (2.2, r * 1.05), (3.0, r * 0.85), (3.25, r * 0.92)]
    n = 14
    verts = [(math.cos(2 * PI * i / n) * rr, math.sin(2 * PI * i / n) * rr, zz) for zz, rr in rings for i in range(n)]
    faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(4) for i in range(n)]
    faces += [tuple(range(n - 1, -1, -1)), tuple(range(4 * n, 5 * n))]
    A.add(g, f, verts, faces, IRON)
    A.tube(A.glow, f, 0, 0, 3.27, 3.4, r * 0.8, r * 0.8, colour or MANA, 14)
    for k in range(4):
        A.glow.blob(f @ Vector((rng.uniform(-0.6, 0.6) * r, rng.uniform(-0.6, 0.6) * r, 3.55 + 0.2 * k)), 0.22 + 0.06 * k, colour or MANA)
    A.box(A.glow, f, (0, 0, 0.15), (r * 0.9, r * 0.9, 0.3), EMBER)
    A.box(A.props, f, (r * 0.5, 0, 4.2), (0.2, 0.2, 2.6), LIGHTWOOD, 0.0, Matrix.Rotation(0.4, 3, "Y"))
    return g


def armillary(x, y, z, R, g=None, glow_core=True):
    """A golden armillary sphere: a stand, a meridian ring, an equator, a tilted ecliptic and a mana core."""
    g = g or A.props
    m = wf(x, y, z)

    def ring_(mm, rr, w=0.45, d=0.3, n=24):
        for i in range(n):
            t0, t1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
            a = (math.cos(t0) * rr, math.sin(t0) * rr, 0)
            b = (math.cos(t1) * rr, math.sin(t1) * rr, 0)
            A.beam(mm, a, b, w, d, GOLD, (math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2), 0), g)
    A.tube(g, m, 0, 0, 0, R * 0.5, R * 0.28, R * 0.12, GOLD, 10)
    A.tube(g, m, 0, 0, R * 0.5, R * 0.62, R * 0.2, R * 0.2, GOLD, 10)
    c = m @ frame(0, 0, R * 1.62)
    ring_(c, R, 0.5 * R / 5, 0.35 * R / 5)
    ring_(c @ Matrix.Rotation(PI / 2, 4, "X"), R * 1.0, 0.5 * R / 5, 0.35 * R / 5)
    ring_(c @ Matrix.Rotation(PI / 2, 4, "X") @ Matrix.Rotation(PI / 2, 4, "Y"), R * 0.97, 0.4 * R / 5, 0.3 * R / 5)
    ring_(c @ Matrix.Rotation(0.41, 4, "X"), R * 0.86, 0.6 * R / 5, 0.3 * R / 5)
    ring_(c @ Matrix.Rotation(-0.6, 4, "Y") @ Matrix.Rotation(0.9, 4, "X"), R * 0.74, 0.35 * R / 5, 0.25 * R / 5)
    A.beam(c, (0, 0, -R * 1.15), (0, 0, R * 1.15), 0.3 * R / 5, 0.3 * R / 5, GOLD, (1, 0, 0), g)
    if glow_core:
        A.glow.blob(c @ Vector((0, 0, 0)), R * 0.32, GOLD)
    octa(g, c, (0, 0, R * 1.3), R * 0.12, GOLD, 1.6)


def clock_face(f, x, z, r, y=-0.05):
    """A clock dial on a wall face (f: -y outward): stone ring, navy face, gold numerals, star centre, hands."""
    extrude(A.stonework, f, circle(x, z, r + 0.9, 24), "y", y - 0.9, y + 0.4, TRIM[0])
    extrude(A.props, f, circle(x, z, r, 24), "y", y - 1.1, y - 0.85, NAVY)
    for k in range(12):
        t = 2 * PI * k / 12
        A.box(A.props, f, (x + math.cos(t) * r * 0.82, y - 1.2, z + math.sin(t) * r * 0.82), (0.35, 0.12, 0.9 if k % 3 else 1.4), GOLD, 0.0,
              Matrix.Rotation(-t + PI / 2, 3, "Y"))
    extrude(A.props, f, star(x, z, r * 0.3, r * 0.12, 8), "y", y - 1.3, y - 1.2, GOLD)
    A.box(A.props, f, (x + r * 0.25, y - 1.4, z + r * 0.15), (r * 0.55, 0.1, 0.3), GOLD, 0.0, Matrix.Rotation(-0.5, 3, "Y"))
    A.box(A.props, f, (x - r * 0.05, y - 1.5, z + r * 0.36), (0.25, 0.1, r * 0.75), GOLD, 0.0, Matrix.Rotation(0.12, 3, "Y"))


def tree(x, y, z=0.0, h=None, r=None):
    """An ornamental tree in a stone ring: a trunk, three crown masses of blobs, all different."""
    h = h or rng.uniform(9, 13)
    r = r or rng.uniform(3.0, 4.2)
    f = wf(x, y, z, rng.uniform(0, PI))
    annulus(A.R["Stone_Grounds"], 0, 0, 1.6, 2.4, 0.0, 0.7, LIMED[1], 12, f)
    A.tube(A.R["Body_Garden"], f, 0, 0, 0.0, h * 0.55, 0.55, 0.35, TIMBER, 8)
    for k in range(3):
        t = 2 * PI * k / 3 + rng.uniform(-0.4, 0.4)
        A.beam(f, (0, 0, h * 0.4), (math.cos(t) * r * 0.5, math.sin(t) * r * 0.5, h * 0.62), 0.35, 0.35, TIMBER, (0, 0, 1), A.R["Props_Garden"])
    for k in range(14):
        a = rng.uniform(0, 2 * PI)
        d = rng.uniform(0, r * 0.75)
        A.R["Props_Garden"].blob(f @ Vector((math.cos(a) * d, math.sin(a) * d, h * 0.62 + rng.uniform(-0.6, 2.6))), rng.uniform(1.3, 2.2),
                                 rng.choice(HEDGE), 0.85)
    if rng.random() < 0.5:
        for k in range(4):
            a = rng.uniform(0, 2 * PI)
            A.R["Props_Garden"].blob(f @ Vector((math.cos(a) * r * 0.7, math.sin(a) * r * 0.7, h * 0.62 + rng.uniform(0, 1.5))), 0.35, rng.choice(FLOWER))


def topiary(x, y, z=0.0, h=5.0, r=1.4):
    f = wf(x, y, z)
    A.tube(A.R["Stone_Grounds"], f, 0, 0, 0, 1.0, r * 0.8, r * 0.9, TERRA[1], 10)
    A.tube(A.R["Body_Garden"], f, 0, 0, 1.0, 1.0 + h, r, 0.15, HEDGE[0], 10)


def hedge(x0, y0, x1, y1, h=2.6):
    """A clipped box hedge (collides) with a few flowers on top."""
    A.box(A.R["Body_Garden"], M, ((x0 + x1) / 2, (y0 + y1) / 2, h / 2), (abs(x1 - x0), abs(y1 - y0), h), rng.choice(HEDGE), 0.15)


def parterre(x0, y0, x1, y1, z=0.0, fountain=True):
    """A formal garden bed: a lawn panel inside a box-hedge border with a gap on each side, flower beds and a small fountain."""
    A.box(A.R["Stone_Grounds"], M, ((x0 + x1) / 2, (y0 + y1) / 2, z + 0.12), (x1 - x0, y1 - y0, 0.5), LAWN[0])
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    gap = 3.0
    for (a, b, c, d) in ((x0, y0, cx - gap, y0 + 1.6), (cx + gap, y0, x1, y0 + 1.6), (x0, y1 - 1.6, cx - gap, y1), (cx + gap, y1 - 1.6, x1, y1),
                         (x0, y0 + 1.6, x0 + 1.6, cy - gap), (x0, cy + gap, x0 + 1.6, y1 - 1.6), (x1 - 1.6, y0 + 1.6, x1, cy - gap),
                         (x1 - 1.6, cy + gap, x1, y1 - 1.6)):
        hedge(a, b, c, d, 2.2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx, by = cx + sx * (x1 - x0) * 0.27, cy + sy * (y1 - y0) * 0.27
            A.box(A.R["Props_Garden"], M, (bx, by, z + 0.45), ((x1 - x0) * 0.22, (y1 - y0) * 0.2, 0.3), hexc(CITY_TIMBER_DARK[1]))
            for k in range(7):
                A.R["Props_Garden"].blob(W(bx + rng.uniform(-1, 1) * (x1 - x0) * 0.09, by + rng.uniform(-1, 1) * (y1 - y0) * 0.08, z + 0.8),
                                         rng.uniform(0.4, 0.6), rng.choice(FLOWER + [WINE, NAVY, MANA2]), 0.8)
            topiary(cx + sx * ((x1 - x0) / 2 - 3.2), cy + sy * ((y1 - y0) / 2 - 3.2), z + 0.37, rng.uniform(3.5, 5.0), 1.1)
    if fountain:
        small_fountain(cx, cy, z + 0.37)


def small_fountain(x, y, z=0.0, r=3.0):
    g = A.R["Stone_Grounds"]
    annulus(g, x, y, r - 0.6, r, z, z + 1.2, LIME[2], 16)
    A.tube(g, M, x, y, z, z + 0.6, r - 0.55, r - 0.55, LIMED[0], 16)
    A.tube(A.props, M, x, y, z + 0.6, z + 0.95, r - 0.6, r - 0.6, WATER, 16)
    A.tube(g, M, x, y, z + 0.9, z + 2.6, 0.45, 0.35, TRIM[1], 8)
    A.tube(g, M, x, y, z + 2.6, z + 2.9, 1.2, 1.3, TRIM[0], 10)
    crystal(A.glow, M, x, y, z + 3.6, 0.45, 0.8, MANA)
    for k in range(6):
        t = 2 * PI * k / 6
        A.box(A.glow, M, (x + math.cos(t) * 1.3, y + math.sin(t) * 1.3, z + 1.0), (0.35, 0.35, 0.08), MANA2)


def bench_stone(x, y, yaw=0.0, length=6.0, z=0.0):
    return bench_seat(x, y, length, z, yaw, back=False, stone=True)


def flags_grid(x0, y0, x1, y1, z_top, keep, size=4.6, th=0.35, colours=None, g=None):
    """Random-bond flagstones over a rectangle; keep(x, y) says if a flag centred there is laid."""
    g = g or A.R["Stone_Grounds"]
    y, row = y0, 0
    while y < y1 - 0.2:
        h = min(size * rng.uniform(0.75, 1.05), y1 - y)
        if y1 - y - h < 1.0:
            h = y1 - y
        x = x0 - (size * 0.5 if row % 2 else 0)
        while x < x1 - 0.05:
            w = size * rng.uniform(0.8, 1.35)
            a, c = max(x, x0), min(x + w, x1)
            x += w
            if c - a < 0.6 or not keep((a + c) / 2, y + h / 2):
                continue
            A.box(g, M, ((a + c) / 2, y + h / 2, z_top - th / 2 - rng.uniform(0, 0.04)), (c - a - 0.16, h - 0.16, th), rng.choice(colours or PAVE))
        y += h
        row += 1


def merge_parts():
    """After the per-step de-flicker, fold each mesh group's small parts back together under the triangle limit."""
    import bpy as _bpy
    seen = set()
    for key, r in A.R.items():
        if id(r) in seen:
            continue
        seen.add(id(r))
        parts = [g for g in r.parts if g.bm.faces]
        out = []
        for g in parts:
            if out and out[-1].tris + g.tris < TRoll.TLIMIT:
                me = _bpy.data.meshes.new("tmp_merge")
                g.bm.to_mesh(me)
                out[-1].bm.from_mesh(me)
                out[-1].tris += g.tris
                _bpy.data.meshes.remove(me)
                g.bm.free()
            else:
                out.append(g)
        for i, g in enumerate(out):
            g.name = r.name + (str(i + 1) if i else "")
        r.parts = out
        r.cur = out[-1] if out else r.cur
