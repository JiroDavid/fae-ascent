"""Homeland building kits: many parametric buildings and landmarks per hub, one mesh (+ glow mesh) each, with collision boxes.

blender.exe -b --factory-startup --python art/hubkit.py -- forge|elder|moon
writes out/Hub_<hub>.fbx, out/hub_<hub>_sheet.png and src/server/Map/HubKit<Hub>.luau (mesh centres and colliders).
Piece origin: bottom centre, front is -Y. Luau data is already in Roblox local space (-x, z, y).
"""
import math
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out"
sys.path.insert(0, ART)
import kit_bake

HUB = sys.argv[sys.argv.index("--") + 1]
rng = random.Random({"forge": 11, "elder": 23, "moon": 37}[HUB])

PAL = {
    "forge": dict(base="5A463E", wall="3B3338", wall2="4A3F42", upper="503A30", trim="2A1F1A", roof="2B2730", roof2="4A2E26", glow="FF6A1F", accent="6A4A2A"),
    "elder": dict(base="8A8272", wall="D8CBA6", wall2="C6B58C", upper="B89A68", trim="7A5C38", roof="3F8A4E", roof2="2F7260", glow="FFD36A", accent="C9A24A"),
    "moon": dict(base="8E88A8", wall="C3BBDD", wall2="A89FCB", upper="D6D0EA", trim="B8C0D0", roof="34307A", roof2="4A3A8C", glow="62E6FF", accent="B48CFF"),
}[HUB]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = "NONE"
MATS = {}


def srgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def mat(role):
    h = PAL[role]
    kind = "wood" if role in ("trim",) else "plain"
    key = kind + "_" + h
    if key not in MATS:
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        n.inputs["Base Color"].default_value = (*lin(srgb(h)), 1)
        n.inputs["Roughness"].default_value = 0.9
        MATS[key] = m
    return MATS[key]


