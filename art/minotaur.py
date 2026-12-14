"""The minotaur head over the world tree gate, facing -Y. Coordinates are relative to the middle of its head.
Exec'd by spire.py, which calls minotaur(collection, origin)."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

TAU = math.tau


def srgb(h):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return Vector([lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)])


FUR, FUR_DARK, FUR_LIGHT = srgb("6B4A30"), srgb("33231A"), srgb("9A7550")
HIDE, NOSE, BONE, BONE_DARK = srgb("7C5A42"), srgb("2A1D1C"), srgb("B69C76"), srgb("4A3A2A")
LEATHER, IRON, GOLD, VINE = srgb("4A2F22"), srgb("5A565C"), srgb("B8923F"), srgb("45602E")
EERIE = srgb("C98CFF")
MOUTH, TOOTH = srgb("4A1218"), srgb("D9CDB0")
SCALE = 1.35


def add_ball(bm, centre, radii, subdiv=3):
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=subdiv, radius=1)
    tmp.verts.ensure_lookup_table()
    verts = [bm.verts.new(Vector(centre) + Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]))) for v in tmp.verts]
    for f in tmp.faces:
        bm.faces.new([verts[v.index] for v in f.verts])
    tmp.free()


def tube(bm, pts, radii, n=10, wobble=0.0):
    """A capped tube along a path; returns (vertex, ring index, angle) triples."""
    pts = [Vector(p) for p in pts]
    u = Vector((0.13, 1.0, 0.31))
    rings, made = [], []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        ring = []
        for k in range(n):
            a = TAU * k / n
            r = radii[i] * (1 + wobble * noise.noise(Vector((k * 1.7, i * 0.9, 0.3))))
            vert = bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * r)
            ring.append(vert)
            made.append((vert, i, a))
        rings.append(ring)
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a_[k], a_[(k + 1) % n], b_[(k + 1) % n], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return made


def curve(keys, steps):
    keys = [Vector(k) for k in keys]
    ends = [keys[0] * 2 - keys[1]] + keys + [keys[-1] * 2 - keys[-2]]
    out = []
    for i in range(steps + 1):
        f = i / steps * (len(keys) - 1)
        j = min(int(f), len(keys) - 2)
        t = f - j
        p0, p1, p2, p3 = ends[j:j + 4]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return out


def finish(name, bm, coll, origin, paint):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    layer = bm.loops.layers.float_color.new("col")
    for f in bm.faces:
        for loop in f.loops:
            c = paint(loop.vert.co, f)
            loop[layer] = (c.x, c.y, c.z, 1.0)
    for v in bm.verts:
        v.co = v.co * SCALE + origin
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if name != "MinotaurGear_Body":
        mesh.shade_smooth()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj


def mix(a, b, t):
    return a.lerp(b, max(0.0, min(1.0, t)))


def near(p, at, radius):
    """1 at `at`, fading to 0 at `radius`; both sides of the face when x is mirrored."""
    d = (Vector((abs(p.x), p.y, p.z)) - Vector(at)).length
    return max(0.0, 1 - d / radius)


def head_skin():
    """Overlapping masses fused by a voxel remesh, then carved."""
    bm = bmesh.new()
    add_ball(bm, (0, 4, 6), (40, 36, 40))
    add_ball(bm, (0, -12, 26), (34, 30, 22))
    for s in (-1, 1):
        # brows drop hard toward the middle
        tube(bm, curve([(s * 5, -44, 12), (s * 18, -40, 17), (s * 32, -28, 27), (s * 40, -14, 31)], 8), [8, 9.5, 10, 10, 9.5, 9, 8.5, 8, 6], 10)
        add_ball(bm, (s * 25, -10, -12), (17, 22, 24))  # cheeks
        add_ball(bm, (s * 15, -58, -20), (14, 14, 13))  # flared nostrils
        add_ball(bm, (s * 22, -16, -50), (12, 18, 20))  # jaw hinges
        tube(bm, curve([(s * 34, 2, 12), (s * 56, 8, 6), (s * 70, 18, -6)], 8), [13, 12.5, 12.5, 12, 11, 9, 7, 4.5, 1.5], 10)
    add_ball(bm, (0, -34, -10), (21, 30, 30))  # bridge of the muzzle
    add_ball(bm, (0, -46, -22), (25, 25, 17))
    add_ball(bm, (0, -32, -64), (19, 27, 9))  # dropped jaw
    add_ball(bm, (0, -10, -55), (24, 22, 17))
    add_ball(bm, (0, 14, -38), (36, 28, 38))  # the stub that meets the wall
    mesh = bpy.data.meshes.new("skin")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("skin", mesh)
    bpy.context.scene.collection.objects.link(obj)
    remesh = obj.modifiers.new("r", "REMESH")
    remesh.mode, remesh.voxel_size = "VOXEL", 2.4
    smooth = obj.modifiers.new("s", "SMOOTH")
    smooth.factor, smooth.iterations = 0.6, 4
    graph = bpy.context.evaluated_depsgraph_get()
    done = bmesh.new()
    done.from_mesh(obj.evaluated_get(graph).to_mesh())
    bpy.data.objects.remove(obj)

    done.normal_update()
    for v in done.verts:
        p = v.co
        dent = near(p, (17, -36, 5), 13) * 11  # eye sockets
        dent += near(p, (13, -71, -20), 9) * 13  # nostrils
        if p.y < -30:
            dent += max(0.0, 1 - abs(p.x) / 2.6) * max(0.0, 1 - abs(p.z + 30) / 12) * 2.5  # cleft
        if p.y < -36 and abs(p.x) < 18 and -16 < p.z < 4:
            dent += math.sin(p.z * 1.25) * 2.2 * (1 - abs(p.x) / 18)  # snarl wrinkles
        if p.y < -18:
            dent += max(0.0, 1 - abs(p.x) / 3) * max(0.0, 1 - abs(p.z - 24) / 16) * 3  # brow furrow
        furry = 1.0 - max(near(p, (0, -62, -24), 30), 0.0)
        ridge = noise.noise(Vector((p.x * 0.19, p.y * 0.19, p.z * 0.07))) * 2.6 + noise.noise(p * 0.48) * 1.1
        v.co = p + v.normal * (ridge * furry - dent)
    bmesh.ops.triangulate(done, faces=done.faces)
    return done


def paint_skin(p, face):
    streak = noise.noise(Vector((p.x * 0.3, p.y * 0.3, p.z * 0.06)))
    patch = noise.noise(p * 0.045 + Vector((7, 0, 0)))
    c = mix(FUR, FUR_LIGHT, streak * 1.8)
    c = mix(c, FUR_DARK, -streak * 1.6 + patch * 0.9)
    c = mix(c, HIDE, near(p, (0, -50, -28), 40) * 2.2)  # bare muzzle
    c = mix(c, NOSE, (near(p, (0, -70, -20), 30) * 4.0) if p.y < -46 else 0)
    c = mix(c, FUR_DARK, near(p, (17, -36, 5), 19) * 2.0)
    c = mix(c, NOSE, (1 - abs(p.z + 47) / 11) * 2 if p.y < -20 and abs(p.x) < 22 else 0)  # lips
    c = mix(c, FUR_DARK, p.y / 30)  # the neck falls into shade
    c = mix(c, HIDE, near(p, (66, -14, -2), 20) * 1.6)  # inner ear
    return c


def tufts(bm, rng, skin_points):
    """Locks of mane: thin cones laid along the fur."""
    for p, n in skin_points:
        down = Vector((n.x * 0.5, n.y * 0.5 - 0.2, -1.0 if p.z < 20 else 1.0)).normalized()
        length = rng.uniform(7, 17)
        mid = p + n * rng.uniform(1.5, 4) + down * length * 0.5
        tube(bm, [p - n * 2, mid, mid + down * length * 0.55 + n * 1.5], [rng.uniform(2.4, 4.0), 2.1, 0.15], 4)


def horns(bm):
    spots = []
    for s in (-1, 1):
        path = curve([(s * 26, 0, 30), (s * 62, -4, 40), (s * 100, -12, 48), (s * 130, -30, 66), (s * 138, -54, 98), (s * 124, -80, 122)], 46)
        radii = [17 * (1 - i / 46) ** 0.55 + 0.6 + (1.5 if i % 4 == 0 and i < 30 else 0) for i in range(47)]
        for vert, i, a in tube(bm, path, radii, 14, 0.12):
            spots.append((vert, i))
        # carved bands
        for at in (7, 13):
            tube(bm, [path[at - 1], path[at], path[at + 1]], [radii[at] + 2.0] * 3, 14)
    return spots


def torus(bm, centre, radius, thick, n=28):
    pts = [(centre[0] + math.cos(TAU * i / n) * radius, centre[1], centre[2] + math.sin(TAU * i / n) * radius) for i in range(n + 1)]
    tube(bm, pts, [thick] * (n + 1), 8)


def minotaur(coll, origin):
    rng = random.Random(71)
    origin = Vector(origin)

    skin = head_skin()
    skin.normal_update()
    skin.faces.ensure_lookup_table()
    picks = []
    faces = list(skin.faces)
    rng.shuffle(faces)
    for f in faces:
        p = f.calc_center_median()
        face_clear = p.y < -18 and abs(p.x) < 42 and -48 < p.z < 30
        mane = (-20 < p.z and p.y > -22) or (-70 < p.z < -30 and -30 < p.y and abs(p.x) > 16) or p.z < -68 or p.z > 36
        if mane and not face_clear and abs(p.x) < 56 and p.z > -78:
            picks.append((p.copy(), f.normal.copy()))
        if len(picks) >= 420:
            break
    keep = bpy.data.meshes.new("dense")
    skin.to_mesh(keep)
    skin.free()
    holder = bpy.data.objects.new("dense", keep)
    bpy.context.scene.collection.objects.link(holder)
    holder.modifiers.new("d", "DECIMATE").ratio = min(1.0, 9800 / max(1, len(keep.polygons)))
    graph = bpy.context.evaluated_depsgraph_get()
    body = bmesh.new()
    body.from_mesh(holder.evaluated_get(graph).to_mesh())
    bpy.data.objects.remove(holder)
    tufts(body, rng, picks)
    made = [finish("Minotaur_Body", body, coll, origin, paint_skin)]

    bone = bmesh.new()
    spots = horns(bone)
    bone.verts.ensure_lookup_table()
    along = {v.co.to_tuple(3): i for v, i in spots}

    def paint_horn(p, face):
        i = along.get(p.to_tuple(3))
        if i is None:  # the carved bands
            return mix(BONE_DARK, GOLD, noise.noise(p * 0.5) * 1.5 + 0.25)
        c = mix(BONE, BONE_DARK, (i - 24) / 22)
        c = mix(c, BONE_DARK, noise.noise(Vector((p.x * 0.5, p.y * 0.1, p.z * 0.5))) * 1.4)
        return mix(c, BONE_DARK, 0.6 if i % 4 == 0 and i < 30 else 0)

    made.append(finish("MinotaurHorn_Body", bone, coll, origin, paint_horn))

    gear = bmesh.new()
    kind = {}

    def tag(label, build):
        start = len(gear.faces)
        build()
        gear.faces.ensure_lookup_table()
        for f in list(gear.faces)[start:]:
            kind[f] = label

    tag(GOLD, lambda: torus(gear, (0, -73, -25), 8, 1.8))
    tag(MOUTH, lambda: add_ball(gear, (0, -30, -48), (17, 22, 9), 2))
    tag(MOUTH, lambda: tube(gear, curve([(0, -24, -54), (0, -44, -55), (0, -55, -59)], 6), [9, 9, 8.5, 8, 7, 5, 2], 8))  # tongue
    for x in (-17, -12, -6, 0, 6, 12, 17):
        big = abs(x) == 12
        front = -68 + abs(x) * 0.75
        tag(TOOTH, lambda x=x, big=big, front=front: tube(gear, [(x, front, -35), (x, front - 1, -40), (x, front - 1, -51 if big else -44)], [3.2 if big else 2.4, 2.4 if big else 1.8, 0.2], 6))
        if x:
            tag(TOOTH, lambda x=x, big=big, front=front: tube(gear, [(x, front + 12, -59), (x, front + 11, -54), (x, front + 10, -43 if big else -50)], [3.2 if big else 2.2, 2.2 if big else 1.6, 0.2], 6))
    for s in (-1, 1):
        for x, drop in ((58, 58), (96, 44), (126, 72)):
            top = Vector((s * x, -14 if x < 100 else -30, 36 if x < 100 else 62))
            path = curve([top + Vector((0, 0, 14)), top + Vector((s * 3, -6, -drop * 0.5)), top + Vector((s * -2, -3, -drop))], 9)
            tag(VINE, lambda path=path: tube(gear, path, [2.2] * 10, 5, 0.6))
            for p in path[2::2]:
                tag(VINE, lambda p=p: add_ball(gear, p + Vector((rng.uniform(-3, 3), -2, 0)), (4.5, 2, 3.2), 1))
    gear.faces.ensure_lookup_table()
    by_index = {i: kind.get(f, IRON) for i, f in enumerate(gear.faces)}
    gear.faces.index_update()

    def paint_gear(p, face):
        c = by_index.get(face.index, IRON)
        return mix(c, c * 0.45, noise.noise(p * 0.13) * 1.6)

    made.append(finish("MinotaurGear_Body", gear, coll, origin, paint_gear))

    eyes = bmesh.new()
    for s in (-1, 1):
        eye = bmesh.new()
        add_ball(eye, (0, 0, 0), (11, 5, 4), 2)
        tilt = Matrix.Rotation(-s * 0.42, 3, "Y")
        for v in eye.verts:
            v.co = tilt @ v.co + Vector((s * 18, -35, 5))
        temp = bpy.data.meshes.new("eye")
        eye.to_mesh(temp)
        eye.free()
        eyes.from_mesh(temp)
        bpy.data.meshes.remove(temp)
    made.append(finish("MinotaurGlow_Body", eyes, coll, origin, lambda p, f: EERIE))
    return made
