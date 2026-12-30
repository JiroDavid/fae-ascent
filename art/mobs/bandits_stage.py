"""Pictures of the road band. Poses come from art/combat/r6/bandits6.py --frames.

    python3 art/mobs/bandits_stage.py [--round N] [--only sil,sheet,film] [--kinds road_cutter] [--clips idle,walk]

sil: black at 40 studs, as a 1080p screen shows it, and twice that. sheet: near, day and night. film: every clip."""
import json
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
REVIEW = os.path.join(ROOT, "art", "out", "review", "bandits")
BLEND = os.path.join(ROOT, "art", "out", "creatures", "bandits", "bandits.blend")
NAMES = {"road_cutter": "Road Cutter", "road_bowman": "Road Bowman", "band_captain": "Band Captain"}


def inside(args):
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector

    import bandits as M
    import look
    import stage

    def value(name, other=None):
        return args[args.index(name) + 1] if name in args else other

    only = value("--only", "sil,sheet").split(",")
    kinds = value("--kinds", ",".join(M.KINDS)).split(",")
    wanted = value("--clips", "").split(",") if "--clips" in args else None
    tag = f"_round{value('--round')}" if "--round" in args else ""
    os.makedirs(REVIEW, exist_ok=True)
    stage.REVIEW = REVIEW
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH" or o.name.split("_")[0] not in M.GROW:
            bpy.data.objects.remove(o)
    bodies = {kind: {o.name.split("_", 1)[1]: o for o in bpy.context.scene.objects if o.name.startswith(who + "_")}
              for kind, who in M.KINDS.items()}
    films = {}
    for kind in kinds:
        with open(os.path.join(ROOT, "art", "out", "bandits", f"frames_{kind}.json")) as f:
            films[kind] = json.load(f)
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

    def matrices(kind, shot, shift=(0, 0, 0)):
        who = M.KINDS[kind]
        k = M.GROW[who]
        lift = Matrix.Translation((shift[0], shift[1], 3 * k + shift[2]))
        out = {}
        for part, (p, x, y, z) in shot["parts"].items():
            cf = Matrix(((x[0], y[0], z[0], p[0] * k), (x[1], y[1], z[1], p[1] * k), (x[2], y[2], z[2], p[2] * k), (0, 0, 0, 1)))
            mid = M.BLOCKS[part][0] if part in M.BLOCKS else M.EXTRA[who][part][1] or (0, 0, 0)
            out[part] = lift @ swap @ cf @ swap @ Matrix.Translation(-Vector(mid) * k)
        return out

    def show(only_kinds):
        for kind, parts in bodies.items():
            for o in parts.values():
                o.hide_render = kind not in only_kinds

    def wear(kind, shot, shift=(0, 0, 0), turn=0.0):
        spin = Matrix.Rotation(math.radians(turn), 4, "Z")
        for part, m in matrices(kind, shot).items():
            bodies[kind][part].matrix_world = Matrix.Translation(shift) @ spin @ m

    def pose(kind, name, i=0):
        frames = films[kind][name]["frames"]
        return frames[min(i, len(frames) - 1)]

    def at_mark(kind, name, t):
        return min(films[kind][name]["frames"], key=lambda s: abs(s["t"] - t))

    def camera(eye, target, fov_deg, w, h):
        cam = bpy.data.objects.new("far", bpy.data.cameras.new("far"))
        bpy.context.scene.collection.objects.link(cam)
        cam.location = eye
        cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        cam.data.sensor_fit = "VERTICAL"
        cam.data.angle = math.radians(fov_deg)
        bpy.context.scene.camera = cam
        return cam

    def sil():
        stage.studio(False)
        show(kinds)
        black = look.plain("black", (0.0, 0.0, 0.0))
        kept = {o: list(o.data.materials) for parts in bodies.values() for o in parts.values()}
        for o in kept:
            o.data.materials.clear()
            o.data.materials.append(black)
        for o in list(bpy.context.scene.collection.objects):
            if o.name.startswith("ground"):
                o.hide_render = True
        world = bpy.context.scene.world
        bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value, bg.inputs[1].default_value = (0.62, 0.66, 0.70, 1), 1.0
        # a 1080p screen with a 70 degree camera, the player 40 studs off: a strip of its middle
        rows = []
        looks = (("on guard", "ready", 0.0, 0), ("on guard, 45 degrees", "ready", 0.0, 45), ("from the side", "ready", 0.0, 90),
                 ("at ease", "idle", 0.0, 20), ("walking", "walk", 0.2, -60), ("winding up", None, None, 30))
        wind = {"road_cutter": ("attack_string", .3), "road_bowman": ("attack_aimed", .8), "band_captain": ("attack_cleave", .9)}
        for title, name, t, turn in looks:
            for i, kind in enumerate(kinds):
                clip, when = (name, t) if name else wind[kind]
                wear(kind, at_mark(kind, clip, when), ((i - (len(kinds) - 1) / 2) * 11, 0, 0), turn)
            camera((0, -40, 6), (0, 0, 3.4), 70 * 300 / 1080, 1000, 300)
            rows.append([stage.titled(look.shoot(1000, 300), f"40 studs, 1:1 of 1080p: {title}")])
            camera((0, -40, 6), (0, 0, 3.6), 70 * 200 / 1080, 1000, 300)
            rows[-1].append(stage.titled(look.shoot(1000, 300), "the same, 1.5 times"))
        stage.save([[stage.caption("cutter          bowman          captain", 2000, 50)]] + rows, "silhouettes" + tag)
        for o, mats in kept.items():
            o.data.materials.clear()
            for m in mats:
                o.data.materials.append(m)

    def near():
        for night in (False, True):
            stage.studio(night)
            rows = []
            for kind in kinds:
                show([kind])
                row = []
                for turn, down, name, t in ((35, 8, "ready", 0), (90, 4, "ready", 0), (180, 6, "ready", 0), (-35, 8, "idle", 0)):
                    wear(kind, at_mark(kind, name, t))
                    bpy.context.view_layer.update()
                    stage.frame(stage.corners(list(bodies[kind].values())), turn, down, 600, 700, 1.04)
                    row.append(stage.titled(look.shoot(600, 700), f"{NAMES[kind]}: {name}"))
                wear(kind, at_mark(kind, "idle", 0))
                bpy.context.view_layer.update()
                pts = stage.corners([bodies[kind]["Head"], bodies[kind]["Torso"]])
                stage.frame(pts, 22, 6, 600, 700, 1.02)
                row.append(stage.titled(look.shoot(600, 700), "near"))
                rows.append(row)
            stage.save(rows, ("night" if night else "near") + tag)

    def film():
        stage.studio(False)
        bpy.context.scene.eevee.taa_render_samples = 6
        for kind in kinds:
            show([kind])
            names = [n for n in films[kind] if not wanted or n in wanted]
            for page in range(0, len(names), 9):
                rows = []
                for name in names[page:page + 9]:
                    shots = films[kind][name]["frames"]
                    pick = [shots[round(i * (len(shots) - 1) / 11)] for i in range(12)]
                    every = []
                    for shot in pick:
                        wear(kind, shot)
                        bpy.context.view_layer.update()
                        every.append(stage.corners(list(bodies[kind].values())))
                    stage.frame(np.concatenate(every), -55, 10, 260, 260, 1.0)
                    row = []
                    for i, shot in enumerate(pick):
                        wear(kind, shot)
                        tile = look.shoot(260, 260)
                        row.append(stage.titled(tile, f"{name} {shot['t']:.2f}" if i == 0 else f"{shot['t']:.2f}"))
                    rows.append(row)
                stage.save(rows, f"{kind}_clips_{page // 9 + 1}" if not wanted else f"{kind}_some")

    if "sil" in only:
        sil()
    if "sheet" in only:
        near()
    if "film" in only:
        film()
    # sheets are kept as jpg, a tenth of the size
    for name in os.listdir(REVIEW):
        if name.endswith(".png"):
            path = os.path.join(REVIEW, name)
            im = bpy.data.images.load(path)
            bpy.context.scene.render.image_settings.file_format = "JPEG"
            bpy.context.scene.render.image_settings.quality = 88
            bpy.context.scene.view_settings.view_transform = "Standard"
            im.save_render(path[:-4] + ".jpg", scene=bpy.context.scene)
            bpy.data.images.remove(im)
            os.remove(path)


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        import build
        build.blender(os.path.abspath(__file__), sys.argv[1:])
