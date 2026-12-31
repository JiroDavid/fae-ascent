"""Umbrella and fan, closed and open, wood / iron / fae (the pipeline of art/held_weapons.py: one 512 colour map a mesh,
small Glow meshes on fae) and the warden boss set (the pipeline of art/weapons/warden_set.py: one PBR atlas).

    python3 art/weapons/night_soft.py std [--bake] [--export]     wood, iron, fae
    python3 art/weapons/night_soft.py warden [--fast]             the boss set
    python3 art/weapons/night_soft.py json                        writes art/weapons/night_soft.json from the metas
Writes art/weapons/out/night_soft/. Nothing is uploaded. Pictures: art/weapons/night_soft_look.py."""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out", "night_soft")
sys.path[:0] = [os.path.join(ART, "mobs"), ART, HERE]
TIERS = ("wood", "iron", "fae")
PARTS = ("umbrella", "umbrella_open", "fan", "fan_open")


def std(args):
    import bpy
    import held_weapons as H
    import kit_bake
    import kit_check
    import night_soft_geo as G
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coll = bpy.data.collections.new("night_soft")
    bpy.context.scene.collection.children.link(coll)
    M, made, bad = {}, {}, 0
    for tier in TIERS:
        for pc in G.build_tier(tier):
            objs = H.make(pc, coll)
            made[pc.name] = objs
            fl = kit_check.floating(objs, grounded=False)
            for ob in objs:
                rep = kit_check.report(ob, grounded=False, alone=False)
                print("CHECK", ob.name, rep["tris"], "inside_out", rep["inside_out"], "coplanar", rep["coplanar_pairs"],
                      "floating", "ok" if fl.get("ok") else (fl.get("groups"), [(f["object"], f["bbox"]) for f in fl["floating_top"][:3]]))
                if rep["coplanar_pairs"]:
                    print("CHECK COPLANAR", ob.name, [d.get("at") or d for d in rep["coplanar_top"][:3]])
                bad += rep["inside_out"] > 0
            bad += not fl.get("ok")
    print("CHECK BAD", bad)
    M = H.meta(made)
    for name, objs in made.items():
        for ob in objs:
            lo, hi = H.bounds(ob)
            mean = sum((v.co for v in ob.data.vertices), H.Vector()) / len(ob.data.vertices) - (lo + hi) / 2
            M[ob.name]["mean"] = [round(x, 4) for x in H.roblox(mean)]
    if "--bake" in args:
        for name, objs in made.items():
            r = kit_bake.bake(objs[0], os.path.join(OUT, f"{name}.png"), res=512, samples=24, ao_distance=0.5,
                              bevel_radius=0.03)
            M[name].update({k: r[k] for k in ("texels_per_stud", "uv_fill")})
            print("CHECK BAKE", name, r["texels_per_stud"], r["uv_fill"], r["seconds"])
    if "--export" in args:
        for ob in coll.objects:
            ob.data.transform(H.TO_EXPORT)
        bpy.ops.object.select_all(action="DESELECT")
        for ob in coll.objects:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = coll.objects[0]
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "NightSoft.fbx"), use_selection=True, object_types={"MESH"},
            global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
            bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_triangles=True,
            colors_type="NONE", add_leaf_bones=False, bake_anim=False, path_mode="AUTO", embed_textures=False)
        for ob in coll.objects:
            ob.data.transform(H.TO_EXPORT.inverted())
        print("CHECK FBX NightSoft.fbx")
    with open(os.path.join(OUT, "meta.json"), "w") as f:
        json.dump(M, f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "night_soft.blend"), compress=True)


# ---------------------------------------------------------------- the warden set

