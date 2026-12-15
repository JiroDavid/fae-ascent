"""Props and pieces for smallshops.py (apothecary, tailor, stables, barracks). Every colour comes from city_palette.py.
Helpers work on the current building (globals A, M) like craft_props.py; fronts face local -Y."""

# palette-only stand-ins for the craft colours that were outside the city palette
STEEL = tints(CITY_TRIM[0], CITY_STONE_DARK[0], CITY_TRIM[1])
BLADE = hexc(CITY_TRIM[0])
LEATHER = tints(*CITY_TIMBER)
WATER = hexc(CITY_TEAL_DARK[2])
WATERD = hexc(CITY_TEAL_DARK[0])
COAL = hexc(CITY_IRON)
EMBER = hexc(CITY_GOLD)
LEAF = tints(*CITY_LAWN)
FLOWER = [hexc(CITY_WINE), hexc(CITY_GOLD), hexc(CITY_TEAL[3]), hexc(CITY_PLASTER[0]), hexc(CITY_TERRA[4])]
HAY = tints(CITY_GOLD, CITY_PLASTER[1], CITY_GOLD)
PAPER = hexc(CITY_PLASTER[0])
SOIL = hexc(CITY_TIMBER_DARK[1])
MANA = hexc(CITY_TEAL[3])
MANA2 = hexc(CITY_TEAL[1])
POTIONS = [hexc(CITY_TEAL[3]), WINE, GOLD, NAVY, hexc(CITY_TEAL_DARK[0]), hexc(CITY_LAWN[0]), hexc(CITY_TERRA[3])]
FABRICS = tints(CITY_WINE, CITY_NAVY, CITY_TEAL[2], CITY_GOLD, CITY_GREEN_ROOF[0], CITY_TERRA[0], CITY_PLASTER[0], CITY_TEAL_DARK[1],
                CITY_TERRA[2], CITY_GREEN_ROOF[3])
MIRROR = hexc(CITY_TRIM[0])


def local_bounds():
    """The current building's bounds in its own plot frame (x0, y0, z0, x1, y1, z1)."""
    inv = M.inverted()
    lo, hi = [1e9] * 3, [-1e9] * 3
    for _, g in A.groups():
        for v in g.bm.verts:
            p = inv @ v.co
            for i in range(3):
                lo[i], hi[i] = min(lo[i], p[i]), max(hi[i], p[i])
    return lo + hi


# -- small solids -------------------------------------------------------------------------------------------------------
def octa(g, m, x, y, z, r, h, colour, low=0.6):
    """A mana crystal: an elongated octahedron centred at z, tip h above, foot h * low below."""
    verts = [(x + r, y, z), (x, y + r, z), (x - r, y, z), (x, y - r, z), (x, y, z + h), (x, y, z - h * low)]
    A.add(g, m, verts, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], colour)


def htube(g, m, x, y, z, length, r, colour, axis="x", n=8):
    """A lying cylinder centred at (x, y, z) along local x or y."""
    rot = Matrix.Rotation(PI / 2, 4, "Y" if axis == "x" else "X")
    A.tube(g, m @ frame(x, y, z) @ rot, 0, 0, -length / 2, length / 2, r, r, colour, n)


