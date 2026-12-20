"""Gate Green statues (2026-12-21): the Knight and the Mage on the two Main Gate plinths, replacing the blocky Cube
figures. Sword x magic: the knight rests both gauntlets on a greatsword planted point-down, cloak falling behind; the mage
lifts a star-crowned staff and holds an orb of light. Aged bronze (CITY_GREEN_ROOF patina) with gilded accents
(CITY_GOLD): sword hilt, belt, crown star, orb cage, trims.
Bodies are a skin-modifier skeleton under a subdivision surface, so limbs flow into one another; armour, robe and cloak are
modelled pieces joined over it. 1 Blender unit = 1 stud, origin at the centre of the base, front -Y.
blender -b --factory-startup --python art/aster_statues.py -- [--render] [--export]
--render writes art/out/statues/<name>_<view>.png; --export writes art/out/statues/AsterStatues.fbx.
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "statues")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "NONE"
KIT = bpy.data.collections.new("statues")
scene.collection.children.link(KIT)

PATINA = (0x67 / 255, 0x89 / 255, 0x7B / 255)
GOLD = (0xB9 / 255, 0x8A / 255, 0x3E / 255)


def mat(name, rgb, metal, rough):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*[c ** 2.2 for c in rgb], 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    return m


M_BRONZE = mat("Bronze", PATINA, 0.55, 0.55)
M_GOLD = mat("Gold", GOLD, 0.9, 0.3)


def link(o):
    KIT.objects.link(o)
    return o


def apply_all(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def skin_body(name, verts, edges, radii, subdiv=2):
    me = bpy.data.meshes.new(name)
    me.from_pydata([Vector(v) for v in verts], edges, [])
    o = link(bpy.data.objects.new(name, me))
    sk = o.modifiers.new("skin", "SKIN")
    sk.use_smooth_shade = True
    sk.branch_smoothing = 0.6
    for i, r in enumerate(radii):
        o.data.skin_vertices[0].data[i].radius = (r[0], r[1]) if isinstance(r, tuple) else (r, r)
    o.data.skin_vertices[0].data[0].use_root = True
    ss = o.modifiers.new("sub", "SUBSURF")
    ss.levels = subdiv
    ss.render_levels = subdiv
    apply_all(o)
    return o


def prim(kind, name, loc, scale=(1, 1, 1), rot=(0, 0, 0), **kw):
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=kw.get("seg", 16), ring_count=kw.get("rings", 10), radius=1, location=loc)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(vertices=kw.get("seg", 16), radius=1, depth=1, location=loc)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=kw.get("seg", 16), radius1=kw.get("r1", 1), radius2=kw.get("r2", 0), depth=1, location=loc)
    elif kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_radius=kw.get("R", 1), minor_radius=kw.get("r", 0.1), major_segments=kw.get("seg", 24),
                                         minor_segments=8, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.rotation_euler = rot
    for c in o.users_collection:
        c.objects.unlink(o)
    KIT.objects.link(o)
    if kw.get("bevel"):
        b = o.modifiers.new("bev", "BEVEL")
        b.width = kw["bevel"]
        b.segments = 2
        b.limit_method = "ANGLE"
    if kw.get("smooth"):
        bpy.ops.object.shade_smooth()
    apply_all(o)
    return o


def lathe(name, prof, seg=28, loc=(0, 0, 0), ripple=0.0, ripples=0, front_open=0.0):
    """surface of revolution from (radius, z) stations; ripple adds vertical folds (robes, cloaks)"""
    verts, faces = [], []
    n = len(prof)
    for i, (r, z) in enumerate(prof):
        for k in range(seg):
            a = k / seg * math.tau
            rr = r * (1 + ripple * math.sin(a * ripples) * (i / max(1, n - 1)))
            verts.append((loc[0] + math.cos(a) * rr, loc[1] + math.sin(a) * rr, loc[2] + z))
    for i in range(n - 1):
        for k in range(seg):
            m = (k + 1) % seg
            faces.append([i * seg + k, i * seg + m, (i + 1) * seg + m, (i + 1) * seg + k])
    faces.append(list(range(seg - 1, -1, -1)))
    faces.append([(n - 1) * seg + k for k in range(seg)])
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    o = link(bpy.data.objects.new(name, me))
    for p in me.polygons:
        p.use_smooth = True
    return o


def sheet(name, rows, thick=0.12):
    """a cloth panel from rows of points (top to bottom), thickened"""
    verts, faces = [], []
    w = len(rows[0])
    for row in rows:
        verts += [tuple(p) for p in row]
    for i in range(len(rows) - 1):
        for k in range(w - 1):
            faces.append([i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k])
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    o = link(bpy.data.objects.new(name, me))
    for p in me.polygons:
        p.use_smooth = True
    so = o.modifiers.new("sol", "SOLIDIFY")
    so.thickness = thick
    so.offset = 0
    ss = o.modifiers.new("sub", "SUBSURF")
    ss.levels = 1
    apply_all(o)
    return o


def join(name, objs, material):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
        o.data.materials.clear()
        o.data.materials.append(material)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    o.data.name = name
    return o


def star(name, loc, r_out, r_in, points=8, depth=0.18, face=(0, -1, 0)):
    verts = [(0, 0, depth / 2), (0, 0, -depth / 2)]
    for k in range(points * 2):
        a = k / (points * 2) * math.tau + math.pi / 2
        r = r_out if k % 2 == 0 else r_in
        verts.append((math.cos(a) * r, math.sin(a) * r, 0))
    faces = []
    m = points * 2
    for k in range(m):
        a, b = 2 + k, 2 + (k + 1) % m
        faces.append([0, a, b])
        faces.append([1, b, a])
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    o = link(bpy.data.objects.new(name, me))
    o.rotation_euler = Vector(face).to_track_quat("Z", "Y").to_euler()
    o.location = loc
    apply_all(o)
    return o


def base(name, w, d, h):
    return prim("cube", name, (0, 0, h / 2), (w, d, h), bevel=0.08)


# ---------------------------------------------------------------- knight
def knight():
    S = []
    G = []
    B = 0.5  # base top
    # skeleton: 0 pelvis, 1 belly, 2 chest, 3 neck, 4 head, legs 5-8 / 9-12, arms 13-15 / 16-18
    v = [(0, 0, B + 3.9), (0, 0.02, B + 4.6), (0, 0.05, B + 5.5), (0, 0.05, B + 6.15), (0, 0.0, B + 6.55),
         (0.42, 0, B + 3.75), (0.5, -0.12, B + 2.05), (0.52, 0.02, B + 0.45), (0.52, -0.45, B + 0.18),
         (-0.42, 0, B + 3.75), (-0.55, 0.05, B + 2.05), (-0.6, 0.12, B + 0.45), (-0.62, -0.32, B + 0.18),
         (0.82, 0.05, B + 5.75), (0.78, -0.42, B + 4.75), (0.16, -0.88, B + 4.45),
         (-0.82, 0.05, B + 5.75), (-0.78, -0.42, B + 4.75), (-0.16, -0.88, B + 4.45)]
    e = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (0, 9), (9, 10), (10, 11), (11, 12),
         (2, 13), (13, 14), (14, 15), (2, 16), (16, 17), (17, 18)]
    r = [(0.62, 0.42), (0.6, 0.4), (0.78, 0.5), 0.22, 0.34,
         0.34, 0.27, 0.2, (0.18, 0.14), 0.34, 0.27, 0.2, (0.18, 0.14),
         0.27, 0.2, 0.17, 0.27, 0.2, 0.17]
    S.append(skin_body("K_body", v, e, r))
    # breastplate and fauld
    S.append(lathe("K_cuirass", [(0.5, B + 4.15), (0.66, B + 4.55), (0.82, B + 5.2), (0.86, B + 5.6), (0.62, B + 6.0), (0.3, B + 6.08)], 28))
    S[-1].scale = (1, 0.72, 1)
    apply_all(S[-1])
    for k, z in enumerate((B + 3.95, B + 3.7, B + 3.45)):
        S.append(lathe("K_tasset%d" % k, [(0.66 + k * 0.05, z), (0.72 + k * 0.06, z - 0.28)], 24))
        S[-1].scale = (1, 0.75, 1)
        apply_all(S[-1])
    # pauldrons, layered
    for sx in (1, -1):
        for k in range(3):
            S.append(prim("sphere", "K_paul", (sx * (0.86 + k * 0.05), 0.05, B + 5.95 - k * 0.22), (0.42 - k * 0.04, 0.4 - k * 0.03, 0.26 - k * 0.04), smooth=True))
        S.append(prim("sphere", "K_knee", (sx * 0.5 + (0.0 if sx > 0 else -0.05), -0.22, B + 2.05), (0.22, 0.17, 0.2), smooth=True))
        S.append(prim("cyl", "K_greave", (sx * 0.52 + (0 if sx > 0 else -0.06), -0.02, B + 1.2), (0.24, 0.22, 1.3), seg=14, smooth=True))
        S.append(prim("sphere", "K_gaunt", (sx * 0.16, -0.9, B + 4.45), (0.2, 0.2, 0.18), smooth=True))
    # helm with visor ridge and crest
    S.append(prim("sphere", "K_helm", (0, 0, B + 6.62), (0.4, 0.43, 0.46), smooth=True, seg=20, rings=12))
    S.append(prim("cube", "K_visor", (0, -0.38, B + 6.58), (0.08, 0.12, 0.42), bevel=0.02))
    S.append(prim("torus", "K_helmrim", (0, 0, B + 6.4), (1, 1.06, 1), R=0.4, r=0.05))
    crest = [[(0, -0.25 + 0.75 * t, B + 7.05 + 0.3 * math.sin(t * math.pi) - 0.35 * t * t) for t in [i / 8 for i in range(9)]]]
    crest.append([(0, p[1] + 0.12, p[2] - 0.32 - 0.1 * i / 8) for i, p in enumerate(crest[0])])
    S.append(sheet("K_crest", crest, 0.1))
    # cloak from the shoulders falling behind to the heels, with folds
    rows = []
    for j in range(9):
        t = j / 8
        z = B + 6.0 - t * 5.6
        half = 0.7 + t * 0.5
        row = []
        for i in range(11):
            u = i / 10 * 2 - 1
            y = 0.42 + t * 0.32 + 0.11 * math.sin(u * math.pi * 3.5) * t ** 0.8 + abs(u) ** 2 * (0.05 - t * 0.38)
            row.append((u * half, y, z))
        rows.append(row)
    S.append(sheet("K_cloak", rows, 0.1))
    S.append(prim("torus", "K_belt", (0, 0, B + 4.05), (1, 0.72, 1), R=0.62, r=0.07))
    G.append(star("K_chesttar", (0, -0.6, B + 5.35), 0.3, 0.11, 8, 0.07))
    for sx in (1, -1):
        G.append(prim("sphere", "K_clasp", (sx * 0.62, -0.1, B + 6.05), (0.11, 0.11, 0.11), smooth=True))
    # greatsword planted point-down between the feet, gauntlets on the pommel
    bx, by = 0.0, -0.95
    blade = [(bx, by, B + 0.05)]
    bm = bmesh.new()
    pts = []
    for z, w in ((B + 0.05, 0.0), (B + 0.5, 0.25), (B + 3.6, 0.21)):
        pts.append((z, w))
    for z, w in pts:
        for sx, sy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            bm.verts.new((bx + sx * w, by + sy * 0.05, z))
    bm.verts.ensure_lookup_table()
    for i in range(len(pts) - 1):
        for k in range(4):
            a, b = i * 4 + k, i * 4 + (k + 1) % 4
            bm.faces.new([bm.verts[a], bm.verts[b], bm.verts[b + 4], bm.verts[a + 4]])
    bm.faces.new([bm.verts[(len(pts) - 1) * 4 + k] for k in range(4)])
    bm.faces.new([bm.verts[k] for k in range(3, -1, -1)])
    me = bpy.data.meshes.new("K_blade")
    bm.to_mesh(me)
    bm.free()
    S.append(link(bpy.data.objects.new("K_blade", me)))
    S.append(prim("cube", "K_fuller", (bx, by - 0.035, B + 2.2), (0.06, 0.03, 2.6)))
    G.append(prim("cube", "K_guard", (bx, by, B + 3.66), (1.05, 0.16, 0.14), bevel=0.04))
    for sx in (1, -1):
        G.append(prim("sphere", "K_quillend", (bx + sx * 0.56, by, B + 3.66), (0.1, 0.1, 0.1), smooth=True))
    G.append(star("K_guardstar", (bx, by - 0.1, B + 3.66), 0.18, 0.07, 4, 0.06))
    G.append(prim("cyl", "K_grip", (bx, by, B + 4.1), (0.07, 0.07, 0.75), seg=10))
    for k in range(5):
        G.append(prim("torus", "K_wrap", (bx, by, B + 3.82 + k * 0.14), R=0.075, r=0.022, seg=12))
    G.append(prim("sphere", "K_pommel", (bx, by, B + 4.56), (0.13, 0.13, 0.13), smooth=True))
    G.append(prim("torus", "K_beltgold", (0, -0.47, B + 4.05), (1, 1, 1), (math.pi / 2, 0, 0), R=0.12, r=0.035))
    G.append(prim("torus", "K_rimgold", (0, 0, B + 5.98), (1, 0.62, 1), R=0.36, r=0.035))
    S.append(base("K_base", 2.6, 2.6, B))
    body = join("StatueKnight", S, M_BRONZE)
    gold = join("StatueKnight_Gold", G, M_GOLD)
    return [body, gold]


# ---------------------------------------------------------------- mage
def mage():
    S, G = [], []
    B = 0.5
    # skeleton: torso and head under the robe; right arm raised with the staff, left hand forward with the orb
    v = [(0, 0, B + 4.2), (0, 0.02, B + 5.0), (0, 0.04, B + 5.75), (0, 0.04, B + 6.3), (0, -0.02, B + 6.7),
         (0.72, 0.04, B + 5.95), (0.95, -0.15, B + 6.6), (0.92, -0.3, B + 7.35),
         (-0.72, 0.04, B + 5.95), (-0.82, -0.45, B + 5.25), (-0.45, -0.95, B + 5.05)]
    e = [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6), (6, 7), (2, 8), (8, 9), (9, 10)]
    r = [(0.55, 0.42), (0.55, 0.4), (0.7, 0.45), 0.2, 0.3, 0.24, 0.19, 0.15, 0.24, 0.19, 0.15]
    S.append(skin_body("M_body", v, e, r))
    # flowing robe: flared to the ground with folds, slight sweep back
    prof = [(0.5, B + 5.3), (0.56, B + 4.6), (0.66, B + 3.6), (0.86, B + 2.3), (1.1, B + 1.0), (1.22, B + 0.25), (1.18, B + 0.05)]
    robe = lathe("M_robe", prof, 40, ripple=0.07, ripples=9)
    robe.scale = (1, 0.92, 1)
    apply_all(robe)
    S.append(robe)
    # sleeves: wide bell cuffs on both forearms
    S.append(lathe("M_sleeveR", [(0.36, -0.05), (0.38, 0.0), (0.27, 0.32), (0.2, 0.62)], 20, loc=(0, 0, 0), ripple=0.08, ripples=5))
    o = S[-1]
    o.rotation_euler = (Vector((0.92, -0.3, B + 7.35)) - Vector((0.95, -0.15, B + 6.6))).to_track_quat("Z", "Y").to_euler()
    o.location = (0.94, -0.2, B + 6.35)
    apply_all(o)
    S.append(lathe("M_sleeveL", [(0.2, 0), (0.24, 0.32), (0.36, 0.62), (0.32, 0.66)], 20))
    o = S[-1]
    o.rotation_euler = (Vector((-0.45, -0.95, B + 5.05)) - Vector((-0.82, -0.45, B + 5.25))).to_track_quat("Z", "Y").to_euler()
    o.location = (-0.8, -0.45, B + 5.25)
    apply_all(o)
    # mantle over the shoulders and a deep hood
    S.append(lathe("M_mantle", [(0.28, B + 6.3), (0.55, B + 6.12), (0.78, B + 5.8), (0.84, B + 5.5), (0.8, B + 5.45)], 32, ripple=0.06, ripples=7))
    S[-1].scale = (1, 0.72, 1)
    apply_all(S[-1])
    hood = prim("sphere", "M_hood", (0, 0.08, B + 6.8), (0.44, 0.48, 0.52), smooth=True, seg=24, rings=14)
    cut = prim("sphere", "M_hoodcut", (0, -0.42, B + 6.66), (0.3, 0.3, 0.38), seg=20, rings=12)
    bo = hood.modifiers.new("cut", "BOOLEAN")
    bo.object = cut
    bo.operation = "DIFFERENCE"
    apply_all(hood)
    bpy.data.objects.remove(cut)
    S.append(hood)
    S.append(prim("cone", "M_hoodtip", (0, 0.34, B + 7.05), (0.25, 0.25, 0.5), (-1.1, 0, 0), r1=1, r2=0, smooth=True))
    S.append(prim("sphere", "M_face", (0, -0.2, B + 6.68), (0.27, 0.22, 0.3), smooth=True))
    S.append(prim("sphere", "M_beard", (0, -0.27, B + 6.36), (0.19, 0.11, 0.34), smooth=True))
    S.append(prim("sphere", "M_brow", (0, -0.3, B + 6.82), (0.24, 0.1, 0.06), smooth=True))
    # sash with a long tail
    S.append(prim("torus", "M_sash", (0, 0, B + 4.55), (1, 0.82, 1), R=0.58, r=0.07))
    tail = [[(0.22 + 0.02 * k, -0.48 - 0.03 * k, B + 4.5 - k * 0.45) for k in range(6)], [(0.42 + 0.02 * k, -0.45 - 0.03 * k, B + 4.5 - k * 0.45) for k in range(6)]]
    S.append(sheet("M_sashtail", list(map(list, zip(*tail))), 0.06))
    # staff: tall shaft from the ground through the raised hand to a star crown with a ring
    sx, sy = 0.93, -0.36
    S.append(prim("cyl", "M_shaft", (sx, sy, B + 4.2), (0.075, 0.075, 8.0), seg=10))
    G.append(prim("torus", "M_band1", (sx, sy, B + 7.0), R=0.09, r=0.03, seg=12))
    G.append(prim("torus", "M_band2", (sx, sy, B + 7.75), R=0.09, r=0.03, seg=12))
    G.append(prim("torus", "M_crownring", (sx, sy, B + 8.55), (1, 1, 1), (math.pi / 2, 0, 0), R=0.42, r=0.05, seg=28))
    G.append(star("M_star", (sx, sy, B + 8.55), 0.36, 0.13, 8, 0.12))
    G.append(prim("cone", "M_finial", (sx, sy, B + 8.25), (0.12, 0.12, 0.35), (math.pi, 0, 0), r1=1, r2=0))
    # orb in a gilded cage above the open left hand
    ox, oy, oz = -0.42, -1.1, B + 5.35
    S.append(prim("sphere", "M_orb", (ox, oy, oz), (0.24, 0.24, 0.24), smooth=True))
    for k in range(3):
        G.append(prim("torus", "M_cage", (ox, oy, oz), (1, 1, 1), (math.pi / 2, 0, k * math.pi / 3), R=0.27, r=0.025, seg=20))
    G.append(prim("torus", "M_hem", (0, 0, B + 0.2), (1, 0.92, 1), R=1.2, r=0.05, seg=40))
    G.append(prim("torus", "M_mantlegold", (0, 0, B + 5.47), (1, 0.72, 1), R=0.8, r=0.04, seg=32))
    S.append(base("M_base", 2.8, 2.8, B))
    body = join("StatueMage", S, M_BRONZE)
    gold = join("StatueMage_Gold", G, M_GOLD)
    return [body, gold]


K = knight()
Mg = mage()
for o in Mg:
    o.location.x += 4.0
for o in K + Mg:
    print("PIECE", o.name, len(o.data.polygons), "faces", [round(d, 2) for d in o.dimensions])

if "--render" in ARGS:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.62, 0.75, 1)
    bg.inputs["Strength"].default_value = 0.7
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.5
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((-0.4, 0.7, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:
        scene.render.engine = "CYCLES"
    scene.render.resolution_x, scene.render.resolution_y = 1200, 900
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for nm, target in (("knight", Vector((0, 0, 4.2))), ("mage", Vector((4, 0, 4.6)))):
        for view, d in (("front", Vector((0, -1, 0.15))), ("three", Vector((0.8, -0.8, 0.3))), ("back", Vector((-0.4, 1, 0.2)))):
            co.location = target + d.normalized() * 13
            co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()
            cam.angle = math.radians(50)
            scene.render.filepath = os.path.join(OUT, "%s_%s.png" % (nm, view))
            bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    for o in Mg:
        o.location.x -= 4.0
        apply_all(o)
    import kit_check
    for o in K + Mg:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
        rep = kit_check.report(o, alone=False)
        print("CHECK", o.name, {k: rep[k] for k in rep if k in ("ok", "tris", "inside_out", "floating", "degenerate")})
    bpy.ops.object.select_all(action="DESELECT")
    for o in K + Mg:
        o.select_set(True)
    bpy.context.view_layer.objects.active = K[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "AsterStatues.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    print("EXPORTED")
