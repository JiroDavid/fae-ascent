"""python3 art/armour/build.py [--fast] [--only astral_knight]
Models the armours of models.py, paints all of them into one atlas and writes
  art/out/armour/Armour.fbx, Armour.png     to upload
  art/out/armour/points.json                the triangles of every piece, for clip_check.py
  src/shared/Data/ArmourMeshes.luau         where every piece sits; the two asset ids stay as they are
  art/armour/renders/<armour>.png, sheet.jpg
--fast skips the bake of light and shade; --only builds one or two to look at and writes nothing else."""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "mobs")]
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "art", "out", "armour")
DATA = os.path.join(ROOT, "src", "shared", "Data", "ArmourMeshes.luau")
SHOTS = os.path.join(HERE, "renders")
ATLAS, LIMIT = 1024, 2800


def inside(args):
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Matrix

    import kit
    import look
    import models
    from kit import Body, rgb
    from models import ARMOURS, REST, UNDER, paint

    bpy.ops.wm.read_factory_settings(use_empty=True)
    only = args[args.index("--only") + 1].split(",") if "--only" in args else list(ARMOURS)
    kit.OUT = OUT
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    b = Body("Armour", 1)
    away = {}
    parts = {n: [] for n in only}
    for i, name in enumerate(only):
        for j, part in enumerate(REST):
            # every limb far from the next, so the bevel never sees a neighbour
            away[f"{name}__{part}"] = np.array((i * 40 + j * 6.0, 0, 0))

        def add(part, mat, shape, smooth=40):
            v, f = shape
            key = f"{name}__{part}"
            if part not in parts[name]:
                parts[name].append(part)
            b.add(key, f"{name}.{mat}", ([tuple(np.array(p) + away[key]) for p in v], f), smooth)
        ARMOURS[name](add)
    # chest and thighs are what everybody looks at
    b.dense = {k: (1.25 if k.endswith("UpperTorso") else 1) for k in b.parts}
    b.build(ATLAS)
    if "--fast" in args:
        flat = np.ones((ATLAS, ATLAS, 3), np.float32)
        flat[..., 1] = 0
        b.shade_bake = lambda: flat
    names = list(b.objects)

    def painter(c):
        out = np.zeros_like(c.P)
        for w, key in enumerate(names):
            name, part = key.split("__")
            for i, m in enumerate(b.mats):
                on = (c.part == w) & (c.kind == i)
                if on.any():
                    out[on] = paint(name, part, m.split(".")[1], c.P[on] - away[key], c.N[on], c.ao[on], c.edge[on], c.tight[on])
        return out
    b.paint(painter)

    # back onto the body, and the right side out of the left one
    for key, o in b.objects.items():
        o.data.transform(Matrix.Translation(tuple(-away[key])))
    done = dict(b.objects)
    for key, o in b.objects.items():
        name, part = key.split("__")
        twin = part.replace("Left", "Right")
        if part.startswith("Left") and twin not in parts[name]:
            me = o.data.copy()
            me.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
            me.flip_normals()
            c = bpy.data.objects.new(f"{name}__{twin}", me)
            bpy.context.scene.collection.objects.link(c)
            done[c.name] = c
    bad = 0
    entries, points = {}, {}
    for name in only:
        mine = {k.split("__")[1]: o for k, o in done.items() if k.startswith(name + "__")}
        n = {p: len(o.data.polygons) for p, o in mine.items()}
        bad += sum(n.values()) > LIMIT
        print(f"mob {name}: {sum(n.values())} triangles in {len(n)} pieces, " + ", ".join(f"{p} {k}" for p, k in n.items()))
        for p, o in mine.items():
            co = np.array([v.co for v in o.data.vertices])
            lo, hi = co.min(0), co.max(0)
            m, d = (lo + hi) / 2, hi - lo
            entries.setdefault(name, []).append((p, (-m[0], m[2], m[1]), (d[0], d[2], d[1])))
            points.setdefault(name, {})[p] = {"v": [[round(float(-v[0]), 3), round(float(v[2]), 3), round(float(v[1]), 3)] for v in co],
                                              "t": [list(f.vertices) for f in o.data.polygons]}
    print(f"mob atlas {b.fill:.0%} full")
    if bad:
        print(f"!! {bad} over {LIMIT} triangles")
    if "--only" not in args:
        b.select(list(done.values()))
        b.fbx("Armour.fbx")
        with open(os.path.join(OUT, "points.json"), "w") as f:
            json.dump(points, f)
        data(entries, {n: UNDER[n] for n in only})

    # ---- pictures on a grey player
    look.stage(sun=2.7, sky=.8, ground=False, back=(.60, .62, .66))
    bodies = {}
    hair = look.plain("hair", (.045, .035, .035))
    skin = look.plain("skin", (.78, .53, .38))
    lin = lambda h: tuple(float(x) ** 2.2 for x in rgb(h))
    for name in only:
        shirt, pants = (look.plain(name + str(i), lin(h)) for i, h in enumerate(UNDER[name]))
        out = []
        for part, (c, h) in REST.items():
            verts, faces = models.box((h[0] * 2, h[1] * 2, h[2] * 2), .03)
            if part == "Head":
                verts, faces = models.lathe([(.44, -.59), (.58, -.44), (.58, .44), (.44, .59)], 20)
            me = bpy.data.meshes.new("body")
            me.from_pydata([(v[0] + c[0], v[1] + c[1], v[2] + c[2]) for v in verts], [], faces)
            o = bpy.data.objects.new("body_" + part, me)
            me.materials.append(skin if part == "Head" or "Hand" in part else pants if "Leg" in part or "Foot" in part or part == "LowerTorso" else shirt)
            bpy.context.scene.collection.objects.link(o)
            out.append(o)
        for (v, f), mat in ((models.lathe([(.60, .16), (.65, .30), (.60, .56), (.30, .72), (0, .74)], 14), hair), (models.box((.10, .02, .15), 0), hair)):
            for sx in ((1, -1) if len(v) == 8 else (0,)):
                me = bpy.data.meshes.new("hair")
                me.from_pydata([(p[0] + sx * .20, p[1] + (-.585 if sx else .05), p[2] + 4.867) for p in v], [], f)
                me.materials.append(mat)
                o = bpy.data.objects.new("hair", me)
                bpy.context.scene.collection.objects.link(o)
                out.append(o)
        bodies[name] = out
    s = bpy.context.scene
    for name in only:
        for n in only:
            for o in bodies[n] + [o for k, o in done.items() if k.startswith(n + "__")]:
                o.hide_render = n != name
        row = []
        for turn in (0, 90, 180, 28):
            look.camera((0, 0, 2.72), turn, 6, 60, ortho=6.3)
            row.append(look.shoot(560, 760))
        look.camera((0, -.2, 3.55), 24, 8, 60, ortho=2.9)
        row.append(look.shoot(560, 760))
        look.SHOTS = SHOTS
        look.sheet([row], name)
    if bad:
        sys.exit(1)