# -- magic and sword motifs ------------------------------------------------------------------------------------------------
def sword_vane(m, x, y, z, s=1.0, gem=True):
    """A weather vane: compass arms on a rod and an upright sword, hilt down, blade to the sky (total 6.4 * s)."""
    p = A.props
    A.box(p, m, (x, y, z + 1.0 * s), (0.26 * s, 0.26 * s, 2.0 * s), IRON)
    A.box(p, m, (x, y, z + 1.0 * s), (2.6 * s, 0.14 * s, 0.14 * s), IRON)
    A.box(p, m, (x, y, z + 1.06 * s), (0.15 * s, 2.6 * s, 0.15 * s), IRON)
    for sx, sy in ((1.3, 0), (-1.3, 0), (0, 1.3), (0, -1.3)):
        A.box(p, m, (x + sx * s, y + sy * s, z + 1.0 * s), (0.32 * s, 0.32 * s, 0.32 * s), GOLD)
    A.box(p, m, (x, y, z + 2.15 * s), (0.44 * s, 0.44 * s, 0.3 * s), GOLD)
    A.box(p, m, (x, y, z + 2.7 * s), (0.24 * s, 0.24 * s, 0.8 * s), TIMBER)
    A.box(p, m, (x, y, z + 3.2 * s), (1.7 * s, 0.3 * s, 0.25 * s), GOLD)
    z5, z6 = z + 5.675 * s, z + 6.4 * s
    A.box(p, m, (x, y, (z + 3.325 * s + z5) / 2), (0.5 * s, 0.12 * s, z5 - z - 3.325 * s), BLADE)
    A.add(p, m, [(x - 0.25 * s, y - 0.06 * s, z5), (x + 0.25 * s, y - 0.06 * s, z5), (x, y - 0.06 * s, z6),
                 (x - 0.25 * s, y + 0.06 * s, z5), (x + 0.25 * s, y + 0.06 * s, z5), (x, y + 0.06 * s, z6)],
          [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], BLADE)
    if gem:
        octa(A.glow, m, x, y, z + 3.2 * s, 0.24 * s, 0.3 * s, MANA, 1.0)


def crystal_cage(m, x, y, z, s=1.0, colour=None):
    """An iron cage lantern holding a glowing mana crystal, standing on z (height 3.3 * s)."""
    p = A.props
    A.box(p, m, (x, y, z + 0.15 * s), (1.6 * s, 1.6 * s, 0.3 * s), IRON)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(p, m, (x + sx * 0.65 * s, y + sy * 0.65 * s, z + 1.45 * s), (0.18 * s, 0.18 * s, 2.3 * s), IRON)
    A.box(p, m, (x, y, z + 2.75 * s), (1.75 * s, 1.75 * s, 0.3 * s), IRON)
    A.box(p, m, (x, y, z + 3.15 * s), (0.8 * s, 0.8 * s, 0.5 * s), GOLD)
    octa(A.glow, m, x, y, z + 1.4 * s, 0.45 * s, 0.95 * s, colour or MANA)


def crystal_lamp(m, x, y, z=0.0, H=6.5, s=1.0):
    """A lamp post: stone foot, iron post and a crystal cage on top."""
    A.box(A.props, m, (x, y, z + 0.45), (1.7, 1.7, 0.9), LIMED[0], 0.1)
    A.box(A.props, m, (x, y, z + 0.9 + (H - 0.9) / 2), (0.42, 0.42, H - 0.9), IRON)
    A.box(A.props, m, (x, y, z + H - 0.6), (0.9, 0.9, 0.3), GOLD)
    crystal_cage(m, x, y, z + H, s)


def wall_crystal(f, x, z, reach=3.6, s=0.8):
    """A crystal cage hanging from an iron bracket on an outer wall (f: wall face, local -Y out, face near y = -1.9)."""
    A.box(A.props, f, (x, -1.95, z + 0.5), (0.9, 0.6, 2.4), IRON)
    A.beam(f, (x, -1.95, z + 1.4), (x, -reach - 0.3, z + 1.4), 0.3, 0.3, IRON, (1, 0, 0), A.props)
    A.beam(f, (x, -1.95, z - 0.3), (x, -(reach - 0.6), z + 1.3), 0.22, 0.22, IRON, (1, 0, 0), A.props)
    A.box(A.props, f, (x, -reach, z + 0.6), (0.12, 0.12, 0.9), IRON)
    crystal_cage(f, x, -reach, z - 3.3 * s + 0.15, s)


