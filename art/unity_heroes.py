"""Unity Square hero statues (2026-12-21): the Swordbearer, the Tidemage, the Songkeeper and the Windarcher on their
existing limestone pedestals, replacing the block marble figures. Marble bodies (dcd2bf) with gilded details (b98a3e)
and the Tidemage's crystal (glow). Uses the skin-skeleton, lathe and cloth helpers of art/aster_statues.py.
Each figure stands on a 0.3 plinth; origin at the plinth's bottom centre, front -Y; figures are 8.7 studs tall to the
crown like the old ones.
blender -b --factory-startup --python art/unity_heroes.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
HELPERS = SRC[:SRC.index("# ---------------------------------------------------------------- knight")]
exec(HELPERS.replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "heroes")
os.makedirs(OUT, exist_ok=True)

MARBLE = (0xDC / 255, 0xD2 / 255, 0xBF / 255)
M_MARBLE = mat("Marble", MARBLE, 0.0, 0.45)
M_GLOW = mat("Glow", (0x4D / 255, 0xAF / 255, 0xB5 / 255), 0.0, 0.2)
B = 0.3
HEIGHT = 8.7


def orient(o, a, b):
    """point object o's +Z from a to b (o built along +Z from the origin)"""
    o.rotation_euler = (Vector(b) - Vector(a)).to_track_quat("Z", "Y").to_euler()
    o.location = a
    apply_all(o)
    return o


def rod(name, a, b, r, seg=10):
    o = prim("cyl", name, (0, 0, 0.5), (r, r, 1), seg=seg)
    o.scale = (1, 1, (Vector(b) - Vector(a)).length)
    apply_all(o)
    return orient(o, a, b)


def body(name, arms, legs=True, stance=0.0):
    """a skin body: pelvis 0, belly 1, chest 2, neck 3, head 4; legs; arms given as (shoulder, elbow, hand) triples"""
    v = [(0, 0, B + 3.9), (0, 0.02, B + 4.6), (0, 0.05, B + 5.45), (0, 0.05, B + 6.1), (0, 0.0, B + 6.5)]
    e = [(0, 1), (1, 2), (2, 3), (3, 4)]
    r = [(0.55, 0.38), (0.52, 0.36), (0.66, 0.42), 0.2, 0.32]
    if legs:
        for sx in (1, -1):
            i = len(v)
            fwd = stance * sx
            v += [(sx * 0.36, 0, B + 3.75), (sx * 0.44, fwd - 0.08, B + 2.05), (sx * 0.47, fwd * 1.6, B + 0.45), (sx * 0.47, fwd * 1.6 - 0.42, B + 0.16)]
            e += [(0, i), (i, i + 1), (i + 1, i + 2), (i + 2, i + 3)]
            r += [0.32, 0.25, 0.18, (0.16, 0.12)]
    for sh, el, ha in arms:
        i = len(v)
        v += [sh, el, ha]
        e += [(2, i), (i, i + 1), (i + 1, i + 2)]
        r += [0.24, 0.18, 0.15]
    return skin_body(name, v, e, r)


def head(S, hair=None, crown=None, G=None, race=None):
    S.append(prim("sphere", "head", (0, -0.03, B + 6.62), (0.3, 0.33, 0.37), smooth=True, seg=20, rings=12))
    if race == "ears":
        # long pointed ears (Zephyrin, Melodin) sweeping up and back
        for sx in (1, -1):
            o = prim("cone", "ear", (0, 0, 0.25), (0.07, 0.03, 0.5), seg=8, r1=1, r2=0, smooth=True)
            orient(o, (sx * 0.27, 0.02, B + 6.66), (sx * 0.62, 0.22, B + 7.02))
            S.append(o)
    elif race == "horns":
        # Cindren horns: two short curved horns rising back from the brow
        for sx in (1, -1):
            pts = [Vector((sx * (0.16 + 0.12 * t), 0.02 + 0.32 * t * t, B + 6.88 + 0.42 * t - 0.08 * t * t)) for t in [i / 5 for i in range(6)]]
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                S.append(rod("horn", tuple(a), tuple(b), 0.075 * (1 - i / 5.5), 8))
    S.append(prim("sphere", "nose", (0, -0.33, B + 6.6), (0.06, 0.08, 0.09), smooth=True))
    if hair == "long":
        S.append(lathe("hair", [(0.33, B + 6.95), (0.36, B + 6.6), (0.36, B + 6.2), (0.3, B + 5.7), (0.05, B + 5.6)], 24, ripple=0.06, ripples=9))
        S[-1].scale = (1, 0.85, 1)
        S[-1].location.y = 0.08
        apply_all(S[-1])
        S.append(prim("sphere", "cap", (0, 0.03, B + 6.78), (0.33, 0.35, 0.3), smooth=True))
    elif hair == "short":
        S.append(prim("sphere", "cap", (0, 0.05, B + 6.75), (0.33, 0.34, 0.3), smooth=True))
    if crown and G is not None:
        G.append(prim("torus", "circlet", (0, 0, B + 6.88), (1, 1.06, 1), R=0.33, r=0.035, seg=24))


