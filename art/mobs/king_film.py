"""python3 art/mobs/king_film.py [clip ...] [--frames 30:50:2] [--size 300]

Twelve frames of each stored clip (art/mobs/king.py writes them) from the side and from the front, on a one stud grid:
art/out/review/creatures/antler_king_anim/<clip>.jpg. Red times are the server's blows. In place: the server moves him."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.join(HERE, "..", "out")


def inside(args):
    import bpy
    from mathutils import Matrix, Vector
    import look
    import skeleton as S
    opt = lambda n, d: args[args.index(n) + 1] if n in args else d
    names = []
    for a in args:
        if a.startswith("--"):
            break
        names.append(a)
    folder = os.path.join(ROOT, "creatures", "antler_king")
    bpy.ops.wm.open_mainfile(filepath=os.path.join(folder, "antler_king.blend"))
    with open(os.path.join(folder, "antler_king.rig.json")) as f:
        card = json.load(f)
    skeleton = S.Skeleton([(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]])
    with open(os.path.join(HERE, "work", "antler_king.clips.json")) as f:
        clips = json.load(f)
    look.stage()
    look.SHOTS = os.path.join(ROOT, "review", "creatures", "antler_king_anim")
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 6
    objects = {o.name: o for o in s.objects if o.type == "MESH" and o.name in card["parts"]}
    for o in list(s.objects):
        if o.type == "MESH" and o.name not in card["parts"] and o.name.lower() not in ("floor", "ground", "plane"):
            o.hide_render = True
    middle = {}
    for part, o in objects.items():
        co = [v.co for v in o.data.vertices]
        middle[part] = Vector([(min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3)])
    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    verts, faces = [], []
    for i in range(-16, 17):
        for a, b in ((0, 1), (1, 0)):
            w = 0.05 if i % 4 == 0 else 0.02
            q = [(i - w, -16), (i + w, -16), (i + w, 16), (i - w, 16)]
            n = len(verts)
            verts += [(p[a], p[b], 0.006) for p in q]
            faces.append((n, n + 1, n + 2, n + 3))
    me = bpy.data.meshes.new("grid")
    me.from_pydata(verts, [], faces)
    me.materials.append(look.plain("line", (.22, .28, .2)))
    s.collection.objects.link(bpy.data.objects.new("grid", me))
    cam = look.camera((0, 0, 1), 0, 0, 10)
    cu = bpy.data.curves.new("label", "FONT")
    label = bpy.data.objects.new("label", cu)
    label.parent = cam
    s.collection.objects.link(label)
    cu.materials.append(look.plain("ink", (0.02, 0.02, 0.02)))
    cu.materials.append(look.plain("hot", (0.9, 0.12, 0.0), True))
    label.visible_shadow = False
    size = int(opt("--size", 300))
    for name in names or clips:
        raw = clips[name]
        last = round(raw["length"] * 60)
        hits = sorted({round(t * 60) for n, t in raw["marks"].items() if n.startswith("hit")})
        marks = {}
        for n, t in raw["marks"].items():
            if n != "stride":
                marks.setdefault(round(t * 60), []).append(n)
        if "--frames" in args:
            p = [int(x) for x in opt("--frames", "").split(":")]
            frames = list(range(p[0], min(p[1], last) + 1, p[2] if len(p) > 2 else 1))
        else:
            loop = name in S.LOOPS or name == "sleep" or name.startswith("turn")
            frames = [round(last * i / (12 if loop else 11)) for i in range(12)]
            # the blows are always among them
            want = hits + ([round(raw["marks"]["release"] * 60)] if "release" in raw["marks"] else [])
            for h in want:
                if h not in frames:
                    free = [i for i in range(1, 11) if frames[i] not in want]
                    frames[min(free, key=lambda i: abs(frames[i] - h))] = h
            frames.sort()
        leap = name in ("attack_leap", "attack_rear")
        rows = {v: [] for v in ("side", "front")}
        for f in frames:
            turns, _ = S.replay(raw, f, skeleton.names)
            parts = skeleton.pose(turns)
            for part, o in objects.items():
                cf = parts[part]
                m = M @ Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1))) @ M.inverted()
                o.matrix_world = Matrix.Translation(m @ middle[part]) @ m.to_3x3().to_4x4() @ Matrix.Translation(-middle[part])
            for v in rows:
                reach = 29 if leap else 25
                turn, down, tall = {"side": (-90, 5, 9.5 if leap else 7.6), "front": (-16, 9, 10 if leap else 8.2)}[v]
                look.camera((0, -2.2, tall) if v == "side" else (2.2, -1, tall), turn, down, 60, ortho=reach)
                cu.body = f"{f / 60:.2f} " + " ".join(marks.get(f, []))
                cu.size = reach * 0.05
                label.location = (-reach * 0.47, reach * 0.42, -5)
                label.matrix_parent_inverse = Matrix()
                for sp in cu.body_format:
                    sp.material_index = 1 if f in hits else 0
                rows[v].append(look.shoot(size, size))
        out = [rows[v][i:i + 6] for v in rows for i in range(0, len(frames), 6)]
        look.sheet(out, f"{name}.jpg")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        import build
        build.blender(os.path.abspath(__file__), sys.argv[1:])