def rune_band(f, x, z, w, n=None, y=-2.05, plaque=True):
    """A carved limestone band over a door with a row of glowing runes (f: wall face, local -Y out); with plaque=False
    the runes sit straight on a face at local y."""
    if plaque:
        A.box(A.props, f, (x, y, z), (w, 0.6, 1.2), TRIM[0])
    n = n or max(3, int(w / 1.1))
    step = (w - 0.8) / n
    yf = y - 0.3 if plaque else y
    for k in range(n):
        cx = x - w / 2 + 0.4 + (k + 0.5) * step
        kind = (k * 7 + 3) % 4
        A.box(A.glow, f, (cx, yf - 0.05, z), (0.16, 0.1, 0.8), MANA)
        if kind == 0:
            A.box(A.glow, f, (cx, yf - 0.07, z + 0.2), (0.5, 0.1, 0.14), MANA)
        elif kind == 1:
            A.box(A.glow, f, (cx, yf - 0.07, z), (0.5, 0.1, 0.14), MANA, 0.0, Matrix.Rotation(0.6, 3, "Y"))
        elif kind == 2:
            A.box(A.glow, f, (cx + 0.18, yf - 0.07, z - 0.2), (0.14, 0.1, 0.4), MANA)
        else:
            A.box(A.glow, f, (cx, yf - 0.07, z - 0.22), (0.46, 0.1, 0.14), MANA, 0.0, Matrix.Rotation(-0.5, 3, "Y"))


def crossed_swords(m, x, y, z, length=5.4, shield_col=None):
    """A heater shield with two swords crossed behind it, on a wall (m: wall face, local -Y out, face at y)."""
    for sgn in (-1, 1):
        f = m @ frame(x, y - 0.25 - 0.06 * (sgn + 1), z) @ Matrix.Rotation(sgn * PI / 4, 4, "Y")
        A.box(A.props, f, (0, 0, -0.6), (0.4, 0.12, length - 1.6), BLADE)
        A.box(A.props, f, (0, 0, length / 2 - 0.85), (1.4, 0.24, 0.26), GOLD)
        A.box(A.props, f, (0, 0, length / 2 - 0.2), (0.22, 0.2, 1.1), TIMBER)
        A.box(A.props, f, (0, 0, length / 2 + 0.45), (0.4, 0.3, 0.3), GOLD)
    if shield_col:
        shield(m, x, y - 0.5, z + 0.3, 2.6, shield_col, "heater")