def cape(S, top=B + 6.0, length=5.4, half0=0.66, flare=0.5, sway=0.0):
    rows = []
    for j in range(9):
        t = j / 8
        z = top - t * length
        half = half0 + t * flare
        row = []
        for i in range(11):
            u = i / 10 * 2 - 1
            y = 0.36 + t * 0.3 + 0.1 * math.sin(u * math.pi * 3.5) * t ** 0.8 + abs(u) ** 2 * (0.05 - t * 0.3)
            row.append((u * half + sway * t * t, y, z))
        rows.append(row)
    S.append(sheet("cape", rows, 0.1))


def tunic(S, bottom=B + 2.7, flare=0.85):
    S.append(lathe("tunic", [(0.48, B + 5.75), (0.56, B + 5.2), (0.52, B + 4.3), (0.6, B + 3.6), (flare, bottom + 0.05), (flare - 0.03, bottom)], 32, ripple=0.06, ripples=8))
    S[-1].scale = (1, 0.8, 1)
    apply_all(S[-1])


def robe(S, flare=1.15):
    prof = [(0.5, B + 5.4), (0.54, B + 4.6), (0.62, B + 3.6), (0.82, B + 2.2), (flare - 0.08, B + 0.9), (flare, B + 0.2), (flare - 0.04, B + 0.02)]
    o = lathe("robe", prof, 40, ripple=0.07, ripples=9)
    o.scale = (1, 0.9, 1)
    apply_all(o)
    S.append(o)


def finish(name, S, G, glow=None):
    S.append(prim("cube", "plinth", (0, 0, B / 2), (2.8, 2.8, B), bevel=0.05))
    objs = [join(name, S, M_MARBLE), join(name + "_Gold", G, M_GOLD)]
    if glow:
        objs.append(join(name + "_Glow", glow, M_GLOW))
    # scale to the crown of the head (staffs and raised swords may rise above it)
    k = HEIGHT / (B + 7.0)
    for o in objs:
        o.scale = (k, k, k)
        apply_all(o)
    return objs


def swordbearer():
    S, G = [], []
    # right arm raises the sword high, left hand rests on the belt
    sh_r, el_r, ha_r = (0.72, 0.05, B + 5.7), (1.0, -0.05, B + 6.55), (1.02, -0.18, B + 7.35)
    sh_l, el_l, ha_l = (-0.72, 0.05, B + 5.7), (-0.92, 0.0, B + 4.85), (-0.5, -0.32, B + 4.25)
    S.append(body("SB_body", [(sh_r, el_r, ha_r), (sh_l, el_l, ha_l)], stance=0.12))
    head(S, "short", True, G, "horns")
    S.append(lathe("cuirass", [(0.46, B + 4.15), (0.6, B + 4.55), (0.74, B + 5.2), (0.76, B + 5.55), (0.55, B + 5.95), (0.28, B + 6.02)], 28))
    S[-1].scale = (1, 0.72, 1)
    apply_all(S[-1])
    for k, z in enumerate((B + 3.95, B + 3.7, B + 3.45)):
        S.append(lathe("tasset", [(0.6 + k * 0.05, z), (0.66 + k * 0.06, z - 0.28)], 24))
        S[-1].scale = (1, 0.76, 1)
        apply_all(S[-1])
    for sx in (1, -1):
        for k in range(2):
            S.append(prim("sphere", "paul", (sx * (0.78 + k * 0.05), 0.05, B + 5.85 - k * 0.22), (0.36 - k * 0.04, 0.36, 0.22), smooth=True))
        S.append(prim("cyl", "greave", (sx * 0.47, sx * 0.12 * 1.6 - 0.02, B + 1.15), (0.21, 0.2, 1.3), seg=14, smooth=True))
    cape(S, sway=-0.25)
    G.append(prim("torus", "belt", (0, 0, B + 4.05), (1, 0.72, 1), R=0.56, r=0.065))
    G.append(star("chest", (0, -0.55, B + 5.3), 0.26, 0.1, 8, 0.06))
    # sword held up: grip in the hand, blade to the sky, crossguard
    hx, hy, hz = ha_r
    G.append(rod("grip", (hx, hy, hz - 0.35), (hx, hy, hz + 0.3), 0.07))
    G.append(prim("sphere", "pommel", (hx, hy, hz - 0.42), (0.12, 0.12, 0.12), smooth=True))
    G.append(prim("cube", "guard", (hx, hy, hz + 0.36), (0.95, 0.15, 0.13), bevel=0.04))
    blade = prim("cube", "blade", (hx, hy, hz + 0.42 + 1.6), (0.32, 0.07, 3.2), bevel=0.02)
    tip = prim("cone", "tip", (hx, hy, hz + 0.42 + 3.2 + 0.25), (0.16, 0.035, 0.5), seg=4, r1=1, r2=0)
    G += [blade, tip]
    return finish("HeroSwordbearer", S, G)


