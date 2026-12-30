"""The posed frames of both boars, taken from the clips today's boar plays (clips_boar.py), so this also proves that the
new rig still takes them. Lists every part that goes through the floor in any clip.
The clips are repaired as clips_boar_family.py writes them.

    python3 art/mobs/boar_stage.py [--round N]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build  # noqa: E402

FRAMES = (("standing", "idle", 0), ("walk", "walk", 14), ("charge", "attack_charge", 82), ("gore", "attack_gore", 40), ("hit", "hit_heavy_front", 4), ("dead", "death", 999), ("rolling in mud", "home_roll", 54), ("getting out of it", "up_roll", 20), ("downed", "downed", 22))


def inside(args):
    import bpy
    import numpy as np
    from mathutils import Matrix

    import clips_boar
    import clips_boar_family as family
    import fourleg
    import skeleton as S
    import look
    import stage

    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    end = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    for kind in ("bristle_boar", "redroot_boar"):
        bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, kind, kind + ".blend"))
        with open(os.path.join(stage.OUT, kind, kind + ".rig.json")) as f:
            card = json.load(f)
        body = [bpy.context.scene.objects[p] for p in card["parts"]]
        joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
        clips_boar.Animal = lambda _, *a, k=kind: fourleg.Animal(k, *a)
        animal, clips = clips_boar.make(joints)
        frames = {}
        under, miss = {}, {}
        for clip in clips:
            frames[clip.name] = family.reach(clip)
            for part in [j for j in animal.skeleton.names if j.startswith("Feeler")]:
                for frame in frames[clip.name]:
                    frame.setdefault(part, S.CF())
                S.prop(animal.skeleton, animal.points, frames[clip.name], part, [part], most=2.8, loop=S.loops(clip.name))
            for f, frame in enumerate(frames[clip.name]):
                pose = animal.skeleton.pose(frame)
                for part, pts in animal.points.items():
                    low = min(pose[part].point(q)[1] for q in pts)
                    if low < under.get(part, (-.15, ""))[0]:
                        under[part] = (low, f"{clip.name} f{f}")
            for f, m in enumerate(clip.miss):
                for paw, v in m.items():
                    if v > miss.get(clip.name, .25):
                        miss[clip.name] = v
        print(f"mob {kind}: {len(clips)} clips of clips_boar run on the rig")
        print("mob through the floor more than 0.15: " + (", ".join(f"{p} {v:.2f} ({w})" for p, (v, w) in under.items()) or "nothing"))
        print("mob paws short of their place by more than 0.25: " + (", ".join(f"{n} {v:.2f}" for n, v in miss.items()) or "none"))
        stage.joint_cover(body, card)
        stage.studio(False)
        rows, row = [], []
        for title, name, f in FRAMES:
            parts = animal.skeleton.pose(frames[name][min(f, len(frames[name]) - 1)])
            for o in body:
                cf = parts[o.name]
                m = Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1)))
                o.matrix_world = M @ m @ M.inverted()
            bpy.context.view_layer.update()
            man = stage.block_player()
            pts = stage.corners(body)
            turn = 52 if name == "attack_gore" else 68
            stage.stand(man, stage.beside(pts, turn), turn)
            stage.frame(np.concatenate([pts, stage.man_points(man), [(0, 0, 0)]]), turn, 9, 1066, 820)
            row.append(stage.titled(look.shoot(1066, 820), f"{title} ({name} frame {min(f, len(frames[name]) - 1)})"))
            if len(row) == 3:
                rows.append(row)
                row = []
        stage.save([[stage.caption(f"{card['name']}, {card['tris']} triangles: frames of the repaired boar clips", 1066 * 3, 60)]] + rows, kind + "_poses" + end)


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