# -- signs, awnings, lamps --------------------------------------------------------------------------------------------
def shop_sign(m, x, y, z, kind, out=-1):
    """An iron bracket from a wall with a two-sided board and its emblem; kind mortar, spool, horseshoe or crest."""
    p = A.props
    f = m @ frame(x, y, z, 0 if out < 0 else PI)
    A.box(p, f, (0, -0.25, -0.6), (0.7, 0.5, 2.0), IRON)
    A.beam(f, (0, -0.3, 0.2), (0, -4.2, 0.2), 0.35, 0.35, IRON, (1, 0, 0), p)
    A.beam(f, (0, -0.3, -1.6), (0, -3.0, 0.1), 0.25, 0.25, IRON, (1, 0, 0), p)
    for dy in (-1.4, -3.4):
        A.box(p, f, (0, dy, -0.5), (0.12, 0.12, 1.2), IRON)
    A.box(p, f, (0, -2.4, -2.5), (0.4, 3.6, 3.0), OAK2, 0.1)
    A.box(p, f, (0, -2.4, -2.5), (0.5, 3.9, 0.3), GOLD)
    A.box(p, f, (0, -2.4, -0.95), (0.3, 3.0, 0.2), GOLD)
    for s in (-1, 1):
        g = f @ frame(s * 0.32, -2.4, -2.5)
        if kind == "mortar":
            extrude(p, g, [(-0.85, 0.3), (0.85, 0.3), (0.55, -0.75), (-0.55, -0.75)], "x", -0.06, 0.06, TRIM[0])
            A.box(p, g, (0, 0, 0.36), (0.13, 2.0, 0.22), GOLD)
            A.box(p, g, (0, 0, -0.85), (0.13, 1.4, 0.22), TRIM[1])
            A.beam(g, (0, -0.1, 0.0), (0, 0.75, 1.05), 0.34, 0.15, LIGHTWOOD, (1, 0, 0), p)
            for k in range(3):
                A.box(p, g, (0, -0.95 + k * 0.25, 0.75 + 0.12 * k), (0.12, 0.25, 0.5), LEAF[k % 3], 0.0, Matrix.Rotation(0.4 * (k - 1), 3, "X"))
        elif kind == "spool":
            A.box(p, g, (0, 0, 0.82), (0.13, 1.9, 0.32), OAK)
            A.box(p, g, (0, 0, -0.82), (0.13, 1.9, 0.32), OAK)
            A.box(p, g, (0, 0, 0), (0.12, 1.2, 1.3), WINE)
            for k in range(4):
                A.box(p, g, (0, 0, -0.45 + k * 0.3), (0.14, 1.22, 0.07), GOLD)
            A.beam(g, (0, -0.9, -1.1), (0, 1.0, 1.05), 0.12, 0.16, BLADE, (1, 0, 0), p)
        elif kind == "horseshoe":
            for k in range(9):
                t = 0.12 * PI - k * 1.24 * PI / 8
                A.box(p, g, (0.03 * (k % 2) * s, 0.72 * math.cos(t), 0.72 * math.sin(t) + 0.15), (0.13, 0.36, 0.52), IRON, 0.0, Matrix.Rotation(t, 3, "X"))
            for k in range(3):
                A.box(p, g, (0, -0.55 + k * 0.55, -0.62), (0.15, 0.12, 0.12), GOLD)
        else:
            outline = [(-0.8, 0.9), (0.8, 0.9), (0.8, 0.0), (0.45, -0.7), (0.0, -1.1), (-0.45, -0.7), (-0.8, 0.0)]
            extrude(p, g @ Matrix.Rotation(PI / 2, 4, "Z"), outline, "y", -0.06, 0.06, NAVY)
            A.box(p, g, (0, 0, 0.05), (0.14, 0.25, 1.8), GOLD)


def awning(f, x, z, w, depth, cols, drop=0.42):
    """A striped canvas awning on a wall face (local -Y out) with scalloped points along its edge."""
    n = max(4, round(w / 1.9))
    for i in range(n):
        x0, x1 = x - w / 2 + i * w / n, x - w / 2 + (i + 1) * w / n
        c = cols[i % len(cols)]
        verts = [(x0, -0.3, z), (x1, -0.3, z), (x1, -depth, z - depth * drop), (x0, -depth, z - depth * drop)]
        low = [(vx, vy, vz - 0.3) for vx, vy, vz in verts]
        A.add(A.props, f, verts + low, BOXF, c)
        tip = z - depth * drop - 0.2
        A.add(A.props, f, [(x0, -depth, tip), (x1, -depth, tip), ((x0 + x1) / 2, -depth, tip - 1.1), ((x0 + x1) / 2, -depth + 0.4, tip)],
              [(0, 1, 2), (0, 2, 3), (1, 3, 2), (0, 3, 1)], c)
    A.box(A.props, f, (x, -0.35, z + 0.25), (w + 0.6, 0.5, 0.5), IRON)
    for s in (-1, 1):
        A.beam(f, (x + s * (w / 2 - 0.3), -0.4, z - 2.6), (x + s * (w / 2 - 0.3), -depth + 0.4, z - depth * drop - 0.15), 0.2, 0.2, IRON, (1, 0, 0), A.props)


