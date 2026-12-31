"""The warden (thorn-bound) katana, sheath, dual blades and spear: the builders and the bake of art/weapons/warden_set.py
and warden_bake.py, one 2048 atlas. Run through night_blades.py --warden."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ART, "mobs"))
sys.path.insert(0, HERE)
import warden_set as W  # noqa: E402
import warden_bake  # noqa: E402
import night_blades as N  # noqa: E402
import pbr  # noqa: E402
from pbr import rgb  # noqa: E402
from shapes import tube, curve  # noqa: E402

OUT = os.path.join(N.OUT, "warden")
PARTS = ("katana", "katana_sheath", "dual_blades", "dual_blades_off", "spear")
BLADES = ("katana", "dual_blades", "dual_blades_off", "spear")
TAU = math.tau


def steel_blade(c, part, rows, fuller, tip, single=False):
    """Dark flats and a paler honed edge as two pieces of metal, so the line between them stays clean at any distance."""
    core = [(z, (a + b) / 2 - (b - a) * .33, (a + b) / 2 + (b - a) * .33, t) for z, a, b, t in rows]
    W.blade(c, part, core, mat="nightsteel", fuller=fuller, tip=tip)
    for side in ((1,) if single else (1, -1)):
        loops = []
        for z, a, b, t in rows:
            mid, w = (a + b) / 2, (b - a) / 2
            inner = mid + side * w * .46
            loops.append([(mid + side * w, 0, z), (inner, t * .84, z), (inner, -t * .84, z)][::side])
        loops.append([tip])
        W.rings(c, part, "nightedge", loops, 26)


def katana(c, part="katana"):
    """The Night Watch: the curved blade, its roots climbing the spine side."""
    half = W.table([(.72, .155, .056), (2.2, .142, .05), (3.8, .135, .043), (4.6, .13, .038), (4.9, .11, .032)])
    zs = [.7, 1.15, 1.7, 2.3, 2.9, 3.5, 4.05, 4.5, 4.8, 4.98]
    steel_blade(c, part, [(z, N.kat_bend(z) - half(z), N.kat_bend(z) + half(z), half(z, 1)) for z in zs], (.9, 4.0),
                (N.kat_bend(5.2) - .08, 0, 5.2), single=True)
    W.vine(c, part, 1.0, 4.0, .055, W.fuller(lambda z: (half(z), half(z, 1))), N.kat_bend, mat="gold", turns=3.0, thick=.018)
    W.spin(c, part, "bronze", [(0, .59), (.25, .6), (.31, .64), (.31, .69), (.24, .73), (0, .74)], 8, squash=.8)
    for a in range(4):
        an = a * TAU / 4 + .4
        x, y = math.cos(an), math.sin(an) * .8
        W.horn(c, part, "iron", [(x * .23, y * .23, .66), (x * .34, y * .34, .7), (x * .37, y * .37, .84)], .048, 5, 6, .6)
    W.spin(c, part, "iron", [(.13, .7), (.16, .76), (.13, .9), (.08, .98)], 8, squash=.55)
    W.grip(c, part, -.8, .56, .11, 5, .85)
    W.pommel(c, part, -.84, .11)
    half_x = lambda z: half(z) + .012
    W.root(c, part, W.coil(.8, 4.1, 2.3, .5, half_x, lambda z: half(z, 1) + .04, N.kat_bend, 26), .062, .022, 51, 5, 44, 6, .19)
    W.root(c, part, [(-.26, -.07, .7), (-.09, -.11, .58), (.13, -.1, .68), (.18, -.05, .92)], .045, .016, 52, 5, 12, 1, .11)
    W.rootlet(c, part, [(-.1, -.07, 2.4), (-.3, -.06, 3.0), (-.3, -.05, 3.4), (-.45, -.02, 3.9)], 53, .02)
    W.bud(c, part, (.13, -.1, .84), (.55, -.7, .4), .066)
    W.bud(c, part, (N.kat_bend(2.2) - .16, .03, 2.2), (-.8, .4, .4), .06)


def katana_sheath(c, part="katana_sheath"):
    zs = [.74, 1.5, 2.3, 3.2, 4.1, 5.0, 5.36]
    half = W.table([(.74, .2, .105), (3.2, .182, .095), (5.0, .158, .086), (5.36, .09, .064)])
    loops = []
    for z in zs:
        x = N.kat_bend(z)
        loops.append([(x + math.cos(TAU * i / 12) * half(z), math.sin(TAU * i / 12) * half(z, 1), z) for i in range(12)])
    W.rings(c, part, "heart", loops, 38)

    def band(mat, z0, z1, grow=.026):
        W.rings(c, part, mat, [[(N.kat_bend(z) + math.cos(TAU * i / 12) * (half(z) + grow), math.sin(TAU * i / 12) * (half(z, 1) + grow), z)
                                for i in range(12)] for z in (z0, (z0 + z1) / 2, z1)], 38)
    band("bronze", .72, .92, .036)
    band("iron", 1.5, 1.6)
    band("iron", 3.3, 3.38)
    x = N.kat_bend(5.36)
    W.spin(c, part, "bronze", [(0, 5.1), (.13, 5.14), (.14, 5.28), (.075, 5.4), (0, 5.48)], 8, (x * .9, 0, 0), squash=.65)
    W.root(c, part, W.coil(.95, 4.3, 2.4, .1, lambda z: half(z) + .02, lambda z: half(z, 1) + .035, N.kat_bend, 24),
           .055, .012, 54, 5, 40, 5, .12)
    for dx, ln, y, seed in ((.1, 1.2, -.07, 55), (-.08, .9, .07, 56)):
        px = N.kat_bend(1.55) + .2
        c.mesh(part, "tassel", tube(curve([(px - .05, y, 1.55), (px + .26 + dx, y, 1.82), (px + .22 + dx, y, 2.2), (px + .14 + dx, y, 1.55 + ln)], 9),
                                    [.045] * 8 + [.015], 5, 1.0), 60)
    W.bud(c, part, (N.kat_bend(1.05) + .15, -.09, 1.05), (.6, -.7, .2), .06)


def dual(c, part, left):
    """Gate Twins: one in steel with a dark hilt, one paler wood in the hilt; the two horns make one crown."""
    s = -1 if left else 1
    edge = W.table([(.68, .215, .066), (1.2, .175, .062), (2.9, .29, .05), (3.35, .27, .044), (3.85, .15, .034)])
    cx = lambda z: s * .07 * math.sin(math.pi * min(max((z - .68) / 3.52, 0), 1)) - s * .1 * min(max((z - .68) / 3.52, 0), 1) ** 3
    zs = [.66, .95, 1.3, 1.75, 2.2, 2.65, 3.0, 3.35, 3.65, 3.9]
    steel_blade(c, part, [(z, cx(z) - edge(z), cx(z) + edge(z), edge(z, 1)) for z in zs], (.9, 2.9), (-s * .1, 0, 4.2))
    W.vine(c, part, 1.0, 3.1, .1, W.fuller(lambda z: (edge(z), edge(z, 1))), cx, mat="gold", turns=2.0, thick=.022)
    W.spin(c, part, "iron", [(.12, .5), (.19, .62), (.16, .76), (.08, .92), (0, 1.0)], 8, squash=.6)
    W.horn(c, part, "bronze", [(0, 0, .62), (s * .34, 0, .64), (s * .53, 0, .86), (s * .52, 0, 1.22), (s * .4, 0, 1.45)], .11, 6, 14, .6)
    W.horn(c, part, "bronze", [(0, 0, .62), (-s * .22, 0, .56), (-s * .32, 0, .36)], .075, 6, 7, .6)
    W.grip(c, part, -.6, .52, .1, 4, .9)
    if left:
        ring = [(math.cos(TAU * i / 16) * .15, 0, -.77 + math.sin(TAU * i / 16) * .15) for i in range(16)]
        c.mesh(part, "bronze", tube(ring, [.048] * 16, 6, 1.0, closed=True), 60)
    else:
        W.pommel(c, part, -.64, .1)
    rx = lambda z: edge(z) + .012
    W.root(c, part, W.coil(.75, 3.2, 1.9, .0 if left else .5, rx, lambda z: edge(z, 1) + .04, cx, 22), .062, .018, 61 + left, 5, 36, 5, .18)
    W.root(c, part, [(-s * .3, -.05, .5), (-s * .1, -.12, .62), (s * .14, -.11, .8), (s * .18, -.06, 1.05)], .046, .012, 63 + left, 5, 12, 1, .1)
    W.rootlet(c, part, [(0, .1, .8), (s * .14, .085, 1.2), (-s * .05, .08, 1.55), (-s * .14, .05, 1.8)], 65 + left, .018)
    W.bud(c, part, (s * .13, -.11, .72), (s * .55, -.7, .35), .06)
    if left:
        W.bud(c, part, (cx(1.7) - .2, .05, 1.7), (-.8, .4, .4), .045)


def spear(c, part="spear"):
    """The Long Vigil: a haft grown round with root, a broad leaf head between two thorn wings."""
    W.spin(c, part, "heart", [(0, -2.8), (.12, -2.76), (.145, -2.5), (.138, 1.0), (.132, 3.5), (0, 3.55)], 10)
    W.spin(c, part, "iron", [(0, -3.02), (.1, -2.86), (.18, -2.68), (.16, -2.55), (0, -2.5)], 8)
    W.grip(c, part, -.6, .6, .148, 5)
    W.grip(c, part, 1.45, 2.4, .148, 4)
    half = W.table([(3.66, .14, .09), (3.95, .34, .085), (4.25, .42, .075), (4.6, .36, .062), (5.05, .22, .05), (5.3, .11, .036)])
    zs = [3.6, 3.82, 4.05, 4.3, 4.6, 4.9, 5.15, 5.32]
    steel_blade(c, part, [(z, -half(z), half(z), half(z, 1)) for z in zs], (3.9, 5.0), (0, 0, 5.52))
    W.vine(c, part, 4.4, 5.0, .08, W.fuller(lambda z: (half(z), half(z, 1))), mat="gold", turns=1.0, thick=.02)
    W.spin(c, part, "bronze", [(.12, 3.2), (.22, 3.32), (.17, 3.5), (.19, 3.68), (.11, 3.9)], 10, squash=.75)
    for s, up in ((1, 4.3), (-1, 4.16)):
        W.horn(c, part, "nightedge", [(s * .1, 0, 3.62), (s * .45, 0, 3.5), (s * .72, 0, 3.72), (s * .7, 0, up)], .1, 6, 12, .45)
    # the tassel, in the red of the buds but dead cloth: it does not glow
    W.spin(c, part, "tassel", [(0, 3.2), (.17, 3.2), (.23, 3.3), (.2, 3.42), (.14, 3.52)], 12)
    for i in range(20):
        a = TAU * i / 20
        d = W.V(math.cos(a), math.sin(a), 0)
        ln = .45 - .16 * (i * 7 % 4) / 3
        pts = [d * .18 + W.V(0, 0, 3.42), d * .29 + W.V(0, 0, 3.33), d * .29 + W.V(0, 0, 3.2), d * .27 + W.V(0, 0, 3.42 - ln)]
        c.mesh(part, "tassel", tube(curve(pts, 7), [.045, .058, .058, .052, .04, .028, .01], 5, 1.0), 60)
    W.root(c, part, W.coil(.62, 1.45, 1.5, .0, lambda z: .15, lambda z: .15), .05, .012, 71, 5, 22, 2, .14)
    W.root(c, part, W.coil(-2.55, -.6, 2.6, .25, lambda z: .148, lambda z: .148, None, 26), .05, .012, 72, 5, 40, 4, .12)
    W.root(c, part, W.coil(3.45, 4.35, 1.1, .5, lambda z: half(max(z, 3.66)) * .9 + .03, lambda z: half(max(z, 3.66), 1) + .05), .075, .012,
           73, 6, 22, 2, .18)
    W.bud(c, part, (.16, -.13, 3.72), (.6, -.7, .4), .09)
    W.bud(c, part, (-.1, .14, 1.0), (-.6, .7, .3), .055)


def creature():
    # forged, but satin: a polished dark blade flashes white in the sun and reads as washed out again
    pbr.SURFACES["night"] = dict(pbr.SURFACES["forged"], rough=.55, metal=.35)
    W.BUDS.clear()
    c = pbr.Creature("NightWarden", "night_warden", (0, 0, 0), (0, -1, 0))
    for name, surface, colour in (
            ("steel", "forged", W.STEEL), ("nightsteel", "night", rgb(58, 64, 82)), ("nightedge", "night", rgb(146, 158, 180)), ("iron", "forged", W.IRON), ("bronze", "gold", W.BRONZE), ("gold", "gold", W.GOLD),
            ("root", "rootwood", W.WINE), ("heart", "wood", W.HEART), ("leather", "leather", rgb(62, 42, 32)),
            ("wrap", "leather", rgb(34, 26, 24)), ("thorn", "horn", W.THORN), ("bud", "flesh", W.BUD),
            ("tassel", "cloth", rgb(140, 47, 58)),
            ("board", "wood", W.BOARD), ("string", "cloth", rgb(214, 204, 178)), ("void", "cloth", rgb(10, 7, 8))):
        c.material(name, surface, colour)
    katana(c)
    katana_sheath(c)
    dual(c, "dual_blades", False)
    dual(c, "dual_blades_off", True)
    spear(c)
    return c


def make(fast=False):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT, exist_ok=True)
    size = 512 if fast else 2048
    W.GIRTH.update(katana=1.5, dual_blades=1.55, dual_blades_off=1.55)
    c = creature()
    obs = {p: pbr.build_part(c, p, c.parts[p])[0] for p in PARTS}
    m = W.meta(obs)
    for part, row in m.items():
        print(f"set {part}: {row['tris']} tris, size {row['size']}, at {row['at']}")
    W.unwrap(obs)
    # the root's bark, two steps paler than the set's: on dark steel the wine colour is lost at 30 studs
    plain = warden_bake.rgb
    paler = {(46, 21, 22): (92, 44, 36), (80, 40, 32): (146, 82, 52), (114, 66, 48): (188, 122, 78), (156, 108, 80): (222, 168, 112)}
    warden_bake.rgb = lambda *v: plain(*paler.get(v, v))
    images, fill = warden_bake.bake(c, obs, size, OUT, "warden_blades", W.BUDS, BLADES, warden_bake.sources())
    warden_bake.rgb = plain
    area = sum(f.area for o in obs.values() for f in o.data.polygons)
    print(f"set atlas {size}: {fill:.0%} full, {size * math.sqrt(fill / area):.0f} texels a stud")
    mat = pbr.pbr_material("warden_blades", images)
    for part, o in obs.items():
        o.data.materials.clear()
        o.data.materials.append(mat)
        for f in o.data.polygons:
            f.material_index = 0
    for im in images.values():
        im.pack()
    copies = []
    for part, o in obs.items():
        o.name = part + "_design"
        me = o.data.copy()
        me.transform(W.TO_EXPORT)
        ob = bpy.data.objects.new(f"HW_{part}_warden", me)
        bpy.context.scene.collection.objects.link(ob)
        copies.append(ob)
    pbr.select(copies)
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(OUT, "NightWardenBlades.fbx"), use_selection=True, object_types={"MESH"}, global_scale=1.0,
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
        use_mesh_modifiers=True, mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False,
        bake_anim=False, path_mode="STRIP")
    for ob in copies:
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    # the blend holds them in kit space under the game's names, for night_blades_look.py
    for part, o in obs.items():
        o.name = f"HW_{part}_warden"
    with open(os.path.join(OUT, "meta.json"), "w", newline="\n") as f:
        json.dump(m, f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "warden.blend"), compress=True)
