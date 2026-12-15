"""The town of Aster, drawn from the concept sheet: heavy half timber on stone, one design per purpose.
Door faces -Y, origin at ground level. Doors are 7 wide and 10 high; a storey is 12 to 14 studs."""
import math

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\parts.py").read())

PI = math.pi
OAK = hexc("5B3A27")
OAK2 = hexc("6F4730")
LIGHTWOOD = hexc("9C6F46")
PLASTERS = tints("F4E4C1", "F0DCB4", "F7EBD0", "EBD3AD")
STONES = tints("B9AD9C", "A89B8C", "C7BBA8", "998F86", "B3A08C")
MORTAR = hexc("7E746C")
TERRA = tints("B5603A", "C26D43", "A55433", "CC7B4C", "AE5B37")
SLATEB = tints("4A5873", "566480", "404E68", "61708C", "4E5C78")
IRON = hexc("2F2C35")
RED = hexc("A93B36")
STRIPE = hexc("F4EBD6")
GLASS = tints("3E6FD0", "C0455C", "E0A93A", "4AA078", "7C55B8")
SHUT = {"teal": hexc("3C7A70"), "red": hexc("8E3B33"), "blue": hexc("3F5F8C"), "brown": hexc("7A4A2C")}


class City(Asset):
    def __init__(self, name, size=1024):
        super().__init__(name, size)
        self.stonework, self.props = Group(name + "_Stone"), Group(name + "_Props")

    def groups(self):
        return (("Body", self.body), ("Stone", self.stonework), ("Props", self.props), ("Roof", self.roof), ("Glow", self.glow))

    def smoke(self, m, x, y, z):
        c = m @ Vector((x, y, z))
        self.solids.append((tuple(c), (0, 0, 0), 0.0, False))

    # -- face-local pieces: f has X along the wall, -Y outward, Z up ----------------
    def stones(self, f, x0, x1, z0, z1, holes=(), big=3.4, tall=1.9):
        """Irregular blocks over a mortar core, leaving the holes (x0, x1, z0, z1) open."""
        rows = max(1, round((z1 - z0) / tall))
        step = (z1 - z0) / rows
        for r in range(rows):
            lo, hi = z0 + r * step, z0 + (r + 1) * step
            spans = [(x0, x1)]
            for hx0, hx1, hz0, hz1 in holes:
                if hz0 < hi - 0.3 and hz1 > lo + 0.3:
                    spans = [p for a, b in spans for p in ((a, min(b, hx0)), (max(a, hx1), b)) if p[1] - p[0] > 0.4]
            for a, b in spans:
                x = a
                while x < b - 0.05:
                    w = min(rng.uniform(big * 0.6, big * 1.3), b - x)
                    if b - x - w < big * 0.45:
                        w = b - x
                    out = rng.uniform(0.05, 0.3)
                    self.box(self.stonework, f, (x + w / 2, -out / 2, (lo + hi) / 2), (w - 0.18, 0.5 + out, step - 0.18), rng.choice(STONES))
                    x += w

    def win(self, f, x, z, w=4.0, h=5.4, shutters=None, flowers=False, y=0.0):
        g, b = self.glow, self.body
        self.box(g, f, (x, y - 0.15, z), (w, 0.2, h), GLOW)
        for s in (-1, 1):
            self.box(b, f, (x + s * (w / 2 + 0.25), y - 0.45, z), (0.55, 0.75, h + 1.0), OAK)
        self.box(b, f, (x, y - 0.5, z + h / 2 + 0.35), (w + 1.5, 0.9, 0.7), OAK)
        self.box(b, f, (x, y - 0.6, z - h / 2 - 0.3), (w + 1.6, 1.15, 0.6), OAK2)
        for k in (-1, 1):
            self.box(b, f, (x + k * w / 6, y - 0.32, z), (0.2, 0.15, h), OAK)
            self.box(b, f, (x, y - 0.32, z + k * h / 6), (w, 0.15, 0.2), OAK)
        if shutters:
            for s in (-1, 1):
                cx = x + s * (w / 2 + 1.55)
                self.box(b, f, (cx, y - 0.55, z), (1.9, 0.35, h + 0.3), shutters)
                for dz in (-h * 0.3, h * 0.3):
                    self.box(b, f, (cx, y - 0.78, z + dz), (1.9, 0.15, 0.4), IRON)
        if flowers:
            self.box(b, f, (x, y - 1.15, z - h / 2 - 1.1), (w + 0.8, 1.1, 1.0), LIGHTWOOD)
            for i in range(7):
                px = x - w / 2 + i * w / 6
                self.props.blob(f @ Vector((px, y - 1.2, z - h / 2 - 0.35)), rng.uniform(0.45, 0.65), rng.choice(LEAF), 0.8)
                if i % 2 == 0:
                    self.props.blob(f @ Vector((px + 0.3, y - 1.55, z - h / 2 - 0.1)), 0.3, rng.choice(FLOWER))

    def archdoor(self, f, x, half=3.5, high=7.0, z0=0.0, steps=True):
        """A plank door under a ring of voussoirs, iron strapped."""
        n = 10
        pts = [(x - half, z0), (x + half, z0)] + [(x + half * math.cos(PI * i / n), z0 + high + half * 0.8 * math.sin(PI * i / n)) for i in range(n + 1)]
        k = len(pts)
        verts = [(px, -0.45, pz) for px, pz in pts] + [(px, 0.1, pz) for px, pz in pts]
        faces = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
        self.add(self.body, f, verts, faces, OAK2)
        for i in range(-int(half), int(half) + 1):
            top = z0 + high + half * 0.8 * math.sqrt(max(0, 1 - (i / half) ** 2))
            self.box(self.body, f, (x + i, -0.5, (z0 + top) / 2), (0.14, 0.12, top - z0 - 0.3), OAK)
        for z in (z0 + 1.6, z0 + high - 0.6):
            self.box(self.props, f, (x, -0.65, z), (half * 1.8, 0.18, 0.45), IRON)
        self.box(self.props, f, (x + half * 0.5, -0.8, z0 + high * 0.5), (0.55, 0.4, 0.55), GOLD)
        for i in range(n + 1):
            t = PI * i / n
            self.box(self.stonework, f, (x + math.cos(t) * (half + 0.7), -0.55, z0 + high + math.sin(t) * (half * 0.8 + 0.7)),
                     (1.5, 1.1, 1.35), rng.choice(STONES), 0.2, Matrix.Rotation(PI / 2 - t, 3, "Y"))
        for s in (-1, 1):
            for j in range(4):
                self.box(self.stonework, f, (x + s * (half + 0.7), -0.55, z0 + (j + 0.5) * high / 4), (1.6 if j % 2 else 1.2, 1.1, high / 4 - 0.15), rng.choice(STONES), 0.2)
        if steps:
            self.box(self.stonework, f, (x, -1.8, z0 + 0.3), (half * 2 + 3.5, 2.6, 0.6), STONES[1], 0.15)

    def timber(self, f, length, h, bays, shutters=None, flowers=False):
        """A half-timbered face. bays is one letter per bay: w window, b braces, x cross, s small window, d door, o blank."""
        b, n = self.body, len(bays)
        step = length / n
        for i in range(n + 1):
            self.box(b, f, (-length / 2 + i * step, -0.25, h / 2), (1.0 if i in (0, n) else 0.75, 0.6, h), OAK)
        self.box(b, f, (0, -0.35, 0.55), (length + 0.8, 0.85, 1.1), OAK)
        self.box(b, f, (0, -0.35, h - 0.55), (length + 0.8, 0.85, 1.1), OAK)
        for i, kind in enumerate(bays):
            x0 = -length / 2 + i * step
            x = x0 + step / 2
            if kind in "ws":
                w = min(step - 2.0, 4.4 if kind == "w" else 2.8)
                tall = h * (0.46 if kind == "w" else 0.34)
                z = h * 0.57
                self.win(f, x, z, w, tall, shutters if step > w + 5.2 else None, flowers)
                sill = z - tall / 2 - 0.85
                self.box(b, f, (x, -0.25, sill), (step, 0.55, 0.6), OAK)
                self.beam(f, (x0 + 0.4, -0.25, 1.1), (x + 0.0, -0.25, sill), 0.6, 0.5, OAK2)
                self.beam(f, (x0 + step - 0.4, -0.25, 1.1), (x, -0.25, sill), 0.6, 0.5, OAK2)
            elif kind == "x":
                self.beam(f, (x0 + 0.4, -0.25, 1.1), (x0 + step - 0.4, -0.25, h - 1.1), 0.65, 0.5, OAK2)
                self.beam(f, (x0 + step - 0.4, -0.22, 1.1), (x0 + 0.4, -0.22, h - 1.1), 0.65, 0.5, OAK2)
            elif kind == "b":
                lean = 1 if i < n / 2 else -1
                a, c = (x0 + 0.4, x0 + step - 0.4) if lean > 0 else (x0 + step - 0.4, x0 + 0.4)
                self.beam(f, (a, -0.25, 1.1), (c, -0.25, h - 1.1), 0.7, 0.5, OAK2)
                self.box(b, f, (x, -0.25, h * 0.55), (step, 0.55, 0.55), OAK)
            elif kind == "d":
                self.archdoor(f, x, min(2.8, step / 2 - 0.9), h * 0.55, 1.0, steps=False)

    def faces(self, m, cx, cy, z0, w, d):
        return {
            "f": (m @ frame(cx, cy - d / 2, z0, 0), w),
            "b": (m @ frame(cx, cy + d / 2, z0, PI), w),
            "r": (m @ frame(cx + w / 2, cy, z0, PI / 2), d),
            "l": (m @ frame(cx - w / 2, cy, z0, -PI / 2), d),
        }

    def upper(self, m, cx, cy, z0, w, d, h, bays, colour=None, shutters=None, flowers=False, brackets=True):
        """One jettied half-timbered storey. bays: letters for f, b, l, r."""
        self.box(self.body, m, (cx, cy, z0 + h / 2), (w - 0.3, d - 0.3, h), colour or PLASTERS[0])
        for key, (f, length) in self.faces(m, cx, cy, z0, w, d).items():
            pattern = bays.get(key)
            if pattern:
                self.timber(f, length, h, pattern, shutters, flowers and key == "f")
            if brackets and key in "fb":
                count = max(2, round(length / 7))
                for i in range(count + 1):
                    x = -length / 2 + 0.8 + i * (length - 1.6) / count
                    self.box(self.body, f, (x, 0.2, -0.45), (0.9, 2.0, 0.9), OAK)
                    self.beam(f, (x, 1.2, -3.4), (x, -0.5, -0.8), 0.75, 0.75, OAK2, (1, 0, 0))
        self.solid(m, (cx, cy, z0 + h / 2), (w - 0.6, d - 0.6, h), True)

    def ground(self, m, cx, cy, w, d, h, doors=(0,), windows=(), side_windows=True, shutters=None):
        """A solid stone ground storey with a plinth that carries on below ground."""
        self.box(self.stonework, m, (cx, cy, h / 2 - 2.5), (w - 0.5, d - 0.5, h + 5), MORTAR)
        for key, (f, length) in self.faces(m, cx, cy, 0, w, d).items():
            holes = []
            if key == "f":
                holes += [(x - 4.6, x + 4.6, 0, 11.4) for x in doors]
                holes += [(x - 3.0, x + 3.0, 3.2, 10.6) for x in windows]
            self.stones(f, -length / 2, length / 2, -4.0, h, holes)
            if key == "f":
                for x in doors:
                    self.archdoor(f, x, 3.4, 7.0)
                for x in windows:
                    self.win(f, x, 6.8, 4.2, 5.4, shutters, True)
            elif side_windows and key in "lr" and length > 16:
                self.win(f, 0, 6.8, 3.6, 5.0, shutters)
            self.box(self.stonework, f, (0, -0.45, h - 0.35), (length + 0.9, 1.0, 0.8), STONES[2])
        self.solid(m, (cx, cy, h / 2 - 2), (w - 0.4, d - 0.4, h + 4), True)

    def shell(self, w, d, h, door=12.0, windows=(), back=(), sides=2, shutters=None, thick=1.3):
        """A hollow stone ground floor you can walk into, door in the middle of the front."""
        half = door / 2
        for s in (-1, 1):
            run = w / 2 - half
            self.box(self.stonework, HERE, (s * (half + run / 2), -d / 2 + thick / 2, h / 2), (run, thick, h), MORTAR)
            self.solid(HERE, (s * (half + run / 2), -d / 2 + 0.7, h / 2), (run - 0.3, 1.0, h), True)
            self.box(self.stonework, HERE, (s * (w / 2 - thick / 2), 0, h / 2), (thick, d, h), MORTAR)
            self.solid(HERE, (s * (w / 2 - 0.7), 0, h / 2), (1.0, d - 0.3, h), True)
            self.box(self.body, HERE, (s * (w / 2 - thick - 0.1), 0, h / 2), (0.2, d - 2 * thick, h), PLASTERS[1])
            self.box(self.body, HERE, (s * (half + run / 2), -d / 2 + thick + 0.1, h / 2), (run, 0.2, h), PLASTERS[1])
        self.box(self.stonework, HERE, (0, d / 2 - thick / 2, h / 2), (w, thick, h), MORTAR)
        self.solid(HERE, (0, d / 2 - 0.7, h / 2), (w - 0.3, 1.0, h), True)
        self.box(self.body, HERE, (0, d / 2 - thick - 0.1, h / 2), (w - 2 * thick, 0.2, h), PLASTERS[1])
        # lintel over the door, and the door leaves standing open inside
        self.box(self.stonework, HERE, (0, -d / 2 + thick / 2, h - (h - 11) / 2), (door, thick, h - 11), MORTAR)
        self.solid(HERE, (0, -d / 2 + 0.7, h - (h - 11) / 2), (door, 1.0, h - 11), True)
        for s in (-1, 1):
            self.box(self.body, HERE, (s * (half - 0.2), -d / 2 + thick + 2.6, 5.4), (0.5, 5.2, 10.6), OAK2)
        for key, (f, length) in self.faces(HERE, 0, 0, 0, w, d).items():
            holes = []
            if key == "f":
                holes = [(-half - 1.6, half + 1.6, 0, 12.6)] + [(x - 3.0, x + 3.0, 3.0, 11.0) for x in windows]
            self.stones(f, -length / 2, length / 2, -3.0, h, holes)
            if key == "f":
                for x in windows:
                    self.win(f, x, 7.0, 4.2, 5.8, shutters, True)
                n = 14
                for i in range(n + 1):
                    t = PI * i / n
                    self.box(self.stonework, f, (math.cos(t) * (half + 0.7), -0.6, 8.0 + math.sin(t) * 4.6), (1.7, 1.2, 1.5), rng.choice(STONES), 0.2, Matrix.Rotation(PI / 2 - t, 3, "Y"))
                for s in (-1, 1):
                    for j in range(5):
                        self.box(self.stonework, f, (s * (half + 0.7), -0.6, (j + 0.5) * 8 / 5), (1.8 if j % 2 else 1.4, 1.2, 1.45), rng.choice(STONES), 0.2)
            elif key == "b":
                for x in back:
                    self.win(f, x, 7.0, 4.0, 5.4)
            else:
                for k in range(sides):
                    self.win(f, -length / 2 + (k + 0.5) * length / sides, 7.0, 4.0, 5.4, shutters)
            self.box(self.stonework, f, (0, -0.5, h - 0.4), (length + 1.0, 1.1, 0.9), STONES[2])
        self.box(self.body, HERE, (0, 0, h + 0.4), (w - 0.2, d - 0.2, 0.8), OAK)
        self.solid(HERE, (0, 0, h + 0.4), (w, d, 0.8))

    def roofing(self, m, cx, cy, z, w, d, rise, colours, axis="x", over=2.6, side=1.6, ends=None, solid=True):
        """A tiled gable; axis is the way the ridge runs."""
        if axis == "x":
            self.gable(m, cx, cy, z, w, d, rise, colours, over, side, ends or PLASTERS[0], 2.6, solid)
        else:
            self.gable(m @ frame(cx, cy, 0, PI / 2), 0, 0, z, d, w, rise, colours, over, side, ends or PLASTERS[0], 2.6, solid)

    def gable_front(self, m, cx, y, z, w, rise, windows=1, face=0.0):
        """Timbering and a window on a gable end that faces out."""
        f = m @ frame(cx, y, z, face)
        self.beam(f, (-w * 0.3, -0.3, 0.5), (0, -0.3, rise * 0.62), 0.7, 0.5, OAK2)
        self.beam(f, (w * 0.3, -0.3, 0.5), (0, -0.3, rise * 0.62), 0.7, 0.5, OAK2)
        if windows:
            self.win(f, 0, rise * 0.27, 3.2, min(4.4, rise * 0.3), None, False, -0.2)

    def dormer(self, m, x, y, z, colours, face=0.0):
        f = m @ frame(x, y, z, face)
        self.box(self.body, f, (0, 2.0, 1.8), (6.2, 5.4, 5.4), PLASTERS[2])
        for s in (-1, 1):
            self.box(self.body, f, (s * 3.0, -0.7, 1.8), (0.7, 0.6, 5.4), OAK)
        self.win(f, 0, 2.0, 3.2, 3.4, None, False, -0.7)
        self.gable(f @ frame(0, 1.6, 0, PI / 2), 0, 0, 4.5, 5.8, 6.6, 3.6, colours, 0.9, 0.9, PLASTERS[2], 1.9, False)

    def stack(self, m, x, y, z0, top, size=3.6):
        z = z0
        k = 0
        while z < top:
            h = min(1.5, top - z)
            for dx in (-0.25, 0.25):
                self.box(self.stonework, m, (x + dx * size + (0.15 if k % 2 else -0.15), y, z + h / 2), (size / 2 - 0.1, size, h - 0.15), rng.choice(STONES))
            z += 1.5
            k += 1
        self.box(self.stonework, m, (x, y, top + 0.3), (size + 1.0, size + 1.0, 0.7), STONES[3], 0.15)
        for s in (-0.22, 0.22):
            self.box(self.stonework, m, (x + s * size, y, top + 1.4), (1.0, 1.0, 1.6), TERRA[2])
        self.smoke(m, x, y, top + 2.6)

    def awning(self, f, x, z, w, depth, colour, posts=True):
        n = max(4, round(w / 2.2))
        for i in range(n):
            x0, x1 = x - w / 2 + i * w / n, x - w / 2 + (i + 1) * w / n
            c = colour if i % 2 == 0 else STRIPE
            verts = [(x0, -0.3, z), (x1, -0.3, z), (x1, -depth, z - depth * 0.42), (x0, -depth, z - depth * 0.42)]
            low = [(vx, vy, vz - 0.3) for vx, vy, vz in verts]
            self.add(self.props, f, verts + low, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], c)
            tip = z - depth * 0.42 - 0.2
            self.add(self.props, f, [(x0, -depth, tip), (x1, -depth, tip), ((x0 + x1) / 2, -depth, tip - 1.1), ((x0 + x1) / 2, -depth + 0.4, tip)],
                     [(0, 1, 2), (0, 2, 3), (1, 3, 2), (0, 3, 1)], c)
        if posts:
            for s in (-1, 1):
                top = z - depth * 0.42 - 0.3
                self.box(self.props, f, (x + s * (w / 2 - 0.3), -depth + 0.3, top / 2), (0.6, 0.6, top), OAK)
                self.solid(f, (x + s * (w / 2 - 0.3), -depth + 0.3, top / 2), (0.6, 0.6, top))

    def table(self, f, x, y, w, depth=3.0, goods=True, z=3.2):
        self.box(self.props, f, (x, y, z), (w, depth, 0.5), LIGHTWOOD)
        for sx in (-1, 1):
            for sy in (-1, 1):
                self.box(self.props, f, (x + sx * (w / 2 - 0.5), y + sy * (depth / 2 - 0.4), z / 2), (0.55, 0.55, z), OAK)
        self.solid(f, (x, y, z / 2), (w, depth, z + 0.4))
        if goods:
            colours = tints("D9503A", "F2B53C", "7BA845", "9A5AAE", "E8893C")
            count = max(2, int(w / 2.6))
            for k in range(count):
                cx = x - w / 2 + (k + 0.5) * w / count
                self.box(self.props, f, (cx, y, z + 0.55), (w / count - 0.35, depth - 0.5, 0.65), OAK2)
                colour = colours[(k + int(abs(x))) % len(colours)]
                for i in range(5):
                    self.props.blob(f @ Vector((cx + (i % 3 - 1) * 0.55, y - 0.4 + (i // 3) * 0.7, z + 1.05)), 0.42, colour)

    def barrel(self, f, x, y, r=1.4, h=3.4, z=0.0):
        n = 10
        rings = [(z, r * 0.82), (z + h / 2, r), (z + h, r * 0.82)]
        verts = [(x + math.cos(2 * PI * i / n) * rr, y + math.sin(2 * PI * i / n) * rr, zz) for zz, rr in rings for i in range(n)]
        faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)]
        faces += [tuple(range(n - 1, -1, -1)), tuple(range(2 * n, 3 * n))]
        self.add(self.props, f, verts, faces, LIGHTWOOD)
        for k in (0.22, 0.78):
            self.tube(self.props, f, x, y, z + h * k - 0.15, z + h * k + 0.15, r * 0.97, r * 0.97, IRON, n)
        self.solid(f, (x, y, z + h / 2), (r * 1.7, r * 1.7, h))

    def crate(self, f, x, y, s=2.6, z=0.0):
        self.box(self.props, f, (x, y, z + s / 2), (s, s, s), LIGHTWOOD, 0.12)
        for dz in (0.2, s - 0.2):
            self.box(self.props, f, (x, y, z + dz), (s + 0.2, s + 0.2, 0.35), OAK)
        self.solid(f, (x, y, z + s / 2), (s, s, s))

    def hanging_sign(self, f, x, z, kind):
        self.sign(f, x, -0.3, z, kind)

    def flag(self, m, x, y, z, colour, long=7.0):
        self.box(self.props, m, (x, y, z + 4), (0.4, 0.4, 8), IRON)
        self.box(self.props, m, (x, y, z + 8.2), (0.9, 0.9, 0.9), GOLD, 0.3)
        self.add(self.props, m, [(x + 0.2, y, z + 7.8), (x + long, y, z + 6.6), (x + 0.2, y, z + 5.2), (x + 0.2, y + 0.2, z + 6.5)],
                 [(0, 1, 2), (0, 3, 1), (1, 3, 2), (0, 2, 3)], colour)

    def bunting(self, f, a, b, z, count=12):
        a, b = Vector((a, -1.2, z)), Vector((b, -1.2, z))
        colours = tints("C0453C", "E5A83A", "3E72B8", "4E9460")
        for i in range(count):
            p = a.lerp(b, (i + 0.5) / count) - Vector((0, 0, math.sin(PI * (i + 0.5) / count) * 1.6))
            self.add(self.props, f, [p + Vector((-0.8, 0, 0)), p + Vector((0.8, 0, 0)), p + Vector((0, 0, -2.0)), p + Vector((0, 0.25, -0.5))],
                     [(0, 1, 2), (0, 3, 1), (1, 3, 2), (0, 2, 3)], colours[i % 4])
        self.beam(f, (a.x, a.y, z), (b.x, b.y, z - 0.1), 0.15, 0.15, OAK, g=self.props)

    def ivy(self, f, x, z, spread, tall, count=40):
        for _ in range(count):
            p = f @ Vector((x + rng.uniform(-spread, spread) * (1 - rng.random() * 0.5), -0.55, z + rng.uniform(0, tall)))
            self.props.blob(p, rng.uniform(0.5, 1.0), rng.choice(LEAF), 0.8)

    def gallery(self, m, x0, x1, y, z, depth=8.0, colours=TERRA, posts=False):
        """A covered timber walkway running along X, floor at z."""
        cx, length = (x0 + x1) / 2, x1 - x0
        self.box(self.body, m, (cx, y, z - 0.5), (length, depth, 1.0), OAK2)
        self.solid(m, (cx, y, z - 0.5), (length, depth, 1.0))
        count = max(2, round(length / 5))
        for s in (-1, 1):
            edge = y + s * (depth / 2 - 0.3)
            for i in range(count + 1):
                x = x0 + i * length / count
                self.box(self.body, m, (x, edge, z + 4.2), (0.7, 0.7, 8.4), OAK)
            for i in range(count):
                xa, xb = x0 + i * length / count, x0 + (i + 1) * length / count
                self.beam(m, (xa, edge, z + 0.2), (xb, edge, z + 2.9), 0.4, 0.4, OAK2)
                self.beam(m, (xb, edge, z + 0.2), (xa, edge, z + 2.9), 0.4, 0.4, OAK2)
            self.box(self.body, m, (cx, edge, z + 3.1), (length, 0.55, 0.55), OAK)
            self.solid(m, (cx, edge, z + 1.6), (length, 0.5, 3.2))
            self.box(self.body, m, (cx, edge, z - 1.3), (length, 0.9, 0.9), OAK)
        self.gable(m, cx, y, z + 8.4, length, depth, 4.6, colours, 1.3, 0.5, None, 2.2, True)
        if posts:
            for x in (x0 + 1, x1 - 1):
                for s in (-1, 1):
                    self.box(self.body, m, (x, y + s * (depth / 2 - 0.6), (z - 1) / 2 - 2), (1.1, 1.1, z + 3), OAK)
                    self.solid(m, (x, y + s * (depth / 2 - 0.6), (z - 1) / 2), (1.1, 1.1, z))

    def outer_stair(self, m, x, y0, y1, top, wide=6.0):
        """Stone steps climbing from (x, y0) up to height top at y1."""
        steps = max(6, round(top / 1.1))
        for i in range(steps):
            z = top * (i + 1) / steps
            y = y0 + (y1 - y0) * (i + 0.5) / steps
            d = abs(y1 - y0) / steps
            self.box(self.stonework, m, (x, y, z / 2 - 1), (wide, d + 0.05, z + 2), rng.choice(STONES))
            self.solid(m, (x, y, z / 2), (wide, d, z))
            if i % 2 == 0:
                self.box(self.body, m, (x + wide / 2 - 0.3, y, z + 1.6), (0.45, 0.45, 3.4), OAK)
        self.beam(m, (x + wide / 2 - 0.3, y0, 3.6), (x + wide / 2 - 0.3, y1, top + 3.3), 0.6, 0.6, OAK, (1, 0, 0))


CITYSET = {"cityhalls": "HALLS", "cityhomes": "HOMES", "citygreat": "GREAT"}.get(__name__)
if not globals().get("LIB"):
    ASSETS = []
    if CITYSET in (None, "HALLS"):
        exec(open(ART + r"\city_halls.py").read())
        ASSETS += HALLS
    if CITYSET in (None, "HOMES"):
        exec(open(ART + r"\city_homes.py").read())
        ASSETS += HOMES
    if CITYSET in (None, "GREAT"):
        exec(open(ART + r"\city_castle.py").read())
        exec(open(ART + r"\city_great.py").read())
        ASSETS += GREAT
    SOLIDS = publish(ASSETS, 320)