def casing(f, x0, x1, z0, z1, y0=-1.95, y1=2.15, head=0.6, sill=0.45, col=None):
    """A timber frame lining a rectangular wall opening (f: wall face; x0..x1, z0..z1 is the cut hole)."""
    b = A.R["Body_Frame"]
    c = col or OAK
    for xx in (x0 + 0.3, x1 - 0.3):
        A.box(b, f, (xx, (y0 + y1) / 2, (z0 + z1) / 2), (0.6, y1 - y0, z1 - z0), c)
    A.box(b, f, ((x0 + x1) / 2, (y0 + y1) / 2, z1 - head / 2), (x1 - x0 - 1.2, y1 - y0, head), c)
    if sill:
        A.box(b, f, ((x0 + x1) / 2, (y0 + y1) / 2, z0 + sill / 2), (x1 - x0 - 1.2, y1 - y0, sill), OAK2)
    A.box(b, f, ((x0 + x1) / 2, y0 - 0.2, z1 + 0.3), (x1 - x0 + 1.0, 0.4, 0.6), OAK2)


# -- shop goods -------------------------------------------------------------------------------------------------------
def bottle(g, m, x, y, z, s=1.0, colour=None, kind=0):
    c = colour or rng.choice(POTIONS)
    if kind == 0:
        A.tube(g, m, x, y, z, z + 0.9 * s, 0.32 * s, 0.32 * s, c, 8)
        A.tube(g, m, x, y, z + 0.9 * s, z + 1.15 * s, 0.32 * s, 0.12 * s, c, 8)
        A.tube(A.props, m, x, y, z + 1.15 * s, z + 1.42 * s, 0.11 * s, 0.11 * s, LIGHTWOOD, 6)
    elif kind == 1:
        A.tube(g, m, x, y, z, z + 0.25 * s, 0.3 * s, 0.46 * s, c, 8)
        A.tube(g, m, x, y, z + 0.25 * s, z + 0.65 * s, 0.46 * s, 0.14 * s, c, 8)
        A.tube(g, m, x, y, z + 0.65 * s, z + 0.95 * s, 0.13 * s, 0.13 * s, c, 6)
        A.tube(A.props, m, x, y, z + 0.95 * s, z + 1.15 * s, 0.15 * s, 0.15 * s, LIGHTWOOD, 6)
    else:
        A.box(g, m, (x, y, z + 0.4 * s), (0.6 * s, 0.6 * s, 0.8 * s), c)
        A.tube(A.props, m, x, y, z + 0.8 * s, z + 1.05 * s, 0.14 * s, 0.14 * s, LIGHTWOOD, 6)


def bottle_shelves(f, x0, x1, z0, levels=3, gap=2.0, depth=1.3, glow_every=3, g=None):
    """Wall shelves full of potion bottles (f: wall face, local -Y into the room)."""
    b = g or A.R["Body_Interior"]
    for k in range(levels):
        z = z0 + k * gap
        A.box(b, f, ((x0 + x1) / 2, -depth / 2, z), (x1 - x0, depth, 0.25), OAK2)
        xx, i = x0 + 0.5, 0
        while xx < x1 - 0.55:
            s = rng.uniform(0.75, 1.15)
            kind = rng.choice((0, 0, 1, 1, 2))
            bottle(A.glow if i % glow_every == 0 else A.props, f, xx, -depth / 2 + rng.uniform(-0.2, 0.2), z + 0.125, s, None, kind)
            xx += rng.uniform(0.8, 1.1) * s
            i += 1
    for xe in (x0 - 0.15, x1 + 0.15):
        A.box(b, f, (xe, -depth / 2, z0 + (levels - 1) * gap / 2 + 0.3), (0.3, depth, (levels - 1) * gap + 1.0), OAK)


