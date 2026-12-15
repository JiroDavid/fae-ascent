"""The tower of the floors: pale stone drums stacked like a wedding cake, ribbed and arch windowed,
ringed with floating halos of light. After refs/forest_and_tower.png. Origin at the centre of its foot."""
import math

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())

TOWER_STONE = tints("DAD4C4", "CEC8B8", "E4DECF", "C2BCAC", "D3CCB9")
TOWER_DARK = tints("8A857B", "7C776E")
TOWER_ROOF = tints("7C8BA6", "8998B2", "6F7E99")
HALO = hexc("D6EEFF")
BRASS = hexc("B98F4C")


def arch(a, f, x, z, w, h, depth=3.0):
    """A pointed window: stone surround, glowing pane."""
    pts = [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h), (x, z + h + w * 0.95), (x - w / 2, z + h)]
    k = len(pts)
    verts = [(px, -0.3, pz) for px, pz in pts] + [(px, 0.4, pz) for px, pz in pts]
    faces = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
    a.add(a.glow, f, verts, faces, GLOW)
    for s in (-1, 1):
        a.box(a.stonework, f, (x + s * (w / 2 + depth / 2), -depth / 2 + 0.2, z + h / 2 + w * 0.3), (depth, depth, h + w * 0.7), rng.choice(TOWER_STONE), 0.25)
    a.box(a.stonework, f, (x, -depth / 2 + 0.2, z + h + w * 0.95 + depth / 2), (w * 0.8, depth, depth), TOWER_DARK[0], 0.2)
    a.box(a.stonework, f, (x, -depth / 2 + 0.2, z - depth / 2), (w + depth * 2, depth * 1.4, depth), TOWER_STONE[2], 0.25)


def drum(a, z0, height, r, ribs, rows, narrow):
    n = 48
    z1 = z0 + height
    a.tube(a.stonework, HERE, 0, 0, z0, z1, r, r * narrow, TOWER_STONE[0], n)
    # courses of dressed stone read as bands
    for k in range(1, int(height / 66)):
        z = z0 + k * 66
        rr = r + (r * narrow - r) * k * 66 / height
        a.tube(a.stonework, HERE, 0, 0, z - 1.2, z + 1.2, rr + 1.6, rr + 1.6, TOWER_STONE[k % 5], n)
    for i in range(ribs):
        t = i * 2 * PI / ribs
        rr = r + 2
        a.box(a.stonework, frame(0, 0, 0, t), (rr + 3.5, 0, z0 + height / 2), (7, 10, height), TOWER_STONE[i % 5], 0.8)
        a.box(a.stonework, frame(0, 0, 0, t), (rr + 5.0, 0, z0 + height - 3), (10, 14, 8), TOWER_DARK[0], 0.6)
        a.pyramid(frame(0, 0, 0, t), rr + 3.5, 0, z1 + 4, 8, 28, TOWER_ROOF, 4)
    for row in range(rows):
        z = z0 + height * (0.2 + 0.6 * row / max(1, rows - 1) if rows > 1 else 0.5)
        for i in range(ribs):
            t = (i + 0.5) * 2 * PI / ribs
            rr = r + (r * narrow - r) * (z - z0) / height
            arch(a, frame(math.cos(t) * (rr + 0.6), math.sin(t) * (rr + 0.6), 0, t + PI / 2), 0, z, 9, height * 0.08, 4.0)
    # the cornice and a balcony walk
    rc = r * narrow
    a.tube(a.stonework, HERE, 0, 0, z1 - 34, z1 - 8, rc, rc + 26, TOWER_STONE[2], n)
    a.tube(a.stonework, HERE, 0, 0, z1 - 8, z1 + 5, rc + 26, rc + 26, TOWER_DARK[1], n)
    for i in range(ribs):
        t = i * 2 * PI / ribs
        a.beam(HERE, (math.cos(t) * (rc + 2), math.sin(t) * (rc + 2), z1 - 60), (math.cos(t) * (rc + 24), math.sin(t) * (rc + 24), z1 - 8), 6, 6, TOWER_STONE[i % 5], (0, 0, 1), a.stonework)
    for i in range(n):
        t = i * 2 * PI / n
        a.box(a.stonework, frame(0, 0, 0, t), (rc + 25.2, 0, z1 + 8), (2.4, 2 * PI * (rc + 25) / n - 1, 6), TOWER_STONE[i % 5], 0.2)
        if i % 4 == 0:
            a.box(a.stonework, frame(0, 0, 0, t), (rc + 25.2, 0, z1 + 14), (4.4, 4.4, 14), TOWER_STONE[1], 0.3)
    a.solid(HERE, (0, 0, z0 + height / 2), (r * 1.7, r * 1.7, height), True)


def halo(a, z, radius, width=3.4, thick=1.6):
    n = 128
    for i in range(n):
        t = i * 2 * PI / n
        a.box(a.glow, frame(0, 0, 0, t), (radius, 0, z), (width, 2 * PI * radius / n + 0.4, thick), HALO)
    # struts that hold it to the stone
    for i in range(0, n, 16):
        t = i * 2 * PI / n
        a.beam(HERE, (math.cos(t) * (radius - 30), math.sin(t) * (radius - 30), z - 6), (math.cos(t) * radius, math.sin(t) * radius, z), 1.6, 1.6, BRASS, (0, 0, 1), a.stonework)


TIERS = 16
HEIGHTS = [330 - 6 * k for k in range(TIERS)]
RIBS = [44 - 1 * k for k in range(TIERS)]
R0 = 400.0


def narrow_of(i):
    return 0.985 if i % 2 == 0 else 0.97


def tower():
    a = City("Tower", 1024)
    # a low plinth only, so the great gate can stand against the wall
    a.tube(a.stonework, HERE, 0, 0, -40, 8, 500, 470, TOWER_STONE[3], 64)
    a.tube(a.stonework, HERE, 0, 0, 8, 14, 470, 450, TOWER_STONE[2], 64)
    z, r = 14, R0
    for i, h in enumerate(HEIGHTS):
        narrow = narrow_of(i)
        drum(a, z, h, r, RIBS[i], 2 if i < 4 else 1, narrow)
        top = z + h
        if i % 3 == 2:
            halo(a, top + 90, r * 1.7, 4.6, 2.2)
            halo(a, top + 80, r * 1.78, 2.4, 1.2)
        z = top + 14
        r = r * narrow
    return a


ASSETS = [tower()]
SOLIDS = publish(ASSETS, 800)
