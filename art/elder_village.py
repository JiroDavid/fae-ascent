"""Elderwood village: three buildings in the elven palette (pale oak, cream plaster, leaf-green curved roofs, gold trim,
warm gold-green glow). Run one at a time:
  blender.exe -b --factory-startup --python art/elder_village.py -- apothecary|teahouse|lodge
Each writes out/elder_<name>_raw.blend and renders; bake and export with art/forge_export.py (generic).
Origin: bottom centre of the main building, front is -Y.
"""
import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import forge_smithy as fs
from forge_foundry import Piece2
from forge_smithy import OUT, mat, tilt_x, tilt_y

fs.rng.seed(8841)
OAK, BARK, CREAM, PALE, LEAF, LEAF2, GOLD, GLOWC = "9A7A50", "4E3C2C", "E4DABE", "8E8C7C", "4F7D3B", "3F6A31", "D4A94A", "F4E27A"
M_OAK, M_BARK, M_CREAM, M_PALE = mat("wood", OAK), mat("wood", BARK), mat("plain", CREAM), mat("plain", PALE)
M_LEAF, M_LEAF2, M_GOLD, M_GLOW = mat("plain", LEAF), mat("plain", LEAF2), mat("metal", GOLD), mat("plain", GLOWC)
MATS = [M_OAK, M_BARK, M_CREAM, M_PALE, M_LEAF, M_LEAF2, M_GOLD]
OK, BK, CR, PL, LF, L2, GD = range(7)


