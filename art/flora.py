"""The elven forest, after art/refs/forest_and_tower.png: trunks of braided stems flaring into roots, limbs that
carry flat rounded pads of foliage, and the woods and shrubs under them. New meshes and new textures, no baking."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector

PI = math.pi
rng = random.Random(77)
OUT = r"E:\Roblox Games\anime-fighter\art\out"

# one column per leaf shade, darkest first
GREENS = ["2F6B3C", "3F853F", "55A043", "70B847", "8ECB4E", "B0DB5C", "D2E872"]
BLOSSOM = ["8E3F74", "AE5590", "C970AA", "DF8FC1", "EEAFD4", "F7CBE5", "FDE4F2"]


def rgb(code):
    return np.array([int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def grain(w, h, cells_x, cells_y, seed):
    """Smooth value noise that wraps left to right."""
    gen = np.random.default_rng(seed)
    g = gen.random((cells_y + 1, cells_x))
    xs, ys = np.linspace(0, cells_x, w, endpoint=False), np.linspace(0, cells_y - 1e-6, h)
    x0, y0 = xs.astype(int), ys.astype(int)
    fx, fy = xs - x0, ys - y0
    fx, fy = fx * fx * (3 - 2 * fx), (fy * fy * (3 - 2 * fy))[:, None]
    a, b = g[y0][:, x0 % cells_x], g[y0][:, (x0 + 1) % cells_x]
    c, d = g[y0 + 1][:, x0 % cells_x], g[y0 + 1][:, (x0 + 1) % cells_x]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def image_of(name, pixels):
    h, w = pixels.shape[:2]
    image = bpy.data.images.get(name)
    if image:
        bpy.data.images.remove(image)
    image = bpy.data.images.new(name, w, h)
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = np.clip(pixels, 0, 1)
    image.pixels.foreach_set(rgba.ravel())
    image.filepath_raw = OUT + "\\" + name + ".png"
    image.file_format = "PNG"
    image.save()
    image.pack()
    return image


def bark_texture():
    """Deep vertical furrows, warm ridges and moss creeping up from the ground. v = 0 is the root."""
    w, h = 512, 1024
    wob = (grain(w, h, 6, 20, 1) - 0.5) * 34
    cols = (np.arange(w)[None, :] + wob).astype(int) % w
    rows = np.arange(h)[:, None]
    ridge = grain(w, h, 26, 9, 2)[rows, cols] * 0.7 + grain(w, h, 70, 30, 3)[rows, cols] * 0.3
    furrow = np.clip((ridge - 0.36) * 4, 0, 1)[..., None]
    tone = grain(w, h, 7, 14, 4)[..., None]
    wood = rgb("80604A") * (1 - tone) + rgb("B08A66") * tone
    colour = rgb("46332A") * (1 - furrow) + wood * furrow
    colour *= (0.86 + 0.28 * grain(w, h, 120, 260, 5))[..., None]
    v = np.linspace(0, 1, h)[:, None]
    moss = np.clip((grain(w, h, 9, 26, 6) * 0.7 + grain(w, h, 40, 90, 7) * 0.3 - 0.50 - v * 0.28) * 7, 0, 1)[..., None]
    green = rgb("5C8A32") * (1 - tone) + rgb("A6C94A") * tone
    colour = colour * (1 - moss) + green * moss * (0.8 + 0.4 * grain(w, h, 150, 300, 8))[..., None]
    colour *= (0.86 + 0.26 * v)[..., None]
    return image_of("FloraBark", colour)


def leaf_texture(name, shades):
    w, h = 448, 448
    colour = np.zeros((h, w, 3))
    for i, code in enumerate(shades):
        colour[:, i * 64:(i + 1) * 64] = rgb(code)
    mottle = grain(w, h, 56, 56, 11) * 0.6 + grain(w, h, 150, 150, 12) * 0.4
    colour *= (0.82 + 0.36 * mottle)[..., None]
    return image_of(name, colour)


def material(name, image):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    t = mat.node_tree
    bsdf = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = image
    t.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    t.nodes.active = tex
    return mat


class Mesh:
    def __init__(self):
        self.verts, self.faces, self.uvs, self.smooth = [], [], [], []

    def face(self, points, uvs, smooth=True):
        start = len(self.verts)
        self.verts.extend(points)
        self.faces.append(tuple(range(start, start + len(points))))
        self.uvs.append(uvs)
        self.smooth.append(smooth)

    def grid(self, rings, us, vs):
        """Join rings of equal length into a tube, shared verts so it shades smoothly."""
        n, start = len(rings[0]), len(self.verts)
        for ring in rings:
            self.verts.extend(ring)
        for k in range(len(rings) - 1):
            for i in range(n):
                a, b = start + k * n + i, start + k * n + (i + 1) % n
                self.faces.append((a, b, b + n, a + n))
                self.uvs.append([(us[i], vs[k]), (us[i + 1], vs[k]), (us[i + 1], vs[k + 1]), (us[i], vs[k + 1])])
                self.smooth.append(True)

    def build(self, name, coll, mat, most=17000):
        made, at, part = [], 0, 0
        while at < len(self.faces):
            tris, end = 0, at
            while end < len(self.faces) and tris + len(self.faces[end]) - 2 <= most:
                tris += len(self.faces[end]) - 2
                end += 1
            faces = self.faces[at:end]
            used = sorted({i for f in faces for i in f})
            index = {old: new for new, old in enumerate(used)}
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata([self.verts[i] for i in used], [], [[index[i] for i in f] for f in faces])
            layer = mesh.uv_layers.new(name="UVMap")
            layer.data.foreach_set("uv", [c for f in self.uvs[at:end] for uv in f for c in uv])
            mesh.polygons.foreach_set("use_smooth", self.smooth[at:end])
            mesh.materials.append(mat)
            obj = bpy.data.objects.new(name + (str(part + 1) if part else ""), mesh)
            coll.objects.link(obj)
            obj["flat"] = True
            made.append((obj, tris))
            at, part = end, part + 1
        return made


def along(points, t):
    """A smooth curve through the control points, t from 0 to 1."""
    n = len(points) - 1
    k = min(int(t * n), n - 1)
    u = t * n - k
    p0, p1, p2, p3 = points[max(k - 1, 0)], points[k], points[k + 1], points[min(k + 2, n)]
    return 0.5 * ((2 * p1) + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)


def limb(mesh, points, radius, rings, sides, height, lumps=0.12):
    """A gnarled tapering tube. radius is a function of t; bark UVs wrap once round and climb with z."""
    loops, vs = [], []
    last_u = None
    phase = rng.uniform(0, 2 * PI)
    for k in range(rings + 1):
        t = k / rings
        p = along(points, t)
        ahead = (along(points, min(t + 0.02, 1)) - along(points, max(t - 0.02, 0))).normalized()
        u = last_u if last_u else ahead.orthogonal().normalized()
        u = (u - ahead * u.dot(ahead)).normalized()
        last_u = u
        v = ahead.cross(u)
        r = radius(t)
        ring = []
        for i in range(sides):
            a = 2 * PI * i / sides
            lump = 1 + lumps * math.sin(a * 3 + phase + t * 9) + lumps * 0.7 * math.sin(a * 5 - t * 23 + phase)
            ring.append(p + (u * math.cos(a) + v * math.sin(a)) * r * lump)
        loops.append(ring)
        vs.append(min(max(p.z / height, 0.0), 1.0))
    mesh.grid(loops, [i / sides for i in range(sides + 1)], vs)


ICO = None


def ico():
    global ICO
    if not ICO:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
        bm.verts.ensure_lookup_table()
        ICO = ([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces])
        bm.free()
    return ICO


def shade_uv(shade):
    s = min(6, max(0, int(round(shade))))
    cx = (s + 0.5) / 7
    cy = rng.uniform(0.1, 0.9)
    return [(cx - 0.05, cy - 0.05), (cx + 0.05, cy - 0.05), (cx, cy + 0.06), (cx - 0.05, cy + 0.03)]


def tuft(mesh, c, r, squash, shade):
    verts, faces = ico()
    pts = [c + Vector((v.x, v.y, v.z * squash)) * r * rng.uniform(0.74, 1.2) for v in verts]
    for f in faces:
        mid = sum((pts[i] for i in f), Vector()) / 3
        lit = (mid.z - c.z) / (r * squash + 1e-6)
        mesh.face([pts[i] for i in f], shade_uv(shade + lit * 1.3)[:3], False)


def leaf(mesh, p, out, size, shade):
    side = out.orthogonal().normalized()
    side.rotate(__import__("mathutils").Matrix.Rotation(rng.uniform(0, 2 * PI), 3, out))
    tip = out.cross(side).normalized()
    lift = out * size * 0.25
    mesh.face([p - tip * size * 0.6, p + side * size * 0.36 + lift, p + tip * size * 0.75, p - side * size * 0.36 + lift], shade_uv(shade))


def pad(mesh, centre, r, thick, tufts, leaves, leaf_size, base):
    """A flat topped rounded mass of foliage: dark below, bright on the crown."""
    c = Vector(centre)
    golden = PI * (3 - math.sqrt(5))
    for i in range(tufts):
        f = math.sqrt((i + 0.5) / tufts)
        a = i * golden
        dome = math.sqrt(max(0.0, 1 - f * f))
        under = i % 4 == 3
        z = -thick * 0.35 * dome if under else thick * (0.75 * dome + rng.uniform(-0.12, 0.12))
        p = c + Vector((math.cos(a) * f * r * 0.86, math.sin(a) * f * r * 0.86, z))
        tuft(mesh, p, r * rng.uniform(0.21, 0.34), 0.68, base - (1.6 if under else 0) + rng.uniform(-0.4, 0.5) + dome)
    for _ in range(leaves):
        a = rng.uniform(0, 2 * PI)
        z = rng.uniform(-0.75, 1.0)
        s = math.sqrt(1 - z * z)
        d = Vector((math.cos(a) * s, math.sin(a) * s, z))
        p = c + Vector((d.x * r * 1.04, d.y * r * 1.04, d.z * thick * (1.12 if z > 0 else 0.62))) * rng.uniform(0.88, 1.08)
        leaf(mesh, p, d, leaf_size * rng.uniform(0.7, 1.3), base + z * 2.0 + rng.uniform(-0.6, 0.9))


def strand(mesh, top, length, width, shade):
    """A hanging creeper with leaves down it."""
    p = Vector(top)
    steps = max(3, int(length / 4))
    sway = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * 0.6
    for i in range(steps):
        q = p + Vector((0, 0, -length / steps)) + sway * math.sin(i * 0.9)
        side = Vector((math.cos(i * 2.1), math.sin(i * 2.1), 0))
        mesh.face([p, q, q + side * width], shade_uv(shade - 1)[:3])
        leaf(mesh, q, (side + Vector((0, 0, 0.3))).normalized(), width * 3.2, shade + rng.uniform(-1, 1))
        p = q


def polar(a, r, z):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def tree(name, s):
    """One tree. s holds height, trunk radius, braided stems, pads and how they spread."""
    bark, foliage, solids = Mesh(), Mesh(), []
    H, R, n = s["h"], s["r"], s["stems"]
    fork = H * s["fork"]
    bend = Vector((s["bend"], s["bend"] * 0.4, 0))

    def spine(t):
        return bend * math.sin(t * PI) * R * 1.2

    core = [spine(z / H) + Vector((0, 0, z)) for z in (-R * 0.6, fork * 0.33, fork * 0.66, fork, fork + (H - fork) * 0.55)]
    limb(bark, core, lambda t: R * (1.0 - 0.62 * t) if t > 0.12 else R * (1.0 + (0.12 - t) * 3.4), 26, 16, H)
    pads = []
    crown = s["crown"]
    pads.append((spine(1) + Vector((0, 0, H - s["pad"] * 0.5)), s["pad"] * 1.15))
    for i in range(s["pads"]):
        a = i * 2.399 + rng.uniform(-0.2, 0.2)
        out = crown * rng.uniform(0.62, 1.05)
        z = H * rng.uniform(s["low"], 0.9) - (out / crown) * H * s["droop"]
        pads.append((spine(1) + polar(a, out, z), s["pad"] * rng.uniform(0.7, 1.05)))
    order = sorted(range(1, len(pads)), key=lambda i: math.atan2(pads[i][0].y, pads[i][0].x))
    for k in range(n):
        start = 2 * PI * k / n + rng.uniform(-0.2, 0.2)
        twist = s["twist"] * rng.uniform(0.75, 1.25)
        target, pr = pads[order[k * len(order) // n]]
        pts = [polar(start, R * s["flare"] * rng.uniform(0.8, 1.2), -R * 0.45), polar(start + 0.1, R * 1.35, R * 0.7)]
        for j, f in enumerate((0.16, 0.42, 0.7, 0.98)):
            z = fork * f
            pts.append(spine(z / H) + polar(start + twist * f, R * (0.93 - 0.3 * f) * rng.uniform(0.92, 1.1), z))
        ang = math.atan2(target.y, target.x)
        reach = math.hypot(target.x, target.y)
        pts.append(spine(0.8) + polar(ang, reach * 0.34, fork + (target.z - fork) * 0.55))
        pts.append(target + Vector((0, 0, -pr * 0.2)) - polar(ang, reach * 0.12, 0))
        limb(bark, pts, lambda t: R * (0.40 - 0.31 * t) * min(1.0, 0.12 + t * 9), s["rings"], s["sides"], H, 0.16)
    # secondary limbs to the pads the stems do not reach
    reached = {order[k * len(order) // n] for k in range(n)}
    for i in [0] + [i for i in order if i not in reached]:
        target, pr = pads[i]
        ang = math.atan2(target.y, target.x)
        z0 = fork * rng.uniform(0.82, 1.05)
        pts = [spine(z0 / H) + Vector((0, 0, z0)), spine(z0 / H) + polar(ang, R * 1.4, z0 + (target.z - z0) * 0.45),
               spine(0.9) + polar(ang, math.hypot(target.x, target.y) * 0.7, z0 + (target.z - z0) * 0.72), target + Vector((0, 0, -pr * 0.2))]
        limb(bark, pts, lambda t: R * (0.30 - 0.22 * t), s["rings"] // 2 + 4, 7, H, 0.14)
    # surface roots running out over the ground
    for k in range(s["roots"]):
        a = 2 * PI * (k + 0.5) / s["roots"] + rng.uniform(-0.3, 0.3)
        far = R * s["flare"] * rng.uniform(1.0, 1.7)
        pts = [polar(a, R * 0.8, R * rng.uniform(0.7, 1.9)), polar(a, R * 1.4, R * 0.35), polar(a + rng.uniform(-0.25, 0.25), far * 0.75, R * 0.14),
               polar(a + rng.uniform(-0.4, 0.4), far, -R * 0.4)]
        limb(bark, pts, lambda t: R * (0.24 - 0.2 * t), 10, 7, H, 0.18)
    for centre, pr in pads:
        pad(foliage, centre, pr, pr * s["thick"], s["tufts"], s["leaves"], s["leaf"], s["shade"])
        for _ in range(s["strands"]):
            a = rng.uniform(0, 2 * PI)
            strand(foliage, centre + polar(a, pr * rng.uniform(0.4, 0.95), -pr * 0.12), pr * rng.uniform(0.4, 1.2), s["leaf"] * 0.22, s["shade"])
    for k in range(6):
        z0, z1 = fork * k / 6, fork * (k + 1) / 6
        r = R * (1.0 - 0.45 * (k + 0.5) / 6) * 1.7
        solids.append((tuple(spine((z0 + z1) / 2 / H) + Vector((0, 0, (z0 + z1) / 2))), (r, r, z1 - z0 + 1), 0.0, False))
    return name, bark, foliage, solids


def shrub(name, radius, mounds, shade):
    bark, foliage = Mesh(), Mesh()
    for i in range(mounds):
        a = i * 2.4
        d = radius * 0.7 * math.sqrt(i / mounds)
        r = radius * rng.uniform(0.45, 0.72)
        centre = polar(a, d, r * 0.55)
        pad(foliage, centre, r, r * 0.8, 9, 46, radius * 0.17, shade)
        limb(bark, [Vector((0, 0, -0.5)), centre * 0.6, centre], lambda t: radius * 0.05 * (1 - 0.7 * t), 3, 5, radius * 4)
    return name, bark, foliage, []


def elder(name, h, r, stems, **kw):
    s = dict(h=h, r=r, stems=stems, fork=0.55, bend=0.0, twist=1.6, flare=2.6, roots=11, crown=h * 0.33, low=0.64,
             droop=0.04, pad=h * 0.14, pads=12, thick=0.46, tufts=24, leaves=180, leaf=7.5, shade=2.6, strands=5, rings=44, sides=10)
    s.update(kw)
    return tree(name, s)


def wood(name, h, r, stems, **kw):
    s = dict(h=h, r=r, stems=stems, fork=0.55, bend=0.0, twist=1.3, flare=2.4, roots=6, crown=h * 0.3, low=0.62,
             droop=0.05, pad=h * 0.19, pads=5, thick=0.5, tufts=18, leaves=80, leaf=h * 0.05, shade=2.8, strands=1, rings=18, sides=7)
    s.update(kw)
    return tree(name, s)


def make():
    """(name, bark, foliage, solids, blossom) for every plant."""
    plants = [
        elder("Elder1", 310, 19, 6),
        elder("Elder2", 270, 23, 7, twist=2.6, flare=3.3, roots=14, crown=110, droop=0.1, pads=14, fork=0.48, shade=2.2),
        elder("Elder3", 345, 16, 5, twist=0.8, fork=0.68, crown=80, low=0.72, pads=10, pad=42, shade=3.0),
        elder("Elder4", 250, 20, 5, bend=0.9, twist=1.1, crown=105, pads=11, thick=0.38, low=0.7, pad=45, shade=3.3, strands=10),
        elder("Elder5", 300, 21, 8, twist=3.4, fork=0.42, crown=95, low=0.55, pads=15, pad=37, shade=2.4),
        elder("Elder6", 225, 17, 6, bend=-0.7, flare=3.0, crown=88, pads=10, pad=40, thick=0.55, shade=3.6, strands=14),
        wood("Wood1", 96, 6, 4),
        wood("Wood2", 72, 5, 3, pads=4, crown=26, thick=0.62, shade=3.6, twist=2.2),
        wood("Wood3", 124, 6.5, 4, fork=0.68, low=0.72, pads=6, pad=20, shade=2.2),
        wood("Wood4", 58, 4.5, 3, bend=1.0, pads=4, pad=14, shade=3.2, strands=4),
        shrub("Shrub1", 9, 5, 2.2),
        shrub("Shrub2", 6, 4, 3.6),
        shrub("Shrub3", 13, 8, 1.6),
    ]
    blossom = elder("Faebloom", 235, 18, 6, twist=2.0, crown=92, pads=12, pad=38, shade=3.4, strands=16)
    return [(*p, False) for p in plants] + [(*blossom, True)]


for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.data.collections.get("fae_kit")
if not coll:
    coll = bpy.data.collections.new("fae_kit")
    bpy.context.scene.collection.children.link(coll)
bark_mat = material("FloraBark", bark_texture())
leaf_mat = material("FloraLeaf", leaf_texture("FloraLeaf", GREENS))
bloom_mat = material("FloraBloom", leaf_texture("FloraBloom", BLOSSOM))
SOLIDS = {}
for i, (name, bark, foliage, solids, blossom) in enumerate(make()):
    spot = Vector(((i % 7) * 340, (i // 7) * 420, 0))
    made = bark.build(name + "_Bark", coll, bark_mat) + foliage.build(name + "_Leaf", coll, bloom_mat if blossom else leaf_mat)
    for obj, tris in made:
        obj.location = spot
        print(obj.name, "tris", tris)
    SOLIDS[name] = solids