def tidemage():
    S, G, L = [], [], []
    st = (0.95, -0.35)
    sh_r, el_r, ha_r = (0.68, 0.04, B + 5.85), (0.95, -0.15, B + 5.6), (st[0], st[1], B + 6.1)
    sh_l, el_l, ha_l = (-0.68, 0.04, B + 5.85), (-0.8, -0.45, B + 5.2), (-0.45, -0.95, B + 5.1)
    S.append(body("TM_body", [(sh_r, el_r, ha_r), (sh_l, el_l, ha_l)], legs=False))
    head(S, "long", True, G)
    robe(S)
    S.append(lathe("mantle", [(0.26, B + 6.2), (0.52, B + 6.02), (0.74, B + 5.72), (0.78, B + 5.45)], 32, ripple=0.06, ripples=7))
    S[-1].scale = (1, 0.72, 1)
    apply_all(S[-1])
    cape(S, top=B + 5.9, length=5.7, half0=0.6, flare=0.7)
    for side, (a, b) in (("r", (el_r, ha_r)), ("l", (el_l, ha_l))):
        o = lathe("sleeve" + side, [(0.2, 0), (0.24, 0.3), (0.34, 0.55), (0.3, 0.6)], 18, ripple=0.08, ripples=5)
        orient(o, a, b)
        S.append(o)
    # staff from the ground to a crescent cradle holding the crystal
    S.append(rod("staff", (st[0], st[1], B + 0.05), (st[0], st[1], B + 8.0), 0.075))
    G.append(prim("torus", "band", (st[0], st[1], B + 6.55), R=0.09, r=0.03, seg=12))
    G.append(prim("torus", "cradle", (st[0], st[1], B + 8.35), (1, 1, 1.25), (math.pi / 2, 0, 0), R=0.36, r=0.05, seg=24))
    L.append(prim("sphere", "crystal", (st[0], st[1], B + 8.35), (0.24, 0.24, 0.36), seg=6, rings=4))
    # a twist of water above the open left hand: tilted rings narrowing upward around a droplet
    ox, oy, oz = ha_l[0] + 0.05, ha_l[1] - 0.12, ha_l[2] + 0.25
    for k in range(4):
        S.append(prim("torus", "swirl", (ox, oy, oz + k * 0.22), (1, 1, 1), (0.35 * (k % 2 * 2 - 1), 0.25, k * 0.8), R=0.32 - k * 0.06, r=0.05 - k * 0.006, seg=20))
    L.append(prim("sphere", "drop", (ox, oy, oz + 0.35), (0.16, 0.16, 0.22), seg=12, rings=8, smooth=True))
    G.append(prim("torus", "hem", (0, 0, B + 0.15), (1, 0.9, 1), R=1.12, r=0.045, seg=40))
    return finish("HeroTidemage", S, G, L)


def songkeeper():
    S, G = [], []
    # lute held across the body: left hand up the neck, right hand at the strings
    sh_r, el_r, ha_r = (0.68, 0.04, B + 5.8), (0.7, -0.35, B + 4.95), (0.15, -0.62, B + 4.7)
    sh_l, el_l, ha_l = (-0.68, 0.04, B + 5.8), (-0.95, -0.35, B + 5.4), (-0.95, -0.7, B + 6.0)
    S.append(body("SK_body", [(sh_r, el_r, ha_r), (sh_l, el_l, ha_l)], stance=0.08))
    head(S, "long", True, G, "ears")
    tunic(S, bottom=B + 2.2, flare=0.95)
    cape(S, top=B + 6.0, length=4.8, half0=0.6, flare=0.4, sway=0.2)
    for sx in (1, -1):
        S.append(prim("cyl", "boot", (sx * 0.47, sx * 0.08 * 1.6, B + 0.9), (0.2, 0.2, 1.1), seg=14, smooth=True))
    # the lute: a pear body, a neck rising to the left hand, a bent-back pegbox
    lc = Vector((0.1, -0.75, B + 4.6))
    neck_end = Vector((-0.95, -0.78, B + 6.15))
    axis = (neck_end - lc).normalized()
    body_l = lathe("lute", [(0.02, -0.72), (0.38, -0.55), (0.52, -0.2), (0.46, 0.2), (0.28, 0.5), (0.1, 0.62)], 24)
    body_l.scale = (1, 0.45, 1)
    apply_all(body_l)
    orient(body_l, tuple(lc), tuple(lc + axis))
    G.append(body_l)
    G.append(rod("neck", tuple(lc + axis * 0.55), tuple(neck_end), 0.07, 8))
    G.append(rod("pegbox", tuple(neck_end), tuple(neck_end + Vector((-0.25, 0.12, -0.2))), 0.075, 6))
    G.append(prim("cyl", "rose", tuple(lc + axis * 0.05 + Vector((0, -0.2, 0))), (0.15, 0.15, 0.04), (math.pi / 2, 0, 0), seg=16))
    G.append(prim("torus", "belt", (0, 0, B + 4.0), (1, 0.8, 1), R=0.6, r=0.065))
    return finish("HeroSongkeeper", S, G)