class Build:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.glow = bmesh.new()
        self.mats = []
        self.cols = []

    def slot(self, role):
        m = mat(role)
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _merge(self, target, t, mi):
        for f in t.faces:
            f.material_index = mi
            f.smooth = False
        me = bpy.data.meshes.new("t")
        t.to_mesh(me)
        t.free()
        target.from_mesh(me)
        bpy.data.meshes.remove(me)

    def box(self, c, s, role, yaw=0.0, bevel=0.0, solid=False, glow=False, jitter=0.0, tilt=0.0):
        """c centre, s size. tilt rotates about local X after yaw is removed (roof slopes)."""
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1.0)
        rot = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(tilt, 4, "X")
        for v in t.verts:
            p = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
            if jitter:
                p += Vector((rng.uniform(-jitter, jitter), rng.uniform(-jitter, jitter), rng.uniform(-jitter, jitter)))
            v.co = rot @ p + Vector(c)
        if bevel:
            bmesh.ops.bevel(t, geom=list(t.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
        self._merge(self.glow if glow else self.bm, t, 0 if glow else self.slot(role))
        if solid:
            self.cols.append((c, s, yaw))

    def cyl(self, c, r, h, role, sides=10, r2=None, glow=False, solid=False, yaw=0.0):
        """c is the bottom centre."""
        t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=True, segments=sides, radius1=r, radius2=r if r2 is None else r2, depth=h)
        bmesh.ops.transform(t, matrix=Matrix.Translation(Vector(c) + Vector((0, 0, h / 2))) @ Matrix.Rotation(yaw, 4, "Z"), verts=t.verts)
        self._merge(self.glow if glow else self.bm, t, 0 if glow else self.slot(role))
        if solid:
            for k in range(3):
                self.cols.append(((c[0], c[1], c[2] + h / 2), (r * 1.84, r * 0.77, h), k * math.pi / 3))

    def blob(self, c, r, role, squash=0.7):
        t = bmesh.new()
        bmesh.ops.create_icosphere(t, subdivisions=2, radius=1.0)
        for v in t.verts:
            k = r * rng.uniform(0.82, 1.12)
            v.co = Vector((v.co.x * k, v.co.y * k, v.co.z * k * squash)) + Vector(c)
        self._merge(self.bm, t, self.slot(role))

    def beam(self, a, b, w, role):
        a, b = Vector(a), Vector(b)
        d = b - a
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1.0)
        q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        for v in t.verts:
            v.co = q @ Vector((v.co.x * w, v.co.y * w, v.co.z * d.length)) + (a + b) / 2
        self._merge(self.bm, t, self.slot(role))

    # ---- shared details
    def window(self, x, y, z, w=3.0, h=4.6, side="front"):
        if side in ("front", "back"):
            s = -1 if side == "front" else 1
            self.box((x, y + s * 0.12, z), (w, 0.2, h), None, glow=True)
            for dz in (-h / 2 - 0.3, h / 2 + 0.3):
                self.box((x, y + s * 0.3, z + dz), (w + 1.2, 0.7, 0.6), "trim")
            for dx in (-w / 2 - 0.3, 0, w / 2 + 0.3):
                self.box((x + dx, y + s * 0.3, z), (0.45 if dx == 0 else 0.6, 0.5, h), "trim")
        else:
            s = -1 if side == "left" else 1
            self.box((x + s * 0.12, y, z), (0.2, w, h), None, glow=True)
            for dz in (-h / 2 - 0.3, h / 2 + 0.3):
                self.box((x + s * 0.3, y, z + dz), (0.7, w + 1.2, 0.6), "trim")
            for dy in (-w / 2 - 0.3, 0, w / 2 + 0.3):
                self.box((x + s * 0.3, y + dy, z), (0.5, 0.45 if dy == 0 else 0.6, h), "trim")

    def door(self, x, y, w=6.0, h=10.0):
        self.box((x, y - 0.25, h / 2), (w, 0.5, h), "trim", bevel=0.1)
        for dx in (-w / 2 - 0.6, w / 2 + 0.6):
            self.box((x + dx, y - 0.5, h / 2 + 0.3), (1.2, 1.2, h + 0.6), "base", bevel=0.2)
        self.box((x, y - 0.5, h + 1.1), (w + 3.4, 1.4, 1.4), "base", bevel=0.2)
        for dx in (-w / 4, w / 4):
            self.box((x + dx, y - 0.55, h * 0.45), (0.25, 0.15, h * 0.7), "accent")

    def roof_gable(self, cx, cy, z, w, d, rise, role, over=1.6, step_gable=False, flare=False):
        """ridge runs along X."""
        half = d / 2 + over
        length = math.hypot(half, rise)
        ang = math.atan2(rise, half)
        for s in (-1, 1):
            self.box((cx, cy + s * half / 2, z + rise / 2), (w + over * 2, length, 0.8), role, tilt=-s * ang)
            for k in range(1, 6):
                f = k / 6
                self.box((cx, cy + s * half * (1 - f), z + rise * f + 0.5), (w + over * 2 + 0.3, 0.45, 0.35), "trim" if HUB != "moon" else "roof2", tilt=-s * ang)
            if flare:
                self.box((cx, cy + s * (half + 0.9), z + 0.35), (w + over * 2 + 1.2, 2.4, 0.6), role, tilt=s * 0.28)
        self.box((cx, cy, z + rise + 0.45), (w + over * 2 + 0.8, 1.1, 0.9), "accent", bevel=0.2)
        for s in (-1, 1):
            n = 6
            for k in range(n):
                f = k / n
                width = d * (1 - f) * (1.0 if not step_gable else 1.08)
                extra = 1.0 if step_gable else 0.0
                self.box((cx + s * (w / 2 - 0.5), cy, z + rise * (f + 0.5 / n) + extra * 0.5), (1.1, max(width, 1.0), rise / n + extra), "wall2", bevel=0.12 if step_gable else 0.0)
        for k in range(3):
            f = k / 3
            self.cols.append(((cx, cy, z + rise * (f + 1 / 6)), (w + over, d * (1 - f) * 0.9 + 1.5, rise / 3), 0.0))

    def roof_cone(self, cx, cy, z, r, h, role, sides=8):
        self.cyl((cx, cy, z), r, 1.0, "trim", sides)
        self.cyl((cx, cy, z + 1), r * 1.08, h * 0.35, role, sides, r2=r * 0.62)
        self.cyl((cx, cy, z + 1 + h * 0.35), r * 0.66, h * 0.65, role, sides, r2=0.15)
        self.cyl((cx, cy, z + h + 0.6), 0.3, 4, "accent", 6)
        self.blob((cx, cy, z + h + 4.8), 0.9, "accent", 1.0)
        for k in range(2):
            rr = r * (0.95 - k * 0.45)
            self.cols.append(((cx, cy, z + h * (0.2 + k * 0.4)), (rr * 1.5, rr * 1.5, h * 0.4), 0.0))