def bolt_wall(f, x0, x1, z0, levels=5, gap=2.0, depth=1.2):
    """Cubby shelves stacked with cloth bolts showing their rolled ends (f: wall face, -Y into the room)."""
    b = A.R["Body_Interior"]
    L = x1 - x0
    A.box(b, f, ((x0 + x1) / 2, -0.15, z0 + levels * gap / 2), (L, 0.3, levels * gap + 0.4), OAK2)
    cols = max(2, round(L / 3.0))
    for k in range(levels + 1):
        A.box(b, f, ((x0 + x1) / 2, -depth / 2 - 0.15, z0 + k * gap), (L, depth - 0.3, 0.22), OAK)
    for c in range(cols + 1):
        A.box(b, f, (x0 + c * L / cols, -depth / 2 - 0.15, z0 + levels * gap / 2), (0.25, depth - 0.3, levels * gap + 0.2), OAK)
    for k in range(levels):
        for c in range(cols):
            cx = x0 + (c + 0.5) * L / cols
            n = int((L / cols - 0.6) / 0.95)
            for j in range(n):
                for row in range(2 if gap > 1.9 else 1):
                    htube(A.props, f, cx - (n - 1) * 0.475 + j * 0.95, -depth / 2 - 0.15 + 0.03 * ((j + row) % 3), z0 + k * gap + 0.56 + row * 0.86,
                          depth - 0.5, 0.42, rng.choice(FABRICS), "y")


def mannequin(x, y, z=FL, yaw=0.0, cloth=None, trim=None, enchanted=False):
    """A tailor's dress form on a turned stand, wearing a robe with a belt."""
    f = F_(x, y, z, yaw)
    p = A.props
    c = cloth or rng.choice(FABRICS)
    A.tube(p, f, 0, 0, 0, 0.3, 1.1, 1.0, OAK, 10)
    A.box(p, f, (0, 0, 1.25), (0.3, 0.3, 1.9), OAK)
    A.tube(p, f, 0, 0, 2.2, 4.4, 1.25, 0.75, c, 12)
    A.tube(p, f, 0, 0, 4.4, 5.9, 0.75, 0.95, c, 12)
    A.tube(p, f, 0, 0, 5.9, 6.35, 0.95, 0.42, c, 12)
    A.tube(p, f, 0, 0, 6.35, 6.8, 0.22, 0.22, LIGHTWOOD, 8)
    A.props.blob(f @ Vector((0, 0, 7.05)), 0.33, LIGHTWOOD)
    A.tube(p, f, 0, 0, 4.25, 4.6, 0.84, 0.84, trim or GOLD, 12)
    A.box(p, f, (0, -0.86, 4.42), (0.4, 0.12, 0.3), GOLD)
    for s in (-1, 1):
        A.tube(p, f, s * 0.95, 0, 4.4, 5.85, 0.24, 0.3, c, 8)
    if enchanted:
        A.tube(A.glow, f, 0, 0, 2.2, 2.45, 1.29, 1.27, MANA, 12)
        A.tube(A.glow, f, 0, 0, 5.75, 5.85, 0.99, 0.99, MANA, 12)
        octa(A.glow, f, 0, -0.98, 5.1, 0.2, 0.32, MANA, 1.0)


def spool(m, x, y, z, s=1.0, colour=None, g=None):
    g = g or A.props
    A.tube(g, m, x, y, z, z + 0.15 * s, 0.42 * s, 0.42 * s, OAK2, 8)
    A.tube(g, m, x, y, z + 0.15 * s, z + 0.75 * s, 0.3 * s, 0.3 * s, colour or rng.choice(FABRICS), 8)
    A.tube(g, m, x, y, z + 0.75 * s, z + 0.9 * s, 0.42 * s, 0.42 * s, OAK2, 8)


def herb_bundle(m, x, y, z, length=1.6):
    """A bundle of drying herbs hanging upside down from z."""
    A.box(A.props, m, (x, y, z - 0.45), (0.08, 0.08, 0.9), TIMBER)
    A.box(A.props, m, (x, y, z - 1.0), (0.3, 0.3, 0.25), GOLD)
    A.props.blob(m @ Vector((x, y, z - 1.0 - length * 0.45)), length * 0.33, rng.choice(LEAF), 1.5)
    if rng.random() < 0.5:
        A.props.blob(m @ Vector((x + 0.15, y, z - 1.0 - length * 0.75)), 0.22, rng.choice(FLOWER), 1.0)