class P3(Piece2):
    def disc(self, centre, r, h, mi, axis="Y", seg=14, chip=0.04, bevel=0.05):
        """A drum lying along Y (front-facing round window or wheel) or Z."""
        t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=h)
        rot = Matrix.Rotation(math.pi / 2, 3, "X") if axis == "Y" else Matrix.Identity(3)
        for v in t.verts:
            v.co = rot @ v.co + Vector(centre)
        if bevel:
            bmesh.ops.bevel(t, geom=list(t.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
        me = bpy.data.meshes.new("t")
        t.to_mesh(me)
        t.free()
        n0 = len(self.bm.faces)
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        self.bm.faces.ensure_lookup_table()
        for f in self.bm.faces[n0:]:
            f.material_index = mi

    def curve(self, u, umax, z0, rise, flare=2.0):
        return z0 + rise * (1 - u / umax) ** flare

    def gable_roof(self, cx, cy, z0, length, half, rise, mi, trim, over=1.6, segs=5, thick=0.9):
        """Curved (flared eave) gable roof, ridge along X. Returns the outline [(y, z)] of one side for gable walls."""
        umax = half + over
        pts = [(u, self.curve(u, umax, z0, rise)) for u in [umax * k / segs for k in range(segs + 1)]]
        for s in (-1, 1):
            for (u0, za), (u1, zb) in zip(pts, pts[1:]):
                ang = math.atan2(za - zb, u1 - u0)
                ln = math.hypot(u1 - u0, za - zb) + 0.5
                self.block((cx, cy + s * (u0 + u1) / 2, (za + zb) / 2), (length, ln, thick), mi, chip=0.05, cuts=1, rot=tilt_x(-s * ang), bevel=0.07)
        self.block((cx, cy, z0 + rise + 0.2), (length + 0.6, 1.0, 0.8), trim, chip=0.03, cuts=1, bevel=0.06)
        return pts

    def hip_roof(self, cx, cy, z0, half, rise, mi, trim, over=1.8, segs=4, thick=0.9):
        umax = half + over
        pts = [(u, self.curve(u, umax, z0, rise, 1.8)) for u in [umax * k / segs for k in range(segs + 1)]]
        for k in range(4):
            phi = k * math.pi / 2
            for (u0, za), (u1, zb) in zip(pts, pts[1:]):
                ang = math.atan2(za - zb, u1 - u0)
                ln = math.hypot(u1 - u0, za - zb) + 0.4
                um = (u0 + u1) / 2
                width = 2 * (umax - um) * 0.98 + 0.6
                off = Vector((0, um, 0))
                rz = Matrix.Rotation(phi, 3, "Z")
                ctr = rz @ off
                rot = Matrix.Rotation(phi, 4, "Z") @ tilt_x(-ang)
                self.block((cx + ctr.x, cy + ctr.y, (za + zb) / 2), (width, ln, thick), mi, chip=0.05, cuts=1, rot=rot, bevel=0.07)
        self.block((cx, cy, z0 + rise + 0.6), (1.4, 1.4, 1.4), trim, chip=0.02, cuts=1, bevel=0.07)
        self.block((cx, cy, z0 + rise + 2.2), (0.4, 0.4, 2.4), trim, chip=0.0, cuts=0, bevel=0.03)


def timber_wall(p, cx, cy, y_face, wlen, z0, z1, nstud, side=-1):
    """Studs and rails standing proud of a plastered face at y_face."""
    for k in range(nstud + 1):
        x = cx - wlen / 2 + wlen * k / nstud
        p.block((x, y_face + side * 0.22, (z0 + z1) / 2), (0.55, 0.4, z1 - z0), OK, chip=0.03, cuts=0, bevel=0.04)
    for z in (z0 + 0.3, (z0 + z1) / 2, z1 - 0.3):
        p.block((cx, y_face + side * 0.22, z), (wlen, 0.4, 0.5), OK, chip=0.03, cuts=2, bevel=0.04)


def build_apothecary():
    W, D = 18.0, 14.0
    p = P3("Elder_Apothecary_Body", MATS)
    p.block((0, 0, 0.8), (W + 1.4, D + 1.4, 1.6), PL, chip=0.08, cuts=2)
    p.block((0, 0, 1.6 + 3.5), (W, D, 7.0), CR, chip=0.06, cuts=2, bevel=0.08)
    p.block((0, 0, 8.6 + 0.3), (W + 0.8, D + 0.8, 0.8), OK, chip=0.03, cuts=2)                        # wall plate
    for sy, face in ((-1, -D / 2), (1, D / 2)):
        timber_wall(p, 0, 0, face, W, 1.6, 8.6, 6, side=sy)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((sx * (W / 2 + 0.1), sy * (D / 2 + 0.1), 5.0), (0.9, 0.9, 7.6), BK, chip=0.03, cuts=1)
    # door (right) and round window (left) on the front
    p.block((4.5, -D / 2 - 0.15, 4.4), (3.6, 0.5, 5.6), BK, chip=0.02, cuts=1, bevel=0.05)
    p.block((4.5, -D / 2 - 0.3, 3.9), (2.9, 0.4, 4.6), OK, chip=0.02, cuts=1, bevel=0.05)
    p.block((4.5, -D / 2 - 0.3, 6.9), (3.3, 0.5, 0.7), GD, chip=0.0, cuts=0, bevel=0.05)
    p.disc((-4.2, -D / 2 - 0.2, 5.4), 2.4, 0.6, GD, seg=16)
    p.disc((-4.2, -D / 2 - 0.35, 5.4), 1.9, 0.5, BK, seg=16)
    # porch roof over door
    for sx in (-1, 1):
        p.block((4.5 + sx * 2.6, -D / 2 - 2.6, 3.6), (0.7, 0.7, 7.2), OK, chip=0.03, cuts=1)
    p.block((4.5, -D / 2 - 2.6, 7.4), (6.4, 0.7, 0.7), OK, chip=0.03, cuts=1)
    p.block((4.5, -D / 2 - 1.2, 8.2), (7.4, 3.6, 0.6), LF, chip=0.04, cuts=1, rot=tilt_x(-0.28), bevel=0.06)
    # curved leaf roof
    pts = p.gable_roof(0, 0, 8.9, W + 2.4, D / 2, 5.2, LF, GD)
    outline = [(-pts[-1][0] + 0.9, pts[-1][1] - 0.4)] + [(-u + (0.9 if u == 0 else 0.0), z - 0.5) for u, z in reversed(pts)] + [(u, z - 0.5) for u, z in pts[1:]]
    # gable fills (cream) under the roof, both ends
    ring = [(-D / 2, 8.8), (D / 2, 8.8)] + [(u, z - 0.5) for u, z in reversed(pts) if u <= D / 2 + 0.01] + [(-u, z - 0.5) for u, z in pts[1:] if u <= D / 2 + 0.01]
    p.prism([(-D / 2, 8.8), (D / 2, 8.8), (0.0, 13.6)], -W / 2 + 0.3, W / 2 - 0.3, CR)
    # chimney
    p.block((-6.0, 2.5, 12.5), (2.6, 2.6, 10.0), PL, chip=0.08, cuts=2)
    p.block((-6.0, 2.5, 17.7), (3.2, 3.2, 0.7), PL, chip=0.05, cuts=1)
    return p.done()


def build_apothecary_glow():
    p = P3("Elder_Apothecary_Glow", [M_GLOW])
    p.disc((-4.2, -7.5, 5.4), 1.6, 0.3, 0)
    p.block((4.5, -9.0, 6.4), (0.5, 0.5, 0.8), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_herbs():
    p = P3("Elder_Apothecary_Herbs", MATS)
    for k in range(6):
        x = 2.2 + k * 0.9
        p.block((x, -D2 - 2.6, 6.6), (0.12, 0.12, 0.9), BK, chip=0.0, cuts=0, bevel=0.01)
        p.block((x, -D2 - 2.6, 5.6), (0.55, 0.45, 1.2), LF if k % 2 == 0 else L2, chip=0.04, cuts=1, bevel=0.05)
    return p.done()


D2 = 7.0


def build_cauldron():
    p = P3("Elder_Apothecary_Cauldron", MATS)
    cx, cy = -9.0, -10.5
    p.drum((cx, cy, 2.2), 2.4, 2.9, 2.6, BK, seg=12, chip=0.05, bevel=0.06)
    p.drum((cx, cy, 3.7), 3.0, 3.0, 0.4, GD, seg=12, chip=0.0, bevel=0.04)
    for k in range(3):
        a = k * math.tau / 3 + 0.5
        p.block((cx + math.cos(a) * 2.0, cy + math.sin(a) * 2.0, 0.7), (0.5, 0.5, 1.4), BK, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def build_planter():
    p = P3("Elder_Apothecary_Planter", MATS)
    for i, x in enumerate((-1.0, 8.5)):
        p.block((x, -D2 - 4.2, 0.9), (3.6, 1.6, 1.8), OK, chip=0.04, cuts=2, bevel=0.06)
        for k in range(5):
            p.block((x - 1.3 + k * 0.65, -D2 - 4.2 + ((k * 3) % 3 - 1) * 0.3, 2.2 + (k % 2) * 0.3), (0.6, 0.6, 1.2 + (k % 3) * 0.3), LF if k % 2 else L2, chip=0.05, cuts=1, bevel=0.05)
    return p.done()


def build_teahouse():
    p = P3("Elder_Tea_Body", MATS)
    S = 22.0
    p.block((0, 0, 1.2), (S + 1.6, S + 1.6, 2.4), PL, chip=0.08, cuts=3)
    for k in range(4):
        p.block((0, -S / 2 - 1.6 - k * 1.1, 1.0 - k * 0.3 + 0.1), (8.0, 1.2, 1.6 - k * 0.3 + 0.1), PL, chip=0.06, cuts=1)
    pillars = [(sx * 8.4, sy * 8.4) for sx in (-1, 0, 1) for sy in (-1, 1)] + [(sx * 8.4, 0) for sx in (-1, 1)]
    for x, y in pillars:
        if abs(x) < 0.1 and abs(y) < 0.1:
            continue
        p.drum((x, y, 2.4 + 4.3), 0.7, 0.7, 8.6, OK, seg=8, chip=0.03, bevel=0.04)
        p.block((x, y, 2.5), (1.8, 1.8, 0.5), PL, chip=0.04, cuts=1)
    for sy in (-1, 1):
        p.block((0, sy * 8.4, 10.8), (S - 2.0, 0.9, 1.0), OK, chip=0.03, cuts=2)
        p.block((0, sy * 8.4, 9.2), (S - 2.0, 0.5, 0.5), GD, chip=0.0, cuts=1, bevel=0.04)
    for sx in (-1, 1):
        p.block((sx * 8.4, 0, 10.8), (0.9, S - 2.0, 1.0), OK, chip=0.03, cuts=2)
    p.hip_roof(0, 0, 11.2, S / 2, 3.2, LF, GD, over=2.2)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        p.block((math.cos(a) * 2.2, math.sin(a) * 2.2, 17.6), (0.9, 0.9, 3.4), OK, chip=0.03, cuts=1)
    p.hip_roof(0, 0, 18.4, 4.6, 3.4, L2, GD, over=1.6)
    # low back screen wall
    p.block((0, S / 2 - 1.2, 5.0), (S - 6.0, 0.7, 5.0), CR, chip=0.05, cuts=2)
    return p.done()


def build_tea_glow():
    p = P3("Elder_Tea_Glow", [M_GLOW])
    for x in (-6.4, 0.0, 6.4):
        for y in (-8.4, 8.4):
            p.block((x, y, 8.0), (0.9, 0.9, 1.3), 0, chip=0, cuts=0, bevel=0)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        p.block((math.cos(a) * 3.8, math.sin(a) * 3.8, 17.4), (1.2, 1.2, 1.6), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_tea_table():
    p = P3("Elder_Tea_Table", MATS)
    p.block((0, -2.0, 1.6), (6.0, 3.6, 0.5), OK, chip=0.03, cuts=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((sx * 2.5, -2.0 + sy * 1.3, 0.7), (0.5, 0.5, 1.4), OK, chip=0.02, cuts=0)
    for k, (x, y) in enumerate(((-3.8, -1.2), (3.8, -1.2), (-3.8, -3.2), (3.8, -3.2))):
        p.drum((x, y, 3.0), 1.1, 1.0, 0.7, LF if k % 2 == 0 else CR, seg=10, chip=0.03, bevel=0.05)
    return p.done()


def build_tea_urn():
    p = P3("Elder_Tea_Urn", MATS)
    p.drum((6.4, -3.0, 2.2), 1.1, 1.3, 1.6, GD, seg=10, chip=0.02, bevel=0.05)
    p.drum((6.4, -3.0, 3.4), 0.9, 0.9, 0.9, GD, seg=10, chip=0.02, bevel=0.05)
    p.block((6.4, -3.0, 4.1), (0.4, 0.4, 0.5), GD, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def build_lodge():
    p = P3("Elder_Lodge_Body", MATS)
    W, D = 22.0, 14.0
    p.block((0, 0, 0.7), (W + 1.4, D + 1.4, 1.4), PL, chip=0.08, cuts=2)
    p.block((0, 0, 1.4 + 2.8), (W, D, 5.6), CR, chip=0.06, cuts=2, bevel=0.08)
    for sy, face in ((-1, -D / 2), (1, D / 2)):
        timber_wall(p, 0, 0, face, W, 1.4, 7.0, 7, side=sy)
    # barrel-vault roof: slabs around the X axis
    R = D / 2 + 1.6
    zc = 6.6
    n = 11
    for k in range(n):
        a = -math.radians(86) + math.radians(172) * k / (n - 1)
        y = math.sin(a) * R
        z = zc + math.cos(a) * R * 0.78
        seg = 2 * R * math.sin(math.radians(172) / (n - 1) / 2) * 1.15 + 0.4
        p.block((0, y, z), (W + 2.6, seg, 0.9), LF if k % 2 == 0 else L2, chip=0.05, cuts=1, rot=tilt_x(-a), bevel=0.07)
    p.block((0, 0, zc + R * 0.78 + 0.5), (W + 3.0, 1.0, 0.8), GD, chip=0.03, cuts=1, bevel=0.06)
    # round end caps under the vault (cream), as prism approximating the arc
    prof = [(math.sin(math.radians(-86 + 172 * k / 10.0)) * (R - 0.6), zc + math.cos(math.radians(-86 + 172 * k / 10.0)) * (R - 0.6) * 0.78 - 0.4) for k in range(11)]
    prof = [(-D / 2, 6.6)] + prof[:] + [(D / 2, 6.6)]
    p.prism([(-D / 2, 6.8), (D / 2, 6.8), (D / 2 - 0.8, 9.0), (3.0, 11.6), (0.0, 12.2), (-3.0, 11.6), (-D / 2 + 0.8, 9.0)], -W / 2 + 0.3, W / 2 - 0.3, CR)
    # big arched door, front centre
    p.block((0, -D / 2 - 0.2, 3.8), (5.4, 0.6, 5.6), BK, chip=0.02, cuts=1, bevel=0.05)
    for sx in (-1, 1):
        p.block((sx * 1.3, -D / 2 - 0.45, 3.5), (2.3, 0.4, 5.0), OK, chip=0.02, cuts=1, bevel=0.05)
    p.block((0, -D / 2 - 0.2, 6.9), (5.8, 0.6, 0.8), GD, chip=0.0, cuts=0, bevel=0.05)
    p.disc((0, -D / 2 - 0.3, 8.9), 1.6, 0.5, GD, seg=14)
    p.disc((0, -D / 2 - 0.45, 8.9), 1.2, 0.5, BK, seg=14)
    # window on each side of the door
    for sx in (-1, 1):
        p.block((sx * 6.6, -D / 2 - 0.15, 4.6), (2.6, 0.5, 2.6), OK, chip=0.02, cuts=1, bevel=0.05)
    return p.done()


def build_lodge_glow():
    p = P3("Elder_Lodge_Glow", [M_GLOW])
    p.disc((0, -7.55, 8.9), 0.95, 0.3, 0)
    for sx in (-1, 1):
        p.block((sx * 6.6, -7.45, 4.6), (1.8, 0.3, 1.8), 0, chip=0, cuts=0, bevel=0)
    p.block((-3.6, -8.1, 5.6), (0.5, 0.5, 0.8), 0, chip=0, cuts=0, bevel=0)
    p.block((3.6, -8.1, 5.6), (0.5, 0.5, 0.8), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_haystack():
    p = P3("Elder_Lodge_Haystack", MATS)
    x, y = 12.5, -4.0
    p.drum((x, y, 1.5), 2.6, 2.4, 3.0, OK, seg=10, chip=0.1, bevel=0.06)
    p.drum((x, y, 3.6), 2.2, 0.5, 1.6, OK, seg=10, chip=0.12, bevel=0.05)
    return p.done()


def build_trough():
    p = P3("Elder_Lodge_Trough", MATS)
    p.block((-12.4, -5.0, 0.9), (1.8, 5.0, 1.8), OK, chip=0.04, cuts=2, bevel=0.06)
    p.block((-12.4, -5.0, 1.9), (2.2, 5.4, 0.4), BK, chip=0.03, cuts=1)
    return p.done()


def build_perch():
    p = P3("Elder_Lodge_Perch", MATS)
    x, y = 9.0, -10.0
    p.block((x, y, 3.2), (0.6, 0.6, 6.4), OK, chip=0.03, cuts=1)
    p.block((x, y, 6.0), (3.4, 0.4, 0.4), OK, chip=0.03, cuts=1)
    p.drum((x - 1.4, y, 5.0), 0.35, 0.35, 0.6, GD, seg=8, chip=0.0, bevel=0.03)
    return p.done()


def build_fence():
    p = P3("Elder_Lodge_Fence", MATS)
    for k in range(7):
        p.block((-14.0 + k * 1.0, -10.0 + k * 0.0, 1.6), (0.4, 0.4, 3.2), OK, chip=0.02, cuts=0)
    p.block((-11.0, -10.0, 2.7), (6.4, 0.3, 0.4), OK, chip=0.02, cuts=1)
    p.block((-11.0, -10.0, 1.4), (6.4, 0.3, 0.4), OK, chip=0.02, cuts=1)
    return p.done()


def build_shrine():
    p = P3("Elder_Shrine_Body", MATS)
    R = 9.5
    p.drum((0, 0, 0.7), R + 2.0, R + 2.0, 1.4, PL, seg=16, chip=0.08, bevel=0.07)
    p.drum((0, 0, 1.8), R + 0.6, R + 0.6, 0.8, CR, seg=16, chip=0.06, bevel=0.06)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        p.block((math.cos(a) * (R + 2.6), math.sin(a) * (R + 2.6), 0.4), (2.4, 2.4, 0.8), PL, chip=0.05, cuts=1)
    for k in range(6):
        a = k * math.tau / 6 + math.pi / 6
        x, y = math.cos(a) * (R - 1.0), math.sin(a) * (R - 1.0)
        p.drum((x, y, 2.2 + 4.6), 0.75, 0.75, 9.2, OK, seg=8, chip=0.03, bevel=0.04)
        p.block((x, y, 2.4), (1.8, 1.8, 0.5), PL, chip=0.04, cuts=1)
        p.block((x, y, 11.6), (1.5, 1.5, 0.6), GD, chip=0.0, cuts=0, bevel=0.04)
    p.drum((0, 0, 11.9), R + 0.3, R + 0.3, 0.9, OK, seg=12, chip=0.03, bevel=0.05)
    rr = [R + 2.6, R + 0.6, R - 2.2, R - 5.2, 2.2, 0.5]
    hh = [0.8, 1.1, 1.6, 2.0, 1.8]
    z = 12.4
    for i in range(5):
        p.drum((0, 0, z + hh[i] / 2), rr[i], rr[i + 1] + 0.3, hh[i], LF if i % 2 == 0 else L2, seg=14, chip=0.05, bevel=0.05)
        z += hh[i] - 0.15
    p.drum((0, 0, z + 0.3), 0.9, 0.9, 0.9, GD, seg=8, chip=0.0, bevel=0.04)
    p.block((0, 0, z + 1.8), (0.35, 0.35, 2.4), GD, chip=0.0, cuts=0, bevel=0.03)
    p.drum((0, 0, 3.0), 2.3, 2.5, 1.6, PL, seg=10, chip=0.1, bevel=0.06)
    p.drum((0, 0, 4.0), 1.8, 1.8, 0.5, CR, seg=10, chip=0.04, bevel=0.05)
    for sy in (-1,):
        for k in range(3):
            p.block((0, -R - 1.2 - k * 1.0, 1.4 - k * 0.3), (6.0 - k * 0.6, 1.4, 1.2 - k * 0.3), PL, chip=0.05, cuts=1)
    return p.done()


def build_shrine_glow():
    p = P3("Elder_Shrine_Glow", [M_GLOW])
    p.block((0, 0, 7.0), (0.9, 0.3, 4.2), 0, chip=0, cuts=0, bevel=0)
    p.block((0, 0, 7.0), (0.3, 0.9, 4.2), 0, chip=0, cuts=0, bevel=0)
    for k in range(6):
        a = k * math.tau / 6 + math.pi / 6
        p.block((math.cos(a) * 8.5, math.sin(a) * 8.5, 10.4), (0.7, 0.7, 1.0), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_shrine_sword():
    p = P3("Elder_Shrine_Sword", MATS)
    p.block((0, 0, 6.6), (0.5, 0.16, 4.8), GD, chip=0.0, cuts=0, bevel=0.03)
    p.block((0, 0, 9.2), (2.4, 0.35, 0.4), GD, chip=0.0, cuts=0, bevel=0.03)
    p.block((0, 0, 10.2), (0.35, 0.35, 1.6), BK, chip=0.0, cuts=0, bevel=0.03)
    p.block((0, 0, 11.2), (0.7, 0.7, 0.6), GD, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def build_shrine_bench():
    p = P3("Elder_Shrine_Bench", MATS)
    for sx in (-1, 1):
        p.block((sx * 15.0, -6.0, 1.3), (1.8, 5.0, 0.7), OK, chip=0.03, cuts=1)
        for sy in (-1, 1):
            p.block((sx * 15.0, -6.0 + sy * 2.0, 0.5), (1.4, 0.5, 1.0), OK, chip=0.02, cuts=0)
    p.drum((-8.0, -14.0, 1.4), 1.6, 1.3, 1.6, GD, seg=10, chip=0.02, bevel=0.05)
    return p.done()


BUILDS = {
    "shrine": [build_shrine, build_shrine_glow, build_shrine_sword, build_shrine_bench],
    "apothecary": [build_apothecary, build_apothecary_glow, build_herbs, build_cauldron, build_planter],
    "teahouse": [build_teahouse, build_tea_glow, build_tea_table, build_tea_urn],
    "lodge": [build_lodge, build_lodge_glow, build_haystack, build_trough, build_perch, build_fence],
}


def run(name):
    objs = [f() for f in BUILDS[name]]
    print("tris", {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs})
    s = bpy.context.scene
    try:
        s.render.engine = "BLENDER_EEVEE"
    except TypeError:
        s.render.engine = "BLENDER_EEVEE_NEXT"
    s.render.resolution_x, s.render.resolution_y = 1400, 800
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.42, 0.5, 1)
    s.world = w
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    s.collection.objects.link(sun)
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
    fill.data.energy = 1.4
    fill.rotation_euler = (math.radians(60), 0, math.radians(140))
    s.collection.objects.link(fill)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 24
    s.collection.objects.link(cam)
    s.camera = cam
    for vname, (loc, tgt) in {"front": ((-24, -52, 26), (0, 0, 8)), "back": ((28, 52, 28), (0, 0, 8))}.items():
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = OUT + "\\elder_" + name + "_" + vname + ".png"
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + "\\elder_" + name + "_raw.blend")


if __name__ == "__main__":
    run(sys.argv[sys.argv.index("--") + 1])