def house(name, w, d, floors, rise, fh=13.0, jetty=1.4, tower=0, chimney=1, porch=False, shed=0, dormers=0):
    b = Build(name)
    b.box((0, 0, 1.0), (w + 2.4, d + 2.4, 2.0), "base", bevel=0.35, solid=True)
    z = 2.0
    cw, cd = w, d
    for f in range(floors):
        if f:
            cw += jetty
            cd += jetty
            b.box((0, 0, z + 0.35), (cw + 0.9, cd + 0.9, 0.9), "trim", bevel=0.12)
            for k in range(int(cw // 7) + 1):
                x = -cw / 2 + 1 + k * (cw - 2) / max(1, int(cw // 7))
                b.box((x, -cd / 2 + 0.4, z - 0.6), (0.9, 1.6, 1.4), "trim")
        role = "wall" if f == 0 else "upper"
        b.box((0, 0, z + fh / 2), (cw, cd, fh), role, bevel=0.3 if f == 0 else 0.15, solid=True)
        if f == 0:
            for k in range(int(cw * 2)):
                side = rng.choice((-1, 1))
                b.box((rng.uniform(-cw / 2 + 1.5, cw / 2 - 1.5), side * (cd / 2 + 0.05), rng.uniform(z + 0.8, z + fh - 1)), (rng.uniform(1.6, 3.0), 0.35, rng.uniform(0.8, 1.4)), "wall2", bevel=0.1) if k % 3 == 0 else None
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.box((sx * (cw / 2), sy * (cd / 2), z + fh / 2), (1.5, 1.5, fh), "trim" if f else "base", bevel=0.2)
        n = max(1, int((cw - 4) // 8))
        for k in range(n):
            x = (k - (n - 1) / 2) * (cw / n)
            if not (f == 0 and abs(x) < 6):
                b.window(x, -cd / 2, z + fh * 0.52)
            b.window(x, cd / 2, z + fh * 0.52, side="back")
        m = max(1, int((cd - 4) // 9))
        for k in range(m):
            y = (k - (m - 1) / 2) * (cd / m)
            b.window(-cw / 2, y, z + fh * 0.52, side="left")
            b.window(cw / 2, y, z + fh * 0.52, side="right")
        if f and HUB == "forge":
            for k in range(n + 1):
                x = -cw / 2 + k * cw / n
                b.box((x, -cd / 2 - 0.15, z + fh / 2), (0.7, 0.4, fh), "trim")
        z += fh
    b.door(0, -d / 2)
    b.box((0, -d / 2 - 2.6, 0.5), (10, 3.2, 1.0), "base", bevel=0.2, solid=True)
    b.roof_gable(0, 0, z, cw, cd, rise, "roof" if rng.random() < 0.65 else "roof2", step_gable=HUB == "forge" and rng.random() < 0.6, flare=HUB != "forge")
    for k in range(chimney):
        x = (cw / 2 - 3.5) * (1 if k == 0 else -1)
        b.box((x, cd * 0.18, z + rise * 0.75), (3.4, 3.4, rise * 1.3), "base", bevel=0.25, solid=True)
        b.box((x, cd * 0.18, z + rise * 1.4 + 0.5), (4.4, 4.4, 1.0), "trim", bevel=0.2)
        b.box((x, cd * 0.18, z + rise * 1.4 + 1.2), (2.6, 2.6, 0.5), None, glow=True)
    for k in range(dormers):
        x = (k - (dormers - 1) / 2) * 10
        yy, zz = -cd / 4 - 1, z + rise * 0.42
        b.box((x, yy, zz), (5, 5, 5), "upper", bevel=0.15)
        b.window(x, yy - 2.5, zz, 2.4, 2.8)
        b.roof_cone(x, yy, zz + 2.5, 3.8, 5, "roof2", 4)
    if tower:
        r = tower
        tx, ty = cw / 2 + r * 0.55, -cd / 2 + r * 0.4
        th = z + rise * 0.7
        b.cyl((tx, ty, 0), r + 0.8, 2.4, "base", 8)
        b.cyl((tx, ty, 2), r, th, "wall", 8, solid=True)
        for k in range(int(th // 11)):
            b.cyl((tx, ty, 10 + k * 11), r + 0.45, 0.9, "trim", 8)
            b.window(tx, ty - r * 0.93, 8 + k * 11, 2.0, 3.6)
        b.roof_cone(tx, ty, th + 2, r + 1.2, r * 2.4, "roof")
    if porch:
        b.box((0, -d / 2 - 3.2, 11.8), (w * 0.62, 6.4, 0.7), "roof2", tilt=0.2)
        for x in (-w * 0.29, w * 0.29):
            b.box((x, -d / 2 - 5.6, 5.4), (1.0, 1.0, 10.8), "trim", bevel=0.12, solid=True)
            b.box((x, -d / 2 - 5.6, 9.0), (1.4, 1.4, 1.8), None, glow=True)
    if shed:
        sx = -cw / 2 - shed / 2
        for x in (sx - shed / 2 + 0.6,):
            for y in (-d / 2 + 0.6, d / 2 - 0.6):
                b.box((x, y, 5.0), (1.1, 1.1, 10.0), "trim", bevel=0.12, solid=True)
        b.box((sx, 0, 10.6), (shed + 1.5, d + 1.5, 0.8), "roof2", solid=True)
        b.box((sx, d * 0.2, 1.8), (shed * 0.55, 4.0, 3.6), "base", bevel=0.3, solid=True)
        b.box((sx, d * 0.2, 3.8), (shed * 0.4, 2.8, 0.5), None, glow=True)
    return b


def tower(name, r, h, rings, crown="cone"):
    b = Build(name)
    b.cyl((0, 0, 0), r + 2.0, 3.0, "base", 8)
    b.cyl((0, 0, 3), r, h, "wall", 8, r2=r * 0.86, solid=True)
    for k in range(rings):
        z = 3 + (k + 1) * h / (rings + 1)
        rr = r * (1 - 0.14 * (z - 3) / h)
        b.cyl((0, 0, z), rr + 1.1, 1.4, "trim", 8)
        for a in range(4):
            ang = a * math.pi / 2 + (k % 2) * math.pi / 4
            b.box((math.sin(ang) * rr * 0.95, -math.cos(ang) * rr * 0.95, z - 5), (2.4, 0.8, 4.4), None, yaw=ang, glow=True)
            b.box((math.sin(ang) * rr, -math.cos(ang) * rr, z - 2.4), (3.6, 1.2, 0.7), "accent", yaw=ang)
    b.door(0, -r * 0.93)
    top = 3 + h
    b.cyl((0, 0, top), r * 1.12, 2.2, "base", 8, solid=True)
    if crown == "cone":
        b.roof_cone(0, 0, top + 2.2, r * 1.15, r * 2.6, "roof")
    elif crown == "furnace":
        for a in range(8):
            ang = a * math.pi / 4
            b.box((math.sin(ang) * r, -math.cos(ang) * r, top + 4.4), (2.6, 2.0, 4.4), "wall2", yaw=ang, bevel=0.3)
        b.cyl((0, 0, top + 2.2), r * 0.72, 1.2, None, 8, glow=True)
    else:
        b.cyl((0, 0, top + 2.2), r * 0.9, r * 0.7, "roof", 8, r2=r * 0.75)
        b.cyl((0, 0, top + 2.2 + r * 0.7), r * 0.76, r * 0.6, "roof", 8, r2=r * 0.3)
        b.cyl((0, 0, top + 2.2 + r * 1.3), r * 0.3, r * 0.3, "roof2", 8, r2=0.2)
        b.box((0, 0, top + r * 1.95 + 2), (0.6, 0.6, r * 0.8), "accent")
        b.blob((0, 0, top + r * 2.4 + 2), 1.8, "accent", 1.0)
    return b


def great_hall(name, w=120.0, d=72.0, h=52.0):
    """A colonnaded giant: stepped base, tall nave, side towers, huge door."""
    b = Build(name)
    for k in range(4):
        b.box((0, -2 * (3 - k), 1.2 + k * 2.4), (w + 24 - k * 6, d + 24 - k * 6, 2.4), "base", bevel=0.4, solid=True)
    z = 9.6
    b.box((0, 4, z + h / 2), (w, d - 8, h), "wall", bevel=0.8, solid=True)
    for k in range(8):
        x = -w / 2 + 7 + k * (w - 14) / 7
        if abs(x) > 14:
            b.cyl((x, -d / 2 - 1, z), 3.6, 3.0, "base", 8)
            b.cyl((x, -d / 2 - 1, z + 3), 2.6, h - 10, "wall2", 8, solid=True)
            b.box((x, -d / 2 - 1, z + h - 5), (8, 8, 3.4), "accent", bevel=0.5)
            b.window(x, -d / 2 + 8, z + h * 0.55, 4.4, 16)
    b.box((0, -d / 2 + 1, z + h - 1), (w + 6, 14, 5), "trim", bevel=0.5)
    b.box((0, -d / 2 + 7.4, z + 17), (22, 1.4, 34), "trim", bevel=0.3)
    b.box((0, -d / 2 + 6.6, z + 17), (1.2, 0.6, 34), None, glow=True)
    for x in (-13.5, 13.5):
        b.box((x, -d / 2 + 4, z + 19), (5, 8, 38), "base", bevel=0.6, solid=True)
        b.box((x, -d / 2 - 0.3, z + 22), (1.6, 0.6, 14), None, glow=True)
    b.box((0, -d / 2 + 4, z + 40), (34, 9, 5), "base", bevel=0.8)
    for x in [-w / 2 + 10 + k * (w - 20) / 5 for k in range(6)]:
        b.window(x, d / 2, z + h * 0.5, 5, 20, side="back")
    for s in (-1, 1):
        for y in (-14, 6, 24):
            b.window(s * w / 2, y, z + h * 0.5, 5, 20, side="left" if s < 0 else "right")
    b.roof_gable(0, 4, z + h, w, d - 8, 34, "roof", over=4, step_gable=HUB == "forge", flare=HUB != "forge")
    for s in (-1, 1):
        for y in (-d / 2 + 6, d / 2 - 2):
            x = s * (w / 2 + 3)
            b.cyl((x, y, 2), 9, h + 26, "wall2", 8, solid=True)
            for k in range(1, 5):
                b.cyl((x, y, k * 17), 10, 1.6, "trim", 8)
                b.window(x, y - 8.4, k * 17 - 7, 2.6, 6)
            b.roof_cone(x, y, h + 28, 11, 28, "roof2")
    return b


def gate(name, span=60.0, h=62.0):
    """A monumental gate with a clear opening `span` wide."""
    b = Build(name)
    for s in (-1, 1):
        x = s * (span / 2 + 13)
        b.box((x, 0, 3), (30, 30, 6), "base", bevel=0.8, solid=True)
        b.box((x, 0, 6 + h / 2), (24, 24, h), "wall", bevel=1.0, solid=True)
        for k in range(1, 4):
            b.box((x, 0, 6 + k * h / 4), (26, 26, 2.0), "trim", bevel=0.4)
            b.window(x, -12, k * h / 4 - 4, 3.4, 8)
            b.window(x, 12, k * h / 4 - 4, 3.4, 8, side="back")
        for dx in (-9, 0, 9):
            for dy in (-10.5, 10.5):
                b.box((x + dx, dy, h + 10), (5, 4, 8), "wall2", bevel=0.5)
        b.roof_cone(x, 0, h + 6, 10, 30, "roof")
        b.box((s * (span / 2 + 0.9), -12.6, 6 + h * 0.3), (1.0, 0.8, h * 0.4), None, glow=True)
    b.box((0, 0, h + 1), (span + 6, 16, 10), "wall2", bevel=0.8, solid=True)
    b.box((0, 0, h + 7.4), (span + 8, 19, 2.8), "trim", bevel=0.5)
    for k in range(-3, 4):
        b.box((k * span / 8, 0, h + 12), (4.4, 6, 6), "base", bevel=0.6)
    for s in (-1, 1):
        for k in range(4):
            b.box((s * (span / 2 - 3 - k * 4), 0, h - 5 - (3 - k) * 3.0 + 4), (5, 14, 5), "wall2", bevel=0.5)
    b.cyl((0, -8.6, h - 2), 4, 1.0, "accent", 10)
    b.box((0, -9.6, h - 1), (2.4, 1.0, 2.4), None, glow=True)
    return b


def bridge(name, length=80.0, width=22.0):
    b = Build(name)
    n = 16
    for k in range(n):
        x0 = -length / 2 + k * length / n
        xm = x0 + length / n / 2
        rise = 6.0 * (1 - (2 * xm / length) ** 2)
        b.box((0, xm, rise + 0.5), (width, length / n + 0.15, 1.6), "base", bevel=0.2, solid=True)
        for s in (-1, 1):
            b.box((s * (width / 2 - 0.6), xm, rise + 3.0), (1.2, length / n + 0.1, 0.9), "wall2", solid=True)
            b.box((s * (width / 2 - 0.6), x0 + 0.5, rise + 2.0), (1.4, 1.0, 3.0), "trim", solid=True)
        if abs(xm) > length * 0.22:
            b.box((0, xm, rise - 3.5), (width - 3, length / n, 6.5), "wall", bevel=0.2)
    for s in (-1, 1):
        for x in (-width / 2 + 0.6, width / 2 - 0.6):
            b.box((x, s * length / 2, 5.0), (2.2, 2.2, 9), "base", bevel=0.3, solid=True)
            b.box((x, s * length / 2, 10.6), (1.6, 1.6, 2.0), None, glow=True)
    return b


def world_tree(name, r=34.0, h=300.0, turns=3.4):
    """Colossal trunk with a walkable spiral stair and three ring platforms. Collision: trunk, every step, every platform."""
    b = Build(name)
    for k in range(9):
        a = k * math.tau / 9 + rng.uniform(-0.2, 0.2)
        reach = r * rng.uniform(1.9, 2.6)
        b.beam((math.cos(a) * r * 0.55, math.sin(a) * r * 0.55, 34), (math.cos(a) * reach, math.sin(a) * reach, -6), r * 0.34, "trim")
    seg = 6
    for k in range(seg):
        z = k * h / seg
        r0 = r * (1 - 0.45 * k / seg)
        r1 = r * (1 - 0.45 * (k + 1) / seg)
        b.cyl((0, 0, z), r0, h / seg + 0.5, "trim" if k % 2 else "accent" if False else "trim", 14, r2=r1)
        for q in range(4):
            b.cols.append(((0, 0, z + h / seg / 2), ((r0 + r1) * 0.95, (r0 + r1) * 0.26, h / seg), q * math.pi / 4))
    steps = 330
    top = h * 0.82
    for i in range(steps):
        f = i / steps
        z = 2 + f * top
        rr = r * (1 - 0.45 * min(1, z / h))
        a = f * turns * math.tau - math.pi / 2
        mid = rr + 7.0
        c = (math.cos(a) * mid, math.sin(a) * mid, z)
        width = max(5.6, mid * turns * math.tau / steps + 1.6)
        b.box(c, (16.0, width, 1.2), "upper", yaw=a, solid=True)
        if i % 5 == 0:
            post = (math.cos(a) * (rr + 14.6), math.sin(a) * (rr + 14.6), z + 2.6)
            b.box(post, (0.8, 0.8, 4.6), "trim", yaw=a)
        if i % 20 == 0:
            post = (math.cos(a) * (rr + 14.6), math.sin(a) * (rr + 14.6), z + 5.6)
            b.box(post, (1.8, 1.8, 1.8), None, yaw=a, glow=True)
    for f in (0.33, 0.66, 1.0):
        z = 2 + f * top
        rr = r * (1 - 0.45 * min(1, z / h))
        a_end = f * turns * math.tau - math.pi / 2
        for k in range(20):
            a = k * math.tau / 20
            behind = (a_end - a) % math.tau
            if f < 1.0 and 0.2 < behind < 1.5:
                continue
            mid = rr + 24
            b.box((math.cos(a) * mid, math.sin(a) * mid, z), (20, mid * math.tau / 20 + 1.0, 1.6), "upper", yaw=a, solid=True)
            b.box((math.cos(a) * (mid + 9.6), math.sin(a) * (mid + 9.6), z + 3.2), (0.8, mid * math.tau / 20, 0.8), "accent", yaw=a, solid=True)
            if k % 4 == 0:
                b.beam((math.cos(a) * rr * 0.8, math.sin(a) * rr * 0.8, z - 22), (math.cos(a) * (mid + 4), math.sin(a) * (mid + 4), z - 1), 3.2, "trim")
    for k in range(11):
        a = k * math.tau / 11
        z = h * rng.uniform(0.78, 0.98)
        reach = r * rng.uniform(2.4, 3.6)
        end = (math.cos(a) * reach, math.sin(a) * reach, z + rng.uniform(22, 55))
        b.beam((math.cos(a) * r * 0.3, math.sin(a) * r * 0.3, z), end, 7.0, "trim")
        b.blob(end, rng.uniform(34, 50), "roof" if k % 2 else "roof2", 0.55)
    b.blob((0, 0, h + 34), 74, "roof", 0.62)
    for k in range(60):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(r * 1.4, r * 3.4)
        b.box((math.cos(a) * d, math.sin(a) * d, h * rng.uniform(0.86, 1.0)), (1.4, 1.4, 2.2), None, glow=True)
    return b


def variants():
    out = [
        house("Cottage", 24, 20, 1, 13, chimney=1, porch=True),
        house("LongHall", 46, 24, 1, 16, chimney=2, dormers=3),
        house("Townhouse", 24, 22, 2, 15, dormers=1),
        house("TallHouse", 22, 20, 3, 18),
        house("Workshop", 28, 24, 1, 13, shed=18, chimney=1),
        house("Manor", 40, 28, 2, 18, tower=8, chimney=2, porch=True),
        house("Guild", 36, 30, 3, 20, chimney=2, dormers=2, porch=True),
        house("Corner", 26, 26, 2, 14, tower=7),
        house("Terrace", 52, 20, 2, 12, chimney=2),
        house("Inn", 38, 26, 2, 17, porch=True, dormers=3),
        tower("WatchTower", 10, 62, 4, "cone"),
        tower("BeaconTower", 13, 90, 6, {"forge": "furnace", "elder": "cone", "moon": "dome"}[HUB]),
        tower("Keep", 19, 74, 4, {"forge": "furnace", "elder": "dome", "moon": "dome"}[HUB]),
        great_hall("GreatHall"),
        gate("GreatGate"),
        bridge("Bridge"),
    ]
    if HUB == "elder":
        out.append(world_tree("WorldTree"))
    if HUB == "moon":
        out.append(tower("Academy", 46, 150, 8, "dome"))
    return out


def finish(build):
    me = bpy.data.meshes.new(build.name)
    bmesh.ops.triangulate(build.bm, faces=list(build.bm.faces))
    build.bm.to_mesh(me)
    for m in build.mats:
        me.materials.append(m)
    ob = bpy.data.objects.new("Hub_" + HUB + "_" + build.name, me)
    bpy.context.scene.collection.objects.link(ob)
    out = [ob]
    if build.glow.faces:
        gm = bpy.data.meshes.new(build.name + "_Glow")
        bmesh.ops.triangulate(build.glow, faces=list(build.glow.faces))
        build.glow.to_mesh(gm)
        m = bpy.data.materials.new("glow_" + build.name)
        m.use_nodes = True
        n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        n.inputs["Base Color"].default_value = (*lin(srgb(PAL["glow"])), 1)
        gm.materials.append(m)
        g = bpy.data.objects.new("Hub_" + HUB + "_" + build.name + "_Glow", gm)
        bpy.context.scene.collection.objects.link(g)
        out.append(g)
    return out


def centre_of(ob):
    pts = [Vector(c) for c in ob.data.vertices and [v.co for v in ob.data.vertices]]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return (lo + hi) / 2, hi - lo


def rbx(v):
    return f"Vector3.new({-v[0]:.3f}, {v[2]:.3f}, {v[1]:.3f})"


rows = []
objects = []
for build in variants():
    obs = finish(build)
    body = obs[0]
    tris = len(body.data.polygons)
    parts = []
    for ob in obs:
        c, size = centre_of(ob)
        ob.data.transform(Matrix.Translation(-c))
        ob.location = c
        parts.append((ob.name, c, size))
    objects.append((body, obs))
    cols = "".join(f"\n\t\t\t{{ {rbx(cc)}, Vector3.new({s[0]:.3f}, {s[2]:.3f}, {s[1]:.3f}), {yaw:.4f} }}," for cc, s, yaw in build.cols)
    meshes = "".join(f"\n\t\t\t{{ \"{n}\", {rbx(c)} }}," for n, c, s in parts)
    _, size = centre_of(body)
    rows.append(f"\t{build.name} = {{\n\t\tfoot = Vector3.new({size.x:.1f}, {size.z:.1f}, {size.y:.1f}),\n\t\tmeshes = {{{meshes}\n\t\t}},\n\t\tcolliders = {{{cols}\n\t\t}},\n\t}},")
    print("BUILT", build.name, "tris", tris, "size", [round(v) for v in size])

for body, _ in objects:
    bpy.context.view_layer.objects.active = body
    keep = body.location.copy()
    kit_bake.bake(body, OUT + "\\hub_" + body.name + ".png", res=512, samples=12)
    body.location = keep
    print("BAKED", body.name)

with open(ART + r"\..\src\server\Map\HubKit" + HUB.title() + ".luau", "w", newline="\n") as f:
    f.write("--!strict\n-- generated by art/hubkit.py: mesh centres and collision boxes (position, size, yaw) from each building's ground point\nreturn {\n" + "\n".join(rows) + "\n}\n")

bpy.ops.object.select_all(action="DESELECT")
for o in bpy.data.objects:
    o.select_set(o.type == "MESH")
bpy.ops.export_scene.fbx(filepath=OUT + "\\Hub_" + HUB + ".fbx", use_selection=True, object_types={"MESH"},
                         global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                         axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True,
                         mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False,
                         bake_anim=False, path_mode="COPY", embed_textures=True)

# contact sheet
s = bpy.context.scene
x = 0.0
row_y = 0.0
for i, (body, obs) in enumerate(objects):
    if i % 6 == 0:
        x, row_y = 0.0, i // 6 * 170.0
    w = max(body.dimensions.x, 30)
    for o in obs:
        o.location += Vector((x + w / 2, row_y, 0))
    x += w + 16
try:
    s.render.engine = "BLENDER_EEVEE"
except TypeError:
    s.render.engine = "BLENDER_EEVEE_NEXT"
s.render.resolution_x, s.render.resolution_y = 1800, 1100
s.view_settings.view_transform = "Standard"
wd = bpy.data.worlds.new("w")
wd.use_nodes = True
wd.node_tree.nodes["Background"].inputs[0].default_value = (0.3, 0.34, 0.45, 1)
s.world = wd
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
s.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.ortho_scale = 620 if HUB != "elder" else 900
cam.data.clip_end = 6000
s.collection.objects.link(cam)
s.camera = cam
tgt = Vector((250, 180, 40))
cam.location = tgt + Vector((-250, -900, 560))
cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
s.render.filepath = OUT + "\\hub_" + HUB + "_sheet.png"
bpy.ops.render.render(write_still=True)
print("DONE")