def herb_bed(x0, y0, x1, y1, z=0.0, h=1.4, glow=False):
    """A raised limestone bed with soil and rows of herbs (and maybe a mana crystal growing in it)."""
    A.use("Stone_Base")
    o = rect(x0, y0, x1, y1)
    ring(A.stonework, o, -0.7, 0.0, z, z + h, LIMED + LIME[:2])
    ring(A.stonework, o, -0.85, 0.15, z + h, z + h + 0.3, TRIM)
    A.box(A.props, M, ((x0 + x1) / 2, (y0 + y1) / 2, z + (h - 0.25) / 2), (x1 - x0 - 1.4, y1 - y0 - 1.4, h - 0.25), SOIL)
    rows = max(1, int((y1 - y0 - 1.4) / 1.4))
    for r in range(rows):
        yy = y0 + 0.7 + (r + 0.5) * (y1 - y0 - 1.4) / rows
        xx = x0 + 1.2
        while xx < x1 - 1.1:
            if glow and abs(xx - (x0 + x1) / 2) < 0.8 and r == rows // 2:
                octa(A.glow, M, xx, yy, z + h + 0.6, 0.45, 1.6, MANA, 0.6)
                xx += 1.6
                continue
            A.props.blob(W(xx, yy, z + h + 0.25), rng.uniform(0.45, 0.7), rng.choice(LEAF), 0.85)
            if rng.random() < 0.35:
                A.props.blob(W(xx + 0.2, yy - 0.2, z + h + 0.75), 0.24, rng.choice(FLOWER))
            xx += rng.uniform(0.9, 1.25)


def round_stool(x, y, z=FL):
    return stool(x, y, z, 0.0, True)


def table(x, y, w, d, z=FL, yaw=0.0, top=3.4, g=None):
    g = g or A.R["Body_Interior"]
    f = F_(x, y, z, yaw)
    A.box(g, f, (0, 0, top - 0.2), (w, d, 0.4), LIGHTWOOD)
    legs(g, f, w, d, top - 0.4, 0.45, 0.45)
    A.box(g, f, (0, 0, 0.8), (w - 1.0, 0.3, 0.3), OAK2)
    return f


def chest(x, y, z=FL, yaw=0.0, w=2.4, d=1.5, h=1.5, colour=None):
    f = F_(x, y, z, yaw)
    A.box(A.props, f, (0, 0, h / 2), (w, d, h), colour or OAK2, 0.08)
    A.box(A.props, f, (0, 0, h + 0.1), (w + 0.1, d + 0.1, 0.2), OAK)
    for s in (-1, 1):
        A.box(A.props, f, (s * (w / 2 - 0.35), 0, h / 2 + 0.05), (0.2, d + 0.12, h + 0.3), IRON)
    A.box(A.props, f, (0, -d / 2 - 0.08, h * 0.7), (0.4, 0.14, 0.45), GOLD)


def hay_bale(m, x, y, z, yaw=0.0, s=1.0):
    f = m @ frame(x, y, z, yaw)
    A.box(A.props, f, (0, 0, 0.75 * s), (2.6 * s, 1.5 * s, 1.5 * s), rng.choice(HAY), 0.12)
    for dx in (-0.6, 0.6):
        A.box(A.props, f, (dx * s, 0, 0.75 * s), (0.14, 1.56 * s, 1.56 * s), TIMBER)


def training_dummy(x, y, z=0.0, yaw=0.0):
    f = F_(x, y, z, yaw)
    p = A.props
    A.box(p, f, (0, 0, 0.2), (2.0, 2.0, 0.4), OAK2)
    A.box(p, f, (0, 0, 3.2), (0.5, 0.5, 5.6), LIGHTWOOD)
    A.box(p, f, (0, 0, 4.6), (3.8, 0.42, 0.42), LIGHTWOOD)
    A.props.blob(f @ Vector((0, 0, 4.3)), 1.1, HAY[0], 1.3)
    A.props.blob(f @ Vector((0, 0, 6.35)), 0.68, HAY[1])
    A.box(p, f, (0, -0.85, 4.5), (1.2, 0.2, 1.2), WINE)
    A.box(p, f, (0, -0.95, 4.5), (0.5, 0.12, 0.5), TRIM[0])
    for s in (-1, 1):
        A.box(p, f, (s * 1.95, 0, 4.6), (0.3, 0.6, 0.6), HAY[0])


