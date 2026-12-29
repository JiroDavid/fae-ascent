"""python3 art/mobs/film.py oni attack_swing [--every 6] [--frames 30:50] [--views play,side] [--size 300] [--travel]

Draws what the game will play (the stored clip on the finished model) as a strip: renders/<kind>_<clip>.jpg. Several
clips at once are fine. play is the player's view from behind his own camera, front is three-quarter. --all: every clip.
--black: only the warning and the blow of each attack, as silhouettes: renders/<kind>_contacts.jpg"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def inside(args):
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    import animate
    import look
    import skeleton as S
    opt = lambda n, d: args[args.index(n) + 1] if n in args else d
    kind = args[0]
    phase = next((a[2:] for a in args if a.startswith("--phase")), None)
    names = []
    for a in args[1:]:
        if a.startswith("--"):
            break
        names.append(a)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "work", kind + ".blend"))
    card, skeleton, clips = animate.load(kind, None if "--all" in args else names + [phase] * bool(phase))
    over = clips.pop(phase) if phase else None
    look.stage()
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 8
    objects = {o.name: o for o in s.objects if o.type == "MESH" and o.name in card["parts"]}
    middle = {}
    for part, o in objects.items():
        co = [v.co for v in o.data.vertices]
        middle[part] = Vector([(min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3)])
    size, views = int(opt("--size", 280)), opt("--views", "front,side").split(",")
    tall = max(v.co.z for o in objects.values() for v in o.data.vertices)
    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for v in ("grid",):     # one-stud lines, so a sliding foot shows
        verts, faces = [], []
        g = 1 / card["scale"]
        for i in range(-12, 13):
            for a, b in ((0, 1), (1, 0)):
                w = 0.03 if i == 0 else 0.012
                q = [(i * g - w, -12 * g), (i * g + w, -12 * g), (i * g + w, 12 * g), (i * g - w, 12 * g)]
                n = len(verts)
                verts += [(p[a], p[b], 0.004) for p in q]
                faces.append((n, n + 1, n + 2, n + 3))
        me = bpy.data.meshes.new("grid")
        me.from_pydata(verts, [], faces)
        o = bpy.data.objects.new("grid", me)
        me.materials.append(look.plain("line", (.22, .28, .2)))
        s.collection.objects.link(o)
    cam = look.camera((0, 0, 1), 0, 0, 10)
    cu = bpy.data.curves.new("label", "FONT")
    label = bpy.data.objects.new("label", cu)
    label.parent = cam
    s.collection.objects.link(label)
    cu.materials.append(look.plain("ink", (0.02, 0.02, 0.02)))
    hot = look.plain("hot", (0.9, 0.12, 0.0), True)
    cu.materials.append(hot)
    label.visible_shadow = False
    contacts = {v: [] for v in views}
    if "--black" in args:
        black = look.plain("black", (0, 0, 0))
        for o in objects.values():
            o.data.materials[0] = black
    for name, raw in clips.items():
        last = round(raw["length"] * 60)
        hits = {round(t * 60) for n, t in raw["marks"].items() if n.startswith("hit")}
        marks = {}
        for n, t in raw["marks"].items():
            if n != "stride":
                marks.setdefault(round(t * 60), []).append(n)
        if "--frames" in args:
            p = [int(x) for x in opt("--frames", "").split(":")]
            frames = list(range(p[0], min(p[1], last) + 1, p[2] if len(p) > 2 else 1))
        else:
            every = int(opt("--every", max(3, round(last / 13))))
            frames = sorted(set(range(0, last + 1, every)) | hits | {f + d for f in hits for d in (-3, 3)} | {last})
        if "--black" in args:
            # the warning, half way through it, and the blow
            go = raw["marks"]["release"] * 60
            frames = [round(go * .75)] + (sorted(hits) or [round(go) + 8])
        rows = {v: [] for v in views}
        high = max(raw["root"][2::4]) / 1000
        for f in frames:
            turns, squash = S.replay(raw, f, skeleton.names)
            if over and "own" not in raw["marks"]:
                late = S.replay(over, f % round(over["length"] * 60), skeleton.names)[0]
                turns.update({n: late[n] for n in over["joints"]})
            parts = skeleton.pose(turns)
            for part, o in objects.items():
                cf = parts[part]
                m = M @ Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1))) @ M.inverted()
                # like MobBody.place: the part grows along its own axes, its middle moves towards the ground
                sq = Matrix.Diagonal((squash[0], squash[2], squash[1], 1))
                o.matrix_world = Matrix.Translation(sq @ (m @ middle[part])) @ m.to_3x3().to_4x4() @ sq @ Matrix.Translation(-middle[part])
            for v in views:
                reach = tall * float(opt("--zoom", 1.75 if "attack" in name or name in ("launched", "death", "slammed", "downed", "rise") else 1.4))
                if high > 1.5:
                    reach = tall * 1.35 + high
                turn, down, up = {"front": (30, 10, .42), "side": (-90, 6, .42), "left": (90, 6, .42), "far": (8, 14, .42), "play": (8, 16, .42), "back": (180, 10, .42), "top": (0, 86, .3)}[v]
                look.camera((0, 0, reach * .42 if high > 1.5 else tall * up), turn, down, 60, ortho=reach)
                cu.body = f"{f / 60:.2f} " + " ".join(marks.get(f, []))
                cu.size = reach * 0.055
                label.location = (-reach * 0.48, reach * 0.43, -5)
                label.matrix_parent_inverse = Matrix()
                for sp in cu.body_format:
                    sp.material_index = 1 if f in hits else 0
                rows[v].append(look.shoot(size, size))
        if "--black" in args:
            for v in views:
                contacts[v] += rows[v]
            continue
        cols = int(opt("--cols", 9))
        out = []
        for i in range(0, len(frames), cols):
            for v in views:
                out.append(rows[v][i:i + cols])
        look.sheet(out, f"{kind}_{name}.jpg")
    if "--black" in args:
        look.sheet(list(contacts.values()), f"{kind}_contacts.jpg")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        import build
        build.blender(os.path.abspath(__file__), sys.argv[1:])
