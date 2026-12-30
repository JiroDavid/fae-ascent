"""The sheets and the posed attacks of the Assayer. stage.py poses four legs only, so this body has its own solver (the two
legged one of pose_biped.py, taught to start from a seated rest); the sheet, the close views and the light are stage.py's.

    python3 art/mobs/assayer_stage.py [--round N] [--only sheet,close,poses]"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build  # noqa: E402

# the frames that must read, taken from the clips themselves: (label, clip, mark or seconds)
FRAMES = (("seated idle", "idle", 0.0), ("pan drop: warning", "attack_pan_drop", "release"), ("pan drop: strike", "attack_pan_drop", "hit1"),
          ("beam sweep: warning", "attack_sweep", "release"), ("beam sweep: strike", "attack_sweep", "hit1"), ("counterweight: warning", "attack_counterweight", "release"),
          ("coin rain: warning", "attack_coins", "release"), ("verdict: warning", "attack_verdict", "release"), ("blind court", "attack_court", "release"),
          ("standing", "phase2", 0.0), ("posture broken, standing", "kneel2", 2.3), ("death", "death_full", 4.4))


# ---------------------------------------------------------------- the Witnesses

# name: (the arms' pitch about the shoulders, the head's (pitch, yaw), lean forward of the whole body)
WITNESS = {"waiting": (0, (0, 0), 0), "it turns its head": (0, (6, 42), 0), "strike: the thing raised": (-78, (-8, 0), -6), "strike: it falls": (-18, (18, 0), 17)}


def witness(kind, thing, pose, place, turn):
    """A Witness holding one thing, standing at place, its front turned to the compass angle turn. Returns its objects."""
    import bpy
    from mathutils import Matrix, Vector

    import assayer_witness as W
    path = os.path.join(HERE, "..", "out", "creatures", kind, kind + ".blend")
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = [n for n in src.objects if n in ("Body", "Head", "Arm", thing)]
    obs = {}
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
        obs[o.name.split(".")[0]] = o
    arms, (pitch, yaw), lean = WITNESS[pose]
    about = lambda p, m: Matrix.Translation(Vector(p)) @ m @ Matrix.Translation(-Vector(p))
    whole = Matrix.Translation(Vector(place)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ about((0, -1.3, .8), Matrix.Rotation(math.radians(lean), 4, "X"))
    obs["Body"].matrix_world = whole
    obs["Head"].matrix_world = whole @ about(W.NECK, Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(pitch), 4, "X"))
    arm = whole @ about(W.ARMS, Matrix.Rotation(math.radians(arms), 4, "X"))
    obs["Arm"].matrix_world = arm
    obs[thing].matrix_world = arm
    for n, o in obs.items():
        o.name = f"w_{thing}_{n}"
    return list(obs.values())


def witness_sheet(end):
    import bpy
    import numpy as np

    import assayer_witness as W
    import look
    import stage

    def clear():
        for o in list(bpy.context.scene.objects):
            if o.type == "MESH" and o.name.startswith("w_"):
                bpy.data.objects.remove(o)

    def shot(obs, turn, down, w, h, label, man=None):
        bpy.context.view_layer.update()
        pts = stage.corners(obs)
        if man:
            stage.stand(man, stage.beside(pts, turn), turn)
            pts = np.concatenate([pts, stage.man_points(man)])
        stage.frame(pts, turn, down, w, h)
        return stage.titled(look.shoot(w, h), label)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    rows = []
    for night in (False, True):
        stage.studio(night)
        man = stage.block_player()
        obs = []
        for i, thing in enumerate(W.THINGS):
            obs += witness("assayer_witness", thing, "waiting", ((i - 2.5) * 4.4, 0, 0), 0)
        rows.append([shot(obs, 14, 6, 3200, 900, "the six, night" if night else "the six", man)])
        clear()
    stage.studio(False)
    man = stage.block_player()
    row = []
    for pose in WITNESS:
        obs = witness("assayer_witness", "Hammer" if "strike" in pose else "Lamp", pose, (0, 0, 0), 0)
        row.append(shot(obs, 52, 8, 800, 900, pose, man))
        clear()
    rows.append(row)
    row = []
    man.hide_render = True
    for label, kind, turn, down in (("front", "assayer_witness", 0, 3), ("back", "assayer_witness", 180, 6), ("cracked", "assayer_witness_cracked", 16, 4)):
        if not os.path.exists(os.path.join(HERE, "..", "out", "creatures", kind, kind + ".blend")):
            continue
        obs = witness(kind, "Bell", "waiting", (0, 0, 0), 0)
        row.append(shot(obs, turn, down, 800, 900, label))
        clear()
    obs = witness("assayer_witness", "Balance", "waiting", (0, 0, 0), 0)
    bpy.context.view_layer.update()
    look.camera((0, -.5, 7.1), 24, 0, 80, ortho=3.0).data.sensor_fit = "AUTO"
    row.append(stage.titled(look.shoot(800, 900), "the head"))
    clear()
    rows.append(row)
    # play size: a player 64 px tall
    man.hide_render = False
    obs = []
    for i, thing in enumerate(W.THINGS):
        obs += witness("assayer_witness", thing, "waiting", ((i - 2.5) * 4.6, 0, 0), 0)
    bpy.context.view_layer.update()
    stage.stand(man, (-15.5, 0, 0), 0)
    cam = stage.frame(np.concatenate([stage.corners(obs), stage.man_points(man)]), 10, 8, 3200, 260)
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.ortho_scale = 3200 / (64 / stage.PLAYER)
    rows.append([stage.titled(look.shoot(3200, 260), "at play size")])
    stage.save([[stage.caption("The Witnesses, 8 studs: one body, six things", 3200, 60)]] + rows, "assayer_witness" + end)


def hall_sheet(end):
    """The Assayer on its seat with the six round the walls, as a player coming in would see them."""
    import bpy
    import numpy as np

    import assayer_witness as W
    import look
    import stage

    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, "assayer", "assayer.blend"))
    for o in list(bpy.context.scene.objects):
        if o.name == "Skirt" or o.name.startswith("Rubble"):
            bpy.data.objects.remove(o)
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for i, thing in enumerate(W.THINGS):
        side = -1 if i < 3 else 1
        k = i % 3
        obs += witness("assayer_witness", thing, "waiting", (side * (21.0 + k * 1.0), -6 - k * 11.0, 0), side * 34)
    row = []
    for night in (False, True):
        stage.studio(night)
        man = stage.block_player()
        stage.stand(man, (4.0, -38, 0), 180)
        look.camera((0, -6, 12.0), 0, 8, 112, fov=40).data.sensor_fit = "VERTICAL"
        row.append(stage.titled(look.shoot(1600, 900), "from the door, night" if night else "from the door"))
    stage.save([row], "assayer_hall" + end)


def save_jpg(rows, name, pad=(0.09, 0.09, 0.10)):
    """stage.save, written as a JPG."""
    import bpy
    import numpy as np

    import stage
    wide = max(sum(p.shape[1] for p in r) for r in rows)
    lines = []
    for r in rows:
        line = np.concatenate(r, 1)
        full = np.full((line.shape[0], wide, 3), pad, np.float32)
        x = (wide - line.shape[1]) // 2
        full[:, x:x + line.shape[1]] = line
        lines.append(full)
    img = np.concatenate(lines, 0)[::-1]
    h, w = img.shape[:2]
    im = bpy.data.images.new("sheet", w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = img
    im.pixels.foreach_set(px.ravel())
    os.makedirs(stage.REVIEW, exist_ok=True)
    path = os.path.join(stage.REVIEW, name + ".jpg")
    im.filepath_raw, im.file_format = path, "JPEG"
    im.save(quality=90)
    bpy.data.images.remove(im)
    print("sheet " + path.replace("\\", "/") + f" {w}x{h}")


def inside(args):
    import bpy
    import numpy as np
    from mathutils import Matrix

    import look
    import stage

    kind = "assayer"
    stage.save = save_jpg
    import inspect
    src = inspect.getsource(stage.play_size).replace("w, h = TILE_W * 4 // 3, 300", "w, h = TILE_W * 4 // 3, 430")
    src = src.replace("(listed[1], listed[0], listed[2])", "(listed[0], listed[2])").replace("w // 3", "w // 2")
    exec(src, stage.__dict__)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, kind, kind + ".blend"))
    with open(os.path.join(stage.OUT, kind, kind + ".rig.json")) as f:
        card = json.load(f)
    body = [bpy.context.scene.objects[p] for p in card["parts"]]
    only = args[args.index("--only") + 1].split(",") if "--only" in args else ("sheet", "close", "poses", "witness", "hall")
    import clips_assayer as CA
    still = [o for o in body if o.name not in CA.HIDDEN]
    for o in body:
        o.hide_render = o.name in CA.HIDDEN
    end = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    name = f"{card['name']}, {card['tris']} triangles"
    if "sheet" in only:
        stage.sheet(still, name, kind + end)
    if "close" in only:
        stage.close_sheet(still, name, kind + "_close" + end)
    if "poses" in only:
        pose_sheet(args, body, card, kind, name, end)
    if "witness" in only:
        witness_sheet(end)
    if "hall" in only:
        hall_sheet(end)


def pose_sheet(args, body, card, kind, name, end):
    import bpy
    import numpy as np

    import clips_assayer as CA
    import look
    import stage
    stage.joint_cover([o for o in body if o.name not in CA.HIDDEN], {**card, "joints": [j for j in card["joints"] if j["child"] not in CA.HIDDEN]})
    judge = CA.Judge(*CA.load("assayer"))
    made = {c.name: c for c in CA.clips()}
    stage.studio(False)
    man = stage.block_player()
    rows, row = [], []
    views = {"beam sweep: strike": 46, "counterweight: warning": 62, "standing": 24, "blind court": 22}
    for label, clip_name, when in FRAMES:
        clip = made[clip_name]
        f = clip.marks[when] if isinstance(when, str) else round(when * 60)
        frames = CA.build(judge, clip)
        turns = frames[f]
        if clip_name == "phase2":
            idle = CA.build(judge, made["idle"])[0]
            turns = {**idle, **{k: v for k, v in turns.items() if k in clip.only}}
        parts = judge.pose(turns)
        shown = []
        for o in body:
            o.matrix_world = CA.matrix(parts[o.name])
        bpy.context.view_layer.update()
        for o in body:
            a = np.array(o.matrix_world)
            high = float((np.array([v.co for v in o.data.vertices]) @ a[:3, :3].T + a[:3, 3])[:, 2].max())
            o.hide_render = high < -.05
            if not o.hide_render:
                shown.append(o)
        turn = views.get(label, 38)
        pts = stage.corners(shown)
        pts = pts[pts[:, 2] > -.5]
        stage.stand(man, stage.beside(pts, turn), turn)
        stage.frame(np.concatenate([pts, stage.man_points(man), [(0, 0, 0)]]), turn, 9, 1066, 900)
        row.append(stage.titled(look.shoot(1066, 900), label))
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    stage.save([[stage.caption(f"{name}: frames of the clips", 1066 * 3, 60)]] + rows, kind + "_poses" + end)


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
