"""Elderwood kit: preview renders and export.
blender -b --factory-startup --python art/elder_scene.py -- [--norender] [--export] [--only A,B,C] [--view N] [--out name]
--only lays the named pieces out in a row and renders three views of them (art/out/elder/<out>_<n>.png).
Without --only it renders the glade street scene. --export writes art/out/ElderKit.fbx and src/server/Map/ElderVibeData.luau.
"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
exec(open(os.path.join(HERE, "elder_kit.py")).read())

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def arg(flag, default=None):
    return ARGS[ARGS.index(flag) + 1] if flag in ARGS else default


ONLY = arg("--only")
ONLY = ONLY.split(",") if ONLY else None
OUTNAME = arg("--out", "elder")
OUTDIR = os.path.join(HERE, "out", "elder")
os.makedirs(OUTDIR, exist_ok=True)

PIECES = build_all()
names = [p.name for p in PIECES]
dupes = {n for n in names if names.count(n) > 1}
assert not dupes, dupes
kit = bpy.data.collections.new("kit")
scene.collection.children.link(kit)
PARTS = {}
NEED = set(ONLY or [])
for n in list(NEED):
    NEED |= {q[0] for q in PROPS.get(n, [])}
for p in PIECES:
    if ONLY and p.name not in NEED and "--export" not in ARGS:
        continue
    PARTS[p.name] = (p.objects(kit), p)

placed = []


def put(name, x, y, z=0.0, rz=0.0, s=1.0):
    placed.append((name, (x, y, z), rz, (s, s, s)))
    p = PARTS[name][1]
    for prop in getattr(p, "props", []):
        n, px, py, pz, prz = prop
        c, sn = math.cos(rz), math.sin(rz)
        placed.append((n, (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s, z + pz * s), rz + prz, (s, s, s)))


VIEWS = []
if "--tree" in ARGS:
    for n in ("EGreatTrunk", "EGreatRoots", "EGreatWalk", "EGreatLimbs", "EGreatCanopy"):
        if n in PARTS:
            put(n, 0, 0, 0, 0)
    VIEWS = [
        {"pos": (60, -420, 160), "look": (0, 0, 150), "fov": 60},
        {"pos": (40, -95, 12), "look": (0, 0, 40), "fov": 75},
        {"pos": (-30, -60, 172), "look": (40, 40, 185), "fov": 80},
        {"pos": (250, -250, 420), "look": (0, 0, 150), "fov": 55},
    ]
elif "--giant" in ARGS:
    put("EGiant", 0, 0, 0, 0)
    put("EGiantStair", 0, 0, 0, 0)
    put("EGiantDeck", 0, 0, 40, 0)
    put("EDeckGate", 0, 0, 40, math.pi)
    if "EPod" in PARTS:
        put("EPod", 0, gt_prof("EGiant", 40, 4.2) + 0.35 + 5.0, 40, math.pi / 2)
    for i in range(3):
        put("ERopeBridge", 18 + i * 8, 0, 40 - 0.6 * i - 0.3, 0)
    put("EBridgePost", 14.6, 0, 40, 0)
    VIEWS = [
        {"pos": (55, -60, 30), "look": (0, 0, 30), "fov": 60},
        {"pos": (14, -16, 46), "look": (-2, 4, 40), "fov": 80},
        {"pos": (12, -14, 8), "look": (0, 0, 14), "fov": 80},
    ]
elif ONLY:
    x = 0.0
    widths = []
    for n in ONLY:
        parts, p = PARTS[n]
        lo = min((o.matrix_world @ Vector(c)).x for _, o, _, _ in parts for c in o.bound_box) if parts else -5
        hi = max((o.matrix_world @ Vector(c)).x for _, o, _, _ in parts for c in o.bound_box) if parts else 5
        x += -lo + 3
        put(n, x, 0, 0, 0)
        widths.append((x, hi - lo))
        x += hi + 3
    span = x
    top = max((o.matrix_world @ Vector(c)).z for n in ONLY for _, o, _, _ in PARTS[n][0] for c in o.bound_box)
    mid = span / 2
    dist = max(span * 0.75, top * 1.3, 30)
    VIEWS = [
        {"pos": (mid - dist * 0.35, -dist, top * 0.55 + dist * 0.18), "look": (mid, 0, top * 0.35), "fov": 55},
        {"pos": (mid + dist * 0.45, dist * 0.8, top * 0.7 + dist * 0.25), "look": (mid, 0, top * 0.3), "fov": 55},
        {"pos": (widths[0][0] - 2, -max(widths[0][1], 12) * 1.1, 3.2), "look": (widths[0][0], 0, top * 0.25), "fov": 70},
    ]
elif "--norender" not in ARGS:
    put("EHouseA", -24, 20, 0, 0.25)
    put("EHouseD", -30, 46, 1, -0.2)
    put("ERootHouse", 20, 18, 0, -0.15)
    put("EHouseB", 40, 34, 0.5, -0.5)
    put("EHouseC", -6, 40, 1, 0.1)
    put("ETreeHouse", 44, 62, 1, -0.6)
    put("EPavilion", 0, 6, 0, 0.2)
    put("ETower", -48, 66, 2, 0.3)
    put("ELamp", -10, -2, 0, 0.3)
    put("ELamp", 12, 30, 0, 2.0)
    put("ETreeA", -40, 0, 0, 0.3)
    put("ETreeB", 30, -10, 0, 1.0)
    put("EFern", 6, -8, 0, 0)
    put("EGlowShroom", -14, 8, 0, 0)
    put("EMossRockA", 24, -4, 0, 0.4)
    VIEWS = [
        {"pos": (-6, -70, 30), "look": (0, 40, 10), "fov": 60},
        {"pos": (30, -14, 6), "look": (10, 20, 6), "fov": 62},
    ]

LIGHTS, SPIRITS = [], []
view = bpy.data.collections.new("view")
scene.collection.children.link(view)
for name, pos, rz, s in placed:
    m = Matrix.Translation(pos) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Diagonal((*s, 1))
    parts, p = PARTS[name]
    for mat, ob, centre, tris in parts:
        o = bpy.data.objects.new(ob.name + "_i", ob.data)
        o.matrix_world = m
        view.objects.link(o)
    for l in p.lights:
        LIGHTS.append(m @ Vector(l))
    for l in getattr(p, "spirits", []):
        SPIRITS.append(m @ Vector(l))
bpy.context.view_layer.layer_collection.children["kit"].exclude = True

bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 40, -0.05))
ground = bpy.context.object
gm = bpy.data.materials.new("ground")
gm.use_nodes = True
gb = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
gb.inputs["Base Color"].default_value = (0.11, 0.2, 0.06, 1)
gb.inputs["Roughness"].default_value = 1
ground.data.materials.append(gm)

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.42, 0.52, 0.36, 1)
bg.inputs["Strength"].default_value = 0.7
sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 3.2
sun.color = (1.0, 0.86, 0.6)
sun.angle = 0.06
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = Vector((-0.6, 0.5, -0.55)).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(so)
for pts, col in ((LIGHTS, (1.0, 0.7, 0.36)), (SPIRITS, (0.45, 1.0, 0.7))):
    for l in pts[:200]:
        pl = bpy.data.lights.new("l", "POINT")
        pl.energy = 160
        pl.color = col
        o = bpy.data.objects.new("l", pl)
        o.location = l + Vector((0, -0.6, 0))
        scene.collection.objects.link(o)

scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == kind
                scene.cycles.device = "GPU"
                break
        except TypeError:
            pass
except KeyError:
    pass
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_x, scene.render.resolution_y = 1200, 800

for n, (parts, p) in PARTS.items():
    print("  ", n, sum(t for _, _, _, t in parts), "tris", len(parts), "meshes", len(COLLIDERS.get(n, [])), "colliders", len(MARKS.get(n, [])), "marks")
print("PIECES", len(PIECES), "MESHES", sum(len(v[0]) for v in PARTS.values()), "DEVICE", scene.cycles.device)

if "--norender" not in ARGS:
    which = [int(a) for a in arg("--view").split(",")] if "--view" in ARGS else range(len(VIEWS))
    cam = bpy.data.cameras.new("cam")
    cam.sensor_fit = "HORIZONTAL"
    cam.clip_end = 5000
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for i in which:
        v = VIEWS[i]
        cam.angle = math.radians(v["fov"])
        co.location = v["pos"]
        co.rotation_euler = (Vector(v["look"]) - Vector(v["pos"])).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUTDIR, "%s_%d.png" % (OUTNAME, i))
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    bpy.context.view_layer.layer_collection.children["kit"].exclude = False
    bpy.ops.object.select_all(action="DESELECT")
    for o in kit.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = next(iter(kit.objects))
    bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, "out", "ElderKit.fbx"), use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, add_leaf_bones=False, bake_anim=False)

    def rb(v):
        return (-v[0], v[2], v[1])

    def fmt(v):
        return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") for a in v)

    out = ["-- generated by art/elder_scene.py", "return {", "\tpieces = {"]
    for n, (parts, p) in PARTS.items():
        ms = ", ".join(f'{{ "{m}", {fmt(rb(c))}, {fmt((o.dimensions.x, o.dimensions.z, o.dimensions.y))} }}' for m, o, c, t in parts)
        ls = ", ".join(f"{{ {fmt(rb(l))} }}" for l in p.lights)
        sp = ", ".join(f"{{ {fmt(rb(l))} }}" for l in getattr(p, "spirits", []))
        sm = ", ".join(f"{{ {fmt(rb(l))} }}" for l in p.smoke)
        fi = ", ".join(f"{{ {fmt(rb(l))} }}" for l in getattr(p, "fires", []))
        out.append(f"\t\t{n} = {{ meshes = {{ {ms} }}, lights = {{ {ls} }}, spirits = {{ {sp} }}, smoke = {{ {sm} }}, fires = {{ {fi} }} }},")
    out += ["\t},", "\tcolliders = {"]
    for n, boxes in COLLIDERS.items():
        if not boxes or n not in PARTS:
            continue
        rows = []
        for cx, cy, cz, sx, sy, sz, rz, ry in boxes:
            rows.append(f"{{ {fmt(rb((cx, cy, cz)))}, {fmt((sx, sz, sy))}, {rz:.4f}, {ry:.4f} }}")
        out.append(f"\t\t{n} = {{ {', '.join(rows)} }},")
    out += ["\t},", "\tprops = {"]
    for n, props in PROPS.items():
        if props and n in PARTS:
            rows = ", ".join(f'{{ "{q}", {fmt(rb((x, y, z)))}, {rz:.4f} }}' for q, x, y, z, rz in props)
            out.append(f"\t\t{n} = {{ {rows} }},")
    out += ["\t},", "\tmarks = {"]
    for n, marks in MARKS.items():
        if marks and n in PARTS:
            rows = ", ".join(f'{{ "{k}", {fmt(rb((x, y, z)))}, {rz:.4f} }}' for k, x, y, z, rz in marks)
            out.append(f"\t\t{n} = {{ {rows} }},")
    out += ["\t},", "\tprofiles = {"]
    for n, prof in PROFILES.items():
        out.append(f"\t\t{n} = {{ {', '.join('{ ' + fmt(v) + ' }' for v in prof)} }},")
    out += ["\t},", "\tmats = {"]
    for k, (tex, tile, tint, rough) in MATS.items():
        out.append(f'\t\t{k} = {{ tex = "{tex or ""}", tile = {tile}, tint = {{ {fmt(tint)} }} }},')
    out += ["\t},", "\tcards = {"]
    for k, tint in CARD_TINT.items():
        out.append(f'\t\t{k} = {{ "{CARDS[k]}", {fmt(tint)} }},')
    out.append("\t},")
    out.append("}")
    open(os.path.join(HERE, "..", "src", "server", "Map", "ElderVibeData.luau"), "w").write("\n".join(out) + "\n")
    print("EXPORTED")
