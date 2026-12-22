"""Skill effect meshes v3: the falling bodies of the biggest meteor skills (A2c, 2026-12-22).
Replaces the solid glowing fireball of Falling Sun and Worldsplitter (Jiro: glow must never overwhelm).
- fx3_meteor        rocky meteor, radius about 1, carved crack grooves, baked colour map (dark basalt, char at the cracks)
- fx3_meteor_veins  thin tubes lying in those grooves: the only part drawn Neon, in the element colour
- fx3_meteor_tail   a tight flame trail of twisted tongues, behind the meteor along -Y (Blender), drawn see-through
- fx3_hammer        Worldsplitter: a forged war-hammer head with a broken haft stub, baked colour map (dark iron)
- fx3_hammer_veins  hot seams round both striking faces and a sword-and-star rune on each cheek, Neon
Same conventions as art/fx_kit_v2.py: Blender up +Z, forward +Y, 1 unit = 1 stud.
Headless: blender -b --factory-startup -P art/fx_meteor_v3.py -- --export
Writes art/out/fx_v3/SkillFxV3.fbx, fx3_meteor.png, fx3_hammer.png and skill_fx_v3.json (size, centre in game axes).
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, noise

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"E:/Roblox Games/anime-fighter/art"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "fx_v3")
TAU = math.tau
sys.path.insert(0, HERE)
try:
    import kit_check
except ImportError:
    kit_check = None

random.seed(2212)


def fbm(p, octaves=4):
    s, a, f = 0.0, 1.0, 1.0
    for _ in range(octaves):
        s += a * noise.noise(p * f)
        a *= 0.5
        f *= 2.03
    return s


# ---------------------------------------------------------------- meteor
CHIPS = []
for _ in range(11):
    n = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
    CHIPS.append((n, random.uniform(0.84, 0.93)))


def rock_radius(d):
    r = 1.0 + 0.11 * fbm(d * 1.7 + Vector((3.1, 0.7, 5.2)), 3) + 0.035 * fbm(d * 5.0, 2)
    for n, o in CHIPS:
        k = d.dot(n)
        if k > 0.05:
            r = min(r, o / k)
    return r


def crack_paths():
    paths = []
    for c in range(8):
        d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
        t = d.cross(Vector((0.3, 0.9, 0.1))).normalized()
        pts = [d.copy()]
        steps = random.randint(11, 16)
        for s in range(steps):
            t = (t + d.cross(t) * random.uniform(-0.55, 0.55)).normalized()
            d = (d + t * 0.085).normalized()
            t = (t - d * t.dot(d)).normalized()
            pts.append(d.copy())
        paths.append(pts)
        # one fork off the middle
        if c % 2 == 0:
            m = len(pts) // 2
            d2, t2 = pts[m].copy(), (pts[m + 1] - pts[m]).normalized()
            t2 = (t2 + pts[m].cross(t2) * 0.9).normalized()
            fork = [d2.copy()]
            for s in range(6):
                t2 = (t2 + d2.cross(t2) * random.uniform(-0.4, 0.4)).normalized()
                d2 = (d2 + t2 * 0.08).normalized()
                t2 = (t2 - d2 * t2.dot(d2)).normalized()
                fork.append(d2.copy())
            paths.append(fork)
    return paths


def dense(path, step=0.02):
    out = []
    for a, b in zip(path, path[1:]):
        n = max(1, int((b - a).length / step))
        for i in range(n):
            out.append((a.lerp(b, i / n)).normalized())
    out.append(path[-1])
    return out


GROOVE_W, GROOVE_D = 0.11, 0.05


def crack_field(d, samples):
    best = 9.0
    for p in samples:
        e = (d - p).length
        if e < best:
            best = e
    return best


def meteor():
    paths = crack_paths()
    samples = [p for path in paths for p in dense(path)]
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    col = bm.loops.layers.color.new("Col")
    heat = {}
    bm.verts.index_update()
    for v in bm.verts:
        d = v.co.normalized()
        r = rock_radius(d)
        e = crack_field(d, samples)
        g = max(0.0, 1.0 - (e / GROOVE_W) ** 2)
        v.co = d * (r - GROOVE_D * g)
        heat[v.index] = max(0.0, 1.0 - e / (GROOVE_W * 2.4))
    for f in bm.faces:
        for loop in f.loops:
            v = loop.vert
            d = v.co.normalized()
            n = 0.5 + 0.5 * fbm(d * 3.3 + Vector((9.0, 1.0, 2.0)), 3)
            grain = 0.5 + 0.5 * noise.noise(d * 14.0)
            base = Vector((0.2, 0.16, 0.14)).lerp(Vector((0.4, 0.33, 0.28)), n * 0.8 + grain * 0.2)
            h = heat[v.index] ** 1.4
            # char toward the cracks: deep ember brown-red, never bright (the veins carry the glow)
            c = base.lerp(Vector((0.55, 0.16, 0.05)), h * 0.85)
            loop[col] = (c.x, c.y, c.z, 1.0)
    vein = veins(paths)
    return bm, vein


def veins(paths):
    bm = bmesh.new()
    for pi, path in enumerate(paths):
        pts = dense(path, 0.05)
        rings = []
        n = len(pts)
        for i, d in enumerate(pts):
            t = i / max(1, n - 1)
            w = 0.034 * (math.sin(math.pi * t) ** 0.5) + 0.006
            if pi % 2 == 1 and paths is not None:
                w *= 0.8
            c = d * (rock_radius(d) - GROOVE_D * 0.55)
            fwd = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            side = d.cross(fwd).normalized()
            up = d
            ring = []
            for k in range(5):
                a = k / 5 * TAU
                ring.append(bm.verts.new(c + side * math.cos(a) * w + up * math.sin(a) * w * 1.25))
            rings.append(ring)
        for i in range(len(rings) - 1):
            for k in range(5):
                m = (k + 1) % 5
                bm.faces.new([rings[i][k], rings[i][m], rings[i + 1][m], rings[i + 1][k]])
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    return bm


def tail():
    bm = bmesh.new()
    tongues = [(0.0, 0.0, 4.2, 0.62), (0.42, 0.0, 3.4, 0.46), (0.42, 2.1, 3.0, 0.42), (0.42, 4.2, 3.6, 0.44),
               (0.5, 1.0, 2.5, 0.34), (0.5, 3.2, 2.7, 0.36), (0.5, 5.3, 2.3, 0.32)]
    for (off, ang, length, rad) in tongues:
        rings = []
        steps = 12
        for i in range(steps + 1):
            t = i / steps
            a = ang + 1.1 * t
            cx = math.cos(a) * off * (1 + 0.6 * t)
            cz = math.sin(a) * off * (1 + 0.6 * t)
            y = 0.35 - length * t
            r = rad * (1 - t) ** 1.25 + 0.004
            ring = []
            for k in range(7):
                b = k / 7 * TAU + t * 0.8
                ring.append(bm.verts.new(Vector((cx + math.cos(b) * r, y, cz + math.sin(b) * r * 0.9))))
            rings.append(ring)
        for i in range(steps):
            for k in range(7):
                m = (k + 1) % 7
                bm.faces.new([rings[i][k], rings[i][m], rings[i + 1][m], rings[i + 1][k]])
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    return bm


# ---------------------------------------------------------------- hammer
def hammer():
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    res = bmesh.ops.create_cube(bm, size=1.0)
    for v in res["verts"]:
        v.co = Vector((v.co.x * 2.2, v.co.y * 1.1, v.co.z * 1.1))
    bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges), offset=0.1, segments=2, affect="EDGES", profile=0.5)
    bm.normal_update()
    # raised striking faces
    for f in list(bm.faces):
        if abs(f.normal.x) > 0.99 and f.calc_area() > 0.5:
            r = bmesh.ops.inset_individual(bm, faces=[f], thickness=0.09, depth=0.06)
    # haft stub out of the top, broken off at a slant
    stub = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.24, radius2=0.22, depth=1.3)
    for v in stub["verts"]:
        top = v.co.z > 0
        v.co.z = v.co.z * 0.55 + 0.55 + 0.36
        if top:
            v.co.z += 0.14 * v.co.x / 0.24 + random.uniform(-0.04, 0.04)
    # collar where the haft meets the head
    collar = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.33, radius2=0.33, depth=0.16)
    for v in collar["verts"]:
        v.co.z += 0.6
    for f in bm.faces:
        for loop in f.loops:
            p = loop.vert.co
            n = 0.5 + 0.5 * fbm(p * 2.4 + Vector((4.0, 2.0, 7.0)), 3)
            iron = Vector((0.16, 0.165, 0.19)).lerp(Vector((0.28, 0.28, 0.31)), n)
            edge = max(0.0, (abs(p.x) - 0.95) / 0.15) if abs(p.z) < 0.56 else 0.0
            worn = max(edge, max(0.0, (abs(p.y) - 0.5) / 0.05) * max(0.0, (abs(p.z) - 0.5) / 0.05))
            c = iron.lerp(Vector((0.6, 0.6, 0.62)), min(1.0, worn) * 0.7)
            if p.z > 0.6:  # haft: dark charred wood
                c = Vector((0.16, 0.1, 0.07)).lerp(Vector((0.26, 0.16, 0.1)), n)
            loop[col] = (c.x, c.y, c.z, 1.0)
    return bm


def bar(bm, a, b, w, th, normal):
    d = (b - a).normalized()
    s = normal.cross(d).normalized() * (w / 2)
    o = normal * th
    q = [a + s, b + s, b - s, a - s]
    vs = [bm.verts.new(p - normal * 0.02) for p in q] + [bm.verts.new(p + o) for p in q]
    for f in ([3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]):
        bm.faces.new([vs[i] for i in f])


def hammer_veins():
    bm = bmesh.new()
    w = 0.06
    # seams round both striking faces, just inside the raised rim
    for sx in (-1, 1):
        x = sx * 1.11
        n = Vector((sx, 0, 0))
        for (y0, z0, y1, z1) in ((-0.36, -0.36, 0.36, -0.36), (0.36, -0.36, 0.36, 0.36),
                                 (0.36, 0.36, -0.36, 0.36), (-0.36, 0.36, -0.36, -0.36)):
            bar(bm, Vector((x, y0, z0)), Vector((x, y1, z1)), w, 0.025, n)
    # a hot crack runs across each cheek, zigzag with one fork (the forge splitting the world), no cross shapes
    zig = [(-0.9, 0.22), (-0.55, -0.05), (-0.3, 0.16), (0.0, -0.12), (0.28, 0.1), (0.58, -0.16), (0.9, 0.05)]
    fork = [(0.0, -0.12), (0.12, -0.36)]
    for sy in (-1, 1):
        y = sy * 0.55
        n = Vector((0, sy, 0))
        for line, width in ((zig, 0.055), (fork, 0.04)):
            for (x0, z0), (x1, z1) in zip(line, line[1:]):
                bar(bm, Vector((x0 * sy, y, z0)), Vector((x1 * sy, y, z1)), width, 0.02, n)
    return bm


# ---------------------------------------------------------------- build, bake, export
def make_object(name, bm, coll):
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if kit_check is not None:
        kit_check.degenerate(ob, fix=True)
        kit_check.inside_out(ob, fix=True)
    return ob


def bake_colour(ob, png, size=512):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.view_layer.objects:
        o.select_set(o == ob)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")
    img = bpy.data.images.new(ob.name + "_map", size, size)
    mat = bpy.data.materials.new(ob.name + "_mat")
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Col"
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(attr.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    nt.nodes.active = tex
    ob.data.materials.append(mat)
    sc = bpy.context.scene
    try:
        sc.render.engine = "CYCLES"
    except TypeError:
        pass
    sc.cycles.samples = 4
    sc.render.bake.margin = 8
    bpy.ops.object.bake(type="EMIT")
    img.filepath_raw = png
    img.file_format = "PNG"
    img.save()


def info_of(ob, purpose):
    me = ob.data
    me.calc_loop_triangles()
    lo = Vector(tuple(min(v.co[k] for v in me.vertices) for k in range(3)))
    hi = Vector(tuple(max(v.co[k] for v in me.vertices) for k in range(3)))
    size, centre = hi - lo, (hi + lo) / 2
    return {"size": [round(size.x, 4), round(size.z, 4), round(size.y, 4)],
            "centre": [round(centre.x, 4), round(centre.z, 4), round(-centre.y, 4)],
            "triangles": len(me.loop_triangles), "purpose": purpose}


def run():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    coll = bpy.context.scene.collection
    os.makedirs(OUT, exist_ok=True)
    rock_bm, vein_bm = meteor()
    made = {
        "fx3_meteor": (make_object("fx3_meteor", rock_bm, coll), "rocky meteor, radius about 1, baked colour map"),
        "fx3_meteor_veins": (make_object("fx3_meteor_veins", vein_bm, coll), "Neon crack veins lying in the meteor's grooves"),
        "fx3_meteor_tail": (make_object("fx3_meteor_tail", tail(), coll), "flame trail of twisted tongues along -Y (Blender), behind the meteor"),
        "fx3_hammer": (make_object("fx3_hammer", hammer(), coll), "forged hammer head with a broken haft stub, baked colour map"),
        "fx3_hammer_veins": (make_object("fx3_hammer_veins", hammer_veins(), coll), "hot seams and sword-star runes on the hammer, Neon"),
    }
    bake_colour(made["fx3_meteor"][0], os.path.join(OUT, "fx3_meteor.png"))
    bake_colour(made["fx3_hammer"][0], os.path.join(OUT, "fx3_hammer.png"))
    info = {k: info_of(o, p) for k, (o, p) in made.items()}
    return [o for o, _ in made.values()], info


def export(objs, info):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    path = os.path.join(OUT, "SkillFxV3.fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, global_scale=1.0,
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_triangles=True,
        colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    with open(os.path.join(OUT, "skill_fx_v3.json"), "w") as f:
        json.dump(info, f, indent=1)
    return path


OBJS, INFO = run()
for k, v in INFO.items():
    print("FX3", k, v["triangles"], v["size"], v["centre"])
if kit_check is not None:
    for o in OBJS:
        print("CHECK", o.name, "coplanar pairs", len(kit_check.coplanar(o)[0]))
if "--export" in ARGS:
    print("FBX", export(OBJS, INFO))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "fx_v3.blend"))