def archery_target(x, y, z=0.0, yaw=0.0):
    f = F_(x, y, z, yaw)
    p = A.props
    for s in (-1, 1):
        A.beam(f, (s * 1.4, 0.6, 0.0), (s * 0.9, 0.0, 5.6), 0.35, 0.35, OAK, (1, 0, 0), p)
    A.beam(f, (0, 2.2, 0.0), (0, 0.3, 5.0), 0.35, 0.35, OAK, (1, 0, 0), p)
    w = f @ frame(0, -0.3, 4.2) @ Matrix.Rotation(PI / 2 - 0.15, 4, "X")
    for k, (r, c) in enumerate(((2.1, HAY[0]), (1.7, TRIM[0]), (1.25, NAVY), (0.8, WINE), (0.35, GOLD))):
        A.tube(p, w, 0, 0, -0.35 - 0.06 * k, 0.35 + 0.06 * k, r, r, c, 16)
    for k in range(3):
        a = 1.3 * k + 0.4
        A.beam(w, (0.5 * math.cos(a) * (k + 1) * 0.4, 0.5 * math.sin(a) * (k + 1) * 0.4, 0.4), (0.5 * math.cos(a), 0.5 * math.sin(a), 2.6),
               0.08, 0.08, LIGHTWOOD, (1, 0, 0), p)


def wall_seg(g, x0, y0, x1, y1, z0, z1, thick, colour, bevel=0.1):
    L = math.hypot(x1 - x0, y1 - y0)
    f = M @ frame((x0 + x1) / 2, (y0 + y1) / 2, 0, math.atan2(y1 - y0, x1 - x0))
    A.box(g, f, (0, 0, (z0 + z1) / 2), (L, thick, z1 - z0), colour, bevel)
    return f, L


def fence(x0, y0, x1, y1, h=4.2, step=3.0, g=None):
    """Post and rail fence along a line (collides: Body_Frame)."""
    g = g or A.R["Body_Frame"]
    L = math.hypot(x1 - x0, y1 - y0)
    f = M @ frame((x0 + x1) / 2, (y0 + y1) / 2, 0, math.atan2(y1 - y0, x1 - x0))
    n = max(1, round(L / step))
    for k in range(n + 1):
        A.box(g, f, (-L / 2 + k * L / n, 0, h / 2), (0.6, 0.6, h), OAK)
        A.box(A.props, f, (-L / 2 + k * L / n, 0, h + 0.1), (0.75, 0.75, 0.2), OAK2)
    for z in (h * 0.45, h - 0.5):
        A.box(g, f, (0, -0.42, z), (L, 0.24, 0.5), LIGHTWOOD)


def iron_rail(x0, y0, x1, y1, z0, h=2.4, step=0.7):
    L = math.hypot(x1 - x0, y1 - y0)
    f = M @ frame((x0 + x1) / 2, (y0 + y1) / 2, 0, math.atan2(y1 - y0, x1 - x0))
    n = max(1, round(L / step))
    for k in range(n + 1):
        A.box(A.props, f, (-L / 2 + k * L / n, 0, z0 + h / 2), (0.14, 0.14, h), IRON)
        if k % 3 == 0:
            A.box(A.props, f, (-L / 2 + k * L / n, 0, z0 + h + 0.15), (0.28, 0.28, 0.3), GOLD)
    A.box(A.props, f, (0, 0, z0 + h - 0.2), (L, 0.2, 0.2), IRON)
    A.box(A.props, f, (0, 0, z0 + 0.4), (L, 0.2, 0.2), IRON)