def warden_parts(c, W, G):
    """Thorn-bound: Vaelith's root wood, old steel and red buds on the same two weapons."""
    from mathutils import Vector
    V, TAU, lerp = Vector, math.tau, W.lerp

    def shell(part, mat, shape):
        c.mesh(part, mat, ([tuple(v) for v in shape[0]], shape[1]), 50)

    def handle(part):
        W.spin(c, part, "root", [(.11, -.8), (.135, .7), (.12, 2.6), (.1, 4.75)], 9)
        W.grip(c, part, -.66, .66, .145, 5)
        W.bar(c, part, "root", [(0, 0, -.74), (-.02, 0, -1.26), (.2, 0, -1.44), (.5, 0, -1.33), (.66, 0, -1.0), (.55, 0, -.82)],
              [.14, .13, .11, .085, .06, .03], 7, 14)
        W.thorn(c, part, (.2, 0, -1.46), (.1, 0, -1), .26, .06)
        W.thorn(c, part, (.66, 0, -1.05), (1, 0, -.2), .22, .05)
        W.band(c, part, -.74, .19, .08, "bronze")
        W.root(c, part, W.coil(.72, 2.5, 1.5, .1, lambda z: .15), .065, .016, 201, 5, 24, 4, .17)
        # a tassel of wine cord
        W.spin(c, part, "veil", [(.05, -2.12), (.14, -2.06), (.1, -1.75), (.05, -1.54)], 8, (.2, 0, 0))
        W.spin(c, part, "wrap", [(.03, -1.58), (.03, -1.38)], 5, (.2, 0, 0))

    def crown(part):
        W.spin(c, part, "iron", [(.13, 4.66), (.27, 4.78), (.2, 4.92), (.1, 5.0)], 9)
        W.bud(c, part, (0, 0, 4.96), (0, 0, 1), .2)

    part = "umbrella_open"
    handle(part)
    crown(part)
    shell(part, "veil", G.dome(.07, 1.0, 6, .06, scallop=.2))
    shell(part, "leather", G.dome(.78, .985, 3, .03, lift=.045, scallop=.2))
    shell(part, "leather", G.dome(.78, .985, 3, .03, lift=-.07, scallop=.2))
    shell(part, "bronze", G.dome(.74, .775, 1, .03, lift=.05, scallop=.2))
    for k in range(G.RIBS):
        th = k / G.RIBS * TAU
        top = [G.canopy(th, lerp(.09, 1.0, i / 8)) + G.canopy_normal(th, lerp(.09, 1.0, i / 8)) * .025 for i in range(9)]
        W.bar(c, part, "root", [tuple(q) for q in top], [.085, .07, .05, .045], 6, 16)
        under = G.rib_path(k, .09)
        W.bar(c, part, "iron", [tuple(q) for q in under], [.045, .04], 5, 12)
        rim = G.canopy(th, 1.0)
        out = V((math.cos(th), math.sin(th), 0))
        W.thorn(c, part, tuple(rim - out * .06), tuple(out + V((0, 0, -.25))), .62, .1)
        W.thorn(c, part, tuple(top[5]), tuple(out * .3 + V((0, 0, 1))), .24, .055)
        W.bar(c, part, "iron", [(.14 * math.cos(th), .14 * math.sin(th), 2.75), tuple(under[6])], [.035, .03], 5, 6)
        if k % 2 == 0:
            W.bud(c, part, tuple(rim + V((0, 0, -.1))), (math.cos(th) * .2, math.sin(th) * .2, -1), .11)
    W.band(c, part, 2.75, .24, .11, "bronze")

    part = "umbrella"
    handle(part)
    crown(part)
    W.rings(c, part, "veil", G.furled_shell(0, 1.0, 16), 50)
    W.rings(c, part, "leather", G.furled_shell(.015, .17, 3, lift=.035), 50)
    for k in range(G.RIBS):
        a = k / G.RIBS * TAU
        line = [tuple(G.furled(i / 14, a + G.TWIST * i / 14, .01)) for i in range(15)]
        W.bar(c, part, "root", line, [.075, .062, .05, .03], 6, 22)
        out = V((math.cos(a), math.sin(a), 0))
        base = G.furled(.03, a)
        W.thorn(c, part, tuple(base), tuple(out * .75 + V((0, 0, -.68))), .66, .11)
        if k % 2 == 0:
            W.thorn(c, part, tuple(G.furled(.52, a + G.TWIST * .52)), tuple(G.furled(.52, a + G.TWIST * .52).normalized() + V((0, 0, .5))), .24, .06)
    W.root(c, part, W.coil(1.55, 3.9, 1.6, .3, lambda z: G.bud_radius((z - G.Z0) / (G.Z1 - G.Z0)) + .03), .07, .02, 202, 6, 28, 3, .2)
    W.band(c, part, 1.3, .27, .1, "bronze")
    W.bud(c, part, (.5, -.14, 2.2), (.8, -.4, .45), .12)
    W.bud(c, part, (-.34, .24, 3.1), (-.7, .6, .4), .09)

    for is_open in (False, True):
        part = "fan_open" if is_open else "fan"
        mid = (G.STICKS - 1) / 2
        step = G.SPREAD * 2 / (G.STICKS - 1)

        def placed(a, y):
            ca, sa = math.cos(a), math.sin(a)
            return lambda x, yy, z: (x * ca + (z - G.RIVET) * sa, y + yy, G.RIVET - x * sa + (z - G.RIVET) * ca)

        def leaf(at, mat, outline, thick):
            n = len(outline)
            verts = [at(x, -thick / 2, z) for x, z in outline] + [at(x, thick / 2, z) for x, z in outline]
            faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
            faces += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
            c.mesh(part, mat, (verts, faces), 30)

        for i in range(G.STICKS):
            k = i - mid
            outer = i in (0, G.STICKS - 1)
            a = math.radians((k * step if outer else k * G.LEAF_STEP) if is_open else k * .35)
            y = k * (.02 if is_open else .056)
            at = placed(a, y)
            if outer:
                s = -1 if i == 0 else 1
                wide = 1 if is_open else 1.25
                outline = ((-.11, -.55), (.11, -.55), (.13, .6), (.11, 1.6), (.22, 2.45), (.16, 2.9), (.0, 3.4), (-.11, 2.8), (-.11, .6))
                leaf(at, "nightsteel", [(x * s * wide, G.guard_z(z) + (.06 if z > 3 else 0)) for x, z in outline], .11)
                edge = ((.06, 1.5), (.13, 1.6), (.3, 2.42), (.22, 2.9), (.01, 3.43), (.12, 2.8), (.13, 2.4))
                leaf(at, "nightedge", [(x * s * wide, G.guard_z(z) + (.06 if z > 3 else 0)) for x, z in edge], .07)
                for yy in (-.08, .08):
                    W.bar(c, part, "root", [at(0, yy, .5), at(.09 * s, yy, 1.15), at(-.02 * s, yy, 1.8), at(.13 * s, yy, 2.4)],
                          [.07, .055, .04, .015], 5, 14)
                for z, long in ((1.45, .34), (2.0, .28)):
                    W.thorn(c, part, at(.1 * s, 0, z), tuple(V(at(s, 0, .55)) - V(at(0, 0, 0))), long, .065)
                continue
            half = .37 if is_open else .2
            r0, r1 = G.LEAF_FOOT, G.TIP if is_open else G.TIP + .1 - .07 * abs(k)
            W.bar(c, part, "root", [at(0, 0, G.RIVET - .1), at(.02, 0, .9), at(0, 0, r0 + .3)], [.065, .05, .04], 6, 8)
            jag = G.quill(r0, r1, half)
            jag = [(x * (1.1 if j % 2 else .9), z) if 2 < j < len(jag) - 3 and x else (x, z) for j, (x, z) in enumerate(jag)]
            leaf(at, "string", jag, .032)
            leaf(at, "veil", G.quill(r0, r1 + .05, half, .55, 8), .048)
            for side in (-1, 1):
                W.bar(c, part, "root", [at(0, side * .028, r0), at(0, side * .028, r1 - .4)], [.032, .012], 4, 5)
            W.thorn(c, part, at(0, 0, r1), tuple(V(at(0, 0, 1)) - V(at(0, 0, 0))), .2, .045)
        if is_open:
            for R, mat, rad in ((.5, "root", .055), (.78, "bronze", .035)):
                pts = [(math.sin(math.radians(q)) * R, 0, G.RIVET + math.cos(math.radians(q)) * R)
                       for q in (lerp(-G.SPREAD, G.SPREAD, j / 12) for j in range(13))]
                W.bar(c, part, mat, pts, [rad, rad * 1.2, rad], 6, 30)
        else:
            W.band(c, part, 1.45, .31, .07, "bronze")
        W.spin(c, part, "root", [(.13, -.6), (.17, -.4), (.165, .42), (.12, .52)], 10, squash=1.3)
        W.grip(c, part, -.52, .42, .175, 4, 1.3)
        W.band(c, part, -.57, .22, .07, "bronze")
        W.spin(c, part, "iron", [(0, -.29), (.19, -.26), (.24, 0), (.19, .26), (0, .29)], 10, (0, 0, G.RIVET), (0, 1, 0))
        for yy in (-1, 1):
            W.bud(c, part, (0, yy * .27, G.RIVET), (0, yy, 0), .12)
        W.spin(c, part, "veil", [(.05, -1.55), (.15, -1.48), (.1, -1.1), (.05, -.82)], 8)
        W.spin(c, part, "wrap", [(.035, -.86), (.035, -.55)], 5)