def data(entries, under):
    was = open(DATA).read() if os.path.exists(DATA) else ""
    ids = {k: (re.search(rf"{k} = (\d+)", was) or [0, "0"])[1] for k in ("MODEL", "TEXTURE")}
    n = lambda v: "{ " + ", ".join(f"{float(x):.4f}".rstrip("0").rstrip(".").replace("-0,", "0,") for x in v) + " }"
    c = lambda h: "{ " + ", ".join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4)) + " }"
    out = ["--!strict", "-- generated by art/armour/build.py: what the armours of Data/Items look like, one stiff mesh for each body part.",
           "-- MODEL is the asset of art/out/armour/Armour.fbx (meshes <armour>__<part>), TEXTURE the image Armour.png, the one colour",
           "-- map of all four. 0 is not uploaded yet, then armour cannot be seen. at and size are studs in the body space of NpcKitData;",
           "-- shirt and pants are the colours of the body below",
           "export type Piece = { part: string, at: { number }, size: { number } }",
           "export type Suit = { shirt: { number }, pants: { number }, pieces: { Piece } }", "return {",
           f"\tMODEL = {ids['MODEL']},", f"\tTEXTURE = {ids['TEXTURE']},", "\tsuits = {"]
    for name, pieces in entries.items():
        out += [f"\t\t{name} = {{", f"\t\t\tshirt = {c(under[name][0])},", f"\t\t\tpants = {c(under[name][1])},", "\t\t\tpieces = {"]
        out += [f'\t\t\t\t{{ part = "{p}", at = {n(m)}, size = {n(d)} }},' for p, m, d in pieces]
        out += ["\t\t\t},", "\t\t},"]
    out += ["\t} :: { [string]: Suit },", "}"]
    with open(DATA, "w", newline="\n") as f:
        f.write("\n".join(out) + "\n")


def contact():
    from PIL import Image
    ims = [Image.open(os.path.join(SHOTS, n + ".png")).convert("RGB") for n in ("street_wanderer", "shadow_rogue", "astral_knight", "celestial_coat") if os.path.exists(os.path.join(SHOTS, n + ".png"))]
    w = max(i.width for i in ims)
    out = Image.new("RGB", (w, sum(i.height for i in ims)))
    y = 0
    for i in ims:
        out.paste(i, (0, y))
        y += i.height
    out.save(os.path.join(SHOTS, "sheet.jpg"), quality=90)


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        import importlib.util
        spec = importlib.util.spec_from_file_location("mobbuild", os.path.join(HERE, "..", "mobs", "build.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        try:
            m.blender(os.path.abspath(__file__), sys.argv[1:])
        finally:
            contact()