def windarcher():
    S, G = [], []
    # drawing a bow toward the front: left arm out holding the bow, right hand drawn to the cheek
    sh_r, el_r, ha_r = (0.66, 0.04, B + 5.85), (0.75, 0.25, B + 6.05), (0.22, -0.25, B + 6.35)
    sh_l, el_l, ha_l = (-0.66, 0.04, B + 5.85), (-0.55, -0.75, B + 6.1), (-0.4, -1.55, B + 6.25)
    S.append(body("WA_body", [(sh_r, el_r, ha_r), (sh_l, el_l, ha_l)], stance=0.22))
    head(S, "short", False, None, "ears")
    tunic(S, bottom=B + 3.0, flare=0.75)
    cape(S, top=B + 6.0, length=3.8, half0=0.55, flare=0.35, sway=0.35)
    for sx in (1, -1):
        S.append(prim("cyl", "boot", (sx * 0.47, sx * 0.22 * 1.6, B + 0.9), (0.2, 0.2, 1.1), seg=14, smooth=True))
    S.append(prim("cone", "hood", (0, 0.32, B + 6.25), (0.3, 0.3, 0.55), (-1.9, 0, 0), r1=1, r2=0, smooth=True))
    # the bow: a recurved arc through the left hand, string to the right hand
    bx, by, bz = ha_l
    pts = []
    for i in range(17):
        t = i / 16 * 2 - 1
        pts.append(Vector((bx + 0.05 * t, by - 0.35 * (1 - t * t) + 0.12 * t ** 4, bz + t * 1.75)))
    for a, b in zip(pts, pts[1:]):
        G.append(rod("limb", tuple(a), tuple(b), 0.06 - 0.02 * abs((pts.index(a) - 8) / 8), 8))
    for end in (pts[0], pts[-1]):
        G.append(rod("string", tuple(end), ha_r, 0.018, 4))
    # arrow from the string past the bow
    G.append(rod("arrow", ha_r, (bx, by - 0.9, bz + 0.03), 0.03, 6))
    G.append(prim("cone", "head", (bx, by - 0.98, bz + 0.03), (0.07, 0.07, 0.2), (math.pi / 2, 0, 0), seg=4, r1=1, r2=0))
    # quiver on the back with arrows
    S.append(rod("quiver", (0.25, 0.5, B + 4.0), (-0.2, 0.55, B + 5.9), 0.2, 12))
    for k in range(4):
        G.append(rod("fletch", (-0.18 + 0.06 * k, 0.52 + 0.04 * (k % 2), B + 5.85), (-0.3 + 0.06 * k, 0.56, B + 6.35), 0.025, 4))
    G.append(prim("torus", "belt", (0, 0, B + 4.0), (1, 0.8, 1), R=0.6, r=0.065))
    return finish("HeroWindarcher", S, G)


HEROES = [swordbearer(), tidemage(), songkeeper(), windarcher()]
for objs in HEROES:
    for o in objs:
        print("PIECE", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(d, 2) for d in o.dimensions])

if "--render" in ARGS:
    for k, objs in enumerate(HEROES):
        for o in objs:
            o.location.x += (k - 1.5) * 4.5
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
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1800, 900
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for view, d in (("front", Vector((0, -1, 0.12))), ("three", Vector((0.7, -0.8, 0.25)))):
        tgt = Vector((0, 0, 5.4))
        co.location = tgt + d.normalized() * 30
        co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "heroes_%s.png" % view)
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    import kit_check
    allo = [o for objs in HEROES for o in objs]
    for o in allo:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in allo:
        o.select_set(True)
    bpy.context.view_layer.objects.active = allo[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "UnityHeroes.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in allo:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-c.x, c.z, c.y))
    print("EXPORTED")