def warden(args):
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    import night_soft_geo as G
    import warden_set as W
    pbr, bake = W.pbr, W.warden_bake
    rgb = pbr.rgb
    bpy.ops.wm.read_factory_settings(use_empty=True)
    W.BUDS.clear()
    c = pbr.Creature("WardenSoft", "warden", (0, 0, 0), (0, -1, 0))
    pbr.SURFACES["night"] = dict(pbr.SURFACES["forged"], rough=.55, metal=.35)
    for name, surface, colour in (
            ("nightsteel", "night", rgb(58, 64, 82)), ("nightedge", "night", rgb(146, 158, 180)),
            ("steel", "forged", W.STEEL), ("iron", "forged", W.IRON), ("bronze", "gold", W.BRONZE), ("gold", "gold", W.GOLD),
            ("root", "rootwood", W.WINE), ("leather", "leather", rgb(62, 42, 32)), ("wrap", "leather", rgb(34, 26, 24)),
            ("thorn", "horn", W.THORN), ("bud", "flesh", W.BUD), ("veil", "cloth", rgb(122, 40, 46)),
            ("string", "cloth", rgb(214, 204, 178)), ("heart", "wood", W.HEART), ("board", "wood", W.BOARD)):
        c.material(name, surface, colour)
    warden_parts(c, W, G)
    # apart for the bake, so the two states of a weapon do not shade each other
    off = {p: Vector((i * 14.0, 0, 0)) for i, p in enumerate(PARTS)}
    for part, pieces in c.parts.items():
        d = off[part]
        for q in pieces:
            q["shape"] = ([tuple(Vector(v) + d) for v in q["shape"][0]], q["shape"][1])
            if "path" in q:
                q["path"] = [tuple(Vector(v) + d) for v in q["path"]]
    buds = [(p, Vector(b) + off[p], w, long) for p, b, w, long in W.BUDS]
    obs = {}
    for part in PARTS:
        obs[part], _ = pbr.build_part(c, part, c.parts[part])
    size = 1024 if "--fast" in args else 2048
    W.unwrap(obs)
    images, fill = bake.bake(c, obs, size, OUT, "warden_soft", buds, PARTS, bake.sources())
    print("CHECK atlas", size, round(fill, 2))
    mat = pbr.pbr_material("warden_soft", images)
    meta = {}
    copies = []
    for part, o in obs.items():
        o.data.materials.clear()
        o.data.materials.append(mat)
        for f in o.data.polygons:
            f.material_index = 0
        o.data.transform(Matrix.Translation(-off[part]))
    meta = W.meta(obs)
    for part, o in obs.items():
        kind, _, state = part.partition("_")
        name = f"HW_{kind}_warden" + ("_open" if state else "")
        me = o.data.copy()
        me.transform(W.TO_EXPORT)
        o.name = part + "_design"
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        copies.append(ob)
        meta[name] = meta.pop(part)
        print("CHECK", name, meta[name]["tris"], meta[name]["size"])
    pbr.select(copies)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "NightSoftWarden.fbx"), use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_triangles=True,
        colors_type="NONE", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    for ob in copies:
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    for part, o in obs.items():
        kind, _, state = part.partition("_")
        o.name = f"HW_{kind}_warden" + ("_open" if state else "")
    with open(os.path.join(OUT, "meta_warden.json"), "w") as f:
        json.dump(meta, f, indent=1)
    for im in images.values():
        im.pack()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "night_soft_warden.blend"), compress=True)


# ---------------------------------------------------------------- the list for the lead

def listing():
    rel = os.path.relpath(OUT, os.path.dirname(ART)).replace("\\", "/")
    out = {"space": "kit space of held_weapons.py turned for Roblox: x = kit y, y = kit x, z = -kit z; the tip on -z",
           "note": "pivot and grip are the hand (0,0,0) in every mesh and both states; place a MeshPart at GRIP * CFrame.new(at). The fan sticks turn about a rivet 0.5 studs towards the tip, the same in both states",
           "meshes": {}}
    for meta_file, fbx in (("meta.json", "NightSoft.fbx"), ("meta_warden.json", "NightSoftWarden.fbx")):
        with open(os.path.join(OUT, meta_file)) as f:
            meta = json.load(f)
        for name, m in meta.items():
            row = {"file": f"{rel}/{fbx}", "size": m["size"], "at": m["at"], "tris": m["tris"], "mean": m.get("mean"),
                   "pivot": [0, 0, 0], "grip": [0, 0, 0],
                   "tip": [0, 0, round(m["at"][2] - m["size"][2] / 2, 4)]}
            if name.endswith("_Glow"):
                row["glow"] = True
            elif "warden" in name:
                have = lambda k: f"{rel}/warden_soft_{k}.png" if os.path.exists(os.path.join(OUT, f"warden_soft_{k}.png")) else None
                row["maps"] = {"color": have("colorglow") or have("color"), "normal": have("normal"),
                               "roughness": have("roughness"), "metalness": have("metalness"), "glow": have("glowmask")}
            else:
                row["maps"] = {"color": f"{rel}/{name}.png"}
            out["meshes"][name] = row
    with open(os.path.join(HERE, "night_soft.json"), "w", newline="\n") as f:
        json.dump(out, f, indent=1)
    print("wrote night_soft.json", len(out["meshes"]))


if __name__ == "__main__":
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        dict(std=std, warden=warden)[args[0]](args)
    elif sys.argv[1] == "json":
        listing()
    else:
        import importlib.util
        spec = importlib.util.spec_from_file_location("mobbuild", os.path.join(ART, "mobs", "build.py"))
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("CHECK", "!!", "set "))
        if sys.argv[1] == "warden":
            subprocess.run(["/mnt/e/tools/fae-py/bin/python3", os.path.join(ART, "mobs", "glow.py"), "../../weapons/out/night_soft"], check=True)
