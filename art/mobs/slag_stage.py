"""The posed frames of Slagback: warning and strike for every attack in the table. The legs are solved by fourleg.py, the
same solver the clips will use; the sheet's light and framing are stage.py's.

    python3 art/mobs/slag_stage.py [--round N]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build  # noqa: E402


def tails(x=(0, 0, 0, 0), y=(0, 0, 0, 0)):
    return {f"Tail{i + 1}": (x[i], y[i], 0) for i in range(4)}


def plates(back, spread):
    return {f"Plate{i + 1}": (back, 0, spread if i % 2 else -spread) for i in range(5)}


def paws(fl=(0, 0, 0, 0), fr=(0, 0, 0, 0), bl=(0, 0, 0, 0), br=(0, 0, 0, 0)):
    return dict(FL=fl, FR=fr, BL=bl, BR=br)


LIMP = dict(FL=(-.6, -.5, .2, 20), FR=(.5, -.2, .5, 30), BL=(-.5, .7, .2, 20), BR=(.6, .3, .6, 30), ride=(1, 0, 0), spin=(1, 0, 0))

# title, pose, camera turn, camera height, how bright the seams are, what else happens
FRAMES = (
    ("standing", {}, 66, 10, 1.0, ()),
    ("walk: the waddle", dict(Root=(0, 3, 5), Spine=(0, -7, -3), Neck=(0, 6, 0), Head=(0, 4, 0), **tails(y=(9, 8, 6, 4)),
                              **paws((0, -1.2, .55, 20), (0, .7, 0, 14), (0, .9, 0, 24), (0, -1.0, .45, 14))), 66, 10, 1.0, ()),
    ("hit", dict(at=(0, .15, .7), Root=(4, 0, -7), Spine=(8, 9, -6), Neck=(18, 16, -10), Head=(14, 14, -12), Jaw=(-26, 0, 0), FL=(0, -.3, .9, 25), **tails(x=(-12, -10, -6, -4), y=(-10, -12, -10, -8))), 52, 12, 1.0, ()),
    ("chomp, warning: the jaw drops", dict(at=(0, .1, .7), Root=(3, 0, 0), Neck=(17, 0, 0), Head=(9, 0, 0), Jaw=(-42, 0, 0)), 58, 8, 1.1, ()),
    ("chomp, bite", dict(at=(0, -.35, -1.7), Root=(-4, 0, 0), Spine=(-4, 0, 0), Neck=(-4, 0, 0), Head=(3, -9, 14), Jaw=(-3, 0, 0), **tails(x=(-8, -6, -4, -2)),
                         **paws((0, -1.1, 0, 0), (0, -.6, 0, 0), (0, .2, 0, 20), (0, .3, 0, 20))), 58, 8, 1.1, ()),
    ("club, warning: the tail curls", dict(Root=(0, -7, 0), Spine=(0, -8, 0), Neck=(2, 18, 0), Head=(0, 22, 0), **tails(x=(-8, -10, -8, -6), y=(24, 30, 30, 26))), 112, 34, 1.0, ()),
    ("club, swing", dict(at=(.5, -.2, 0), Root=(0, 26, -5), Spine=(0, 10, 3), Neck=(0, 6, 0), **tails(x=(-4, -4, -4, -2), y=(-30, -30, -26, -22)),
                         **paws((-.5, .2, 0, 0), (-1.5, -1.8, .5, 10), (.6, -.3, 0, 0), (.9, .6, 0, 0))), 112, 34, 1.0, ()),
    ("roll over, warning: it leans", dict(at=(.7, -.45, 0), Root=(0, 0, 17), Spine=(0, 0, 5), Neck=(0, -8, -6), **tails(y=(10, 8, 6, 4)),
                                          **paws((-.7, 0, 0, 0), (.3, -.3, 1.1, 20), (-.7, 0, 0, 0), (.3, .2, 1.0, 20))), 4, 7, 1.1, ()),
    ("roll over", dict(at=(-1.2, -.2, 0), Root=(0, 0, 118), Spine=(0, 0, 8), Neck=(4, 0, 14), Head=(0, 0, 10), Jaw=(-12, 0, 0), **tails(y=(14, 12, 8, 6)), **LIMP), 24, 16, 1.1, ("lies",)),
    ("slide, warning: claws drum", dict(at=(0, -.15, .9), Root=(5, 0, 0), Neck=(5, 0, 0), Head=(-4, 0, 0), Jaw=(-18, 0, 0), **tails(x=(-14, -8, -4, 0)),
                                        **paws((-.5, -1.5, 1.7, 45), (.2, .1, 0, 0), (0, -.3, 0, 0), (0, -.3, 0, 0))), 48, 10, 1.2, ()),
    ("slide, belly charge", dict(at=(0, -1.05, -2.2), Root=(-1, 0, 0), Neck=(-2, 0, 0), Head=(7, 0, 0), Jaw=(-12, 0, 0), **tails(x=(-4, -3, -2, 0), y=(4, -5, 6, -4)),
                                 **paws((-1.0, 2.0, .35, 68), (1.0, 2.0, .35, 68), (-.7, 2.0, .45, 76), (.7, 2.0, .45, 76))), 62, 8, 1.3, ()),
    ("slag spit, warning: the throat swells", dict(at=(0, 0, .5), Root=(4, 0, 0), Neck=(24, 0, 0), Head=(10, 0, 0), Jaw=(-10, 0, 0)), 70, 6, 1.4, ("throat",)),
    ("slag spit, three lobs", dict(at=(0, -.15, -.7), Neck=(14, 0, 0), Head=(10, 0, 0), Jaw=(-38, 0, 0), **tails(x=(-10, -8, -4, -2))), 70, 10, 1.4, ("lobs",)),
    ("plate flare, warning: the plates glow", dict(at=(0, -.55, 0), Neck=(-6, 0, 0), Head=(2, 0, 0), **tails(x=(-10, -8, -6, -4)), **plates(4, 6),
                                                   **paws((-.45, 0, 0, 0), (.45, 0, 0, 0), (-.45, 0, 0, 0), (.45, 0, 0, 0))), 62, 12, 4.5, ("night",)),
    ("plate flare, burst", dict(at=(0, .15, .3), Root=(5, 0, 0), Spine=(4, 0, 0), Neck=(24, 0, 0), Head=(18, 0, 0), Jaw=(-34, 0, 0), **tails(x=(-16, -12, -8, -4)), **plates(9, 14),
                                **paws((-.45, 0, 0, 0), (.45, 0, 0, 0), (-.45, 0, 0, 0), (.45, 0, 0, 0))), 62, 12, 8.0, ("night",)),
    ("phase 2: two plates cracked off", dict(Neck=(-3, 8, 0), Head=(0, 8, 0), Jaw=(-16, 0, 0)), 130, 30, 1.3, ("shed",)),
    ("phase 2, night, from behind", dict(at=(0, -.5, 0), Neck=(-6, 0, 0), Jaw=(-10, 0, 0)), 148, 34, 1.3, ("shed", "night")),
    ("dead", dict(at=(0, -1.35, 0), Root=(-2, 0, -17), Spine=(0, 0, -5), Neck=(-10, 14, -14), Head=(0, 10, -18), Jaw=(-24, 0, 0), **tails(y=(-16, -20, -16, -10)), **plates(-4, -9),
                  FL=(-1.2, -1.2, .1, 40), FR=(1.0, -.4, .6, 40), BL=(-1.0, 1.2, .1, 30), BR=(1.2, .3, .7, 30), ride=(1, 0, 0), spin=(1, 0, 0)), 66, 13, .0, ("lies",)),
)


def inside(args):
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector

    import fourleg
    import look
    import slagback as S
    import stage

    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, "slagback", "slagback.blend"))
    with open(os.path.join(stage.OUT, "slagback", "slagback.rig.json")) as f:
        card = json.load(f)
    body = {p: bpy.context.scene.objects[p] for p in card["parts"]}
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    pivot = {j["child"]: Vector(j["pivot"]) for j in card["joints"]}
    animal = fourleg.Animal("slagback", joints, (), 9, 26)
    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

    # one material a part, so that each can be lit on its own, as each MeshPart can in the game
    lit = {}
    for part, o in body.items():
        o.data.materials[0] = o.data.materials[0].copy()
        for node in o.data.materials[0].node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                lit[part] = (node.inputs["Emission Strength"], node.inputs["Emission Strength"].default_value)

    def lowest(o, m):
        return min((m @ v.co).z for v in o.data.vertices)

    cover = stage.joint_cover(list(body.values()), card)
    rows, row = [], []
    for title, pose, turn, down, bright, also in FRAMES:
        clip = animal.clip(title, 1)
        clip.key(0, **{**{p: (0, 0, 0, 0) for p in fourleg.PAWS}, "ride": (0, 0, 0), **pose})
        clip.lies = "lies" in also
        parts = animal.skeleton.pose(clip.frames()[0])
        stage.studio("night" in also)
        man = stage.block_player()
        extra = []
        for part, o in body.items():
            cf = parts[part]
            m = Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1)))
            o.matrix_world = M @ m @ M.inverted()
            o.hide_render = False
            socket, base = lit[part]
            socket.default_value = base * (1 if part == "Lantern" else bright * (1.6 if part.startswith("Plate") and bright > 1.5 else 1.0 if bright <= 1.5 else .6))
        # the lantern hangs on its chain, whatever the beast does under it
        o = body["Lantern"]
        hang = Matrix.Translation(o.matrix_world @ pivot["Lantern"] - pivot["Lantern"])
        under = lowest(o, hang)
        o.matrix_world = Matrix.Translation((0, 0, max(0, -under))) @ hang
        if "throat" in also:
            o = body["Throat"]
            top = o.matrix_world @ Vector((0, -6.4, 3.3))
            o.matrix_world = Matrix.Translation((0, -.25, -.45)) @ Matrix.Translation(top) @ Matrix.Scale(1.6, 4) @ Matrix.Translation(-top) @ o.matrix_world
            lit["Throat"][0].default_value = lit["Throat"][1] * 2.5
        if "shed" in also:
            # they lie where they fell
            for k, i in enumerate(S.SHED):
                o = body[f"Plate{i + 1}"]
                flat = Matrix.Translation((6.6 + k * 1.0, -4.5 + k * 4.6, 0)) @ Matrix.Rotation(1.45 - k * 2.9, 4, "Y") @ Matrix.Rotation(.5 + k, 4, "Z") @ Matrix.Translation(-pivot[o.name])
                o.matrix_world = Matrix.Translation((0, 0, -lowest(o, flat))) @ flat
                lit[o.name][0].default_value = lit[o.name][1] * .25
        if "lobs" in also:
            head = body["Head"].matrix_world @ Vector((0, -11.8, 2.6))
            for k, (dy, dz, r) in enumerate(((-1.6, .5, .62), (-3.9, 1.2, .50), (-6.2, .7, .42))):
                verts, faces = S.rock(head + Vector(((k - 1) * .9, dy, dz)), r, 500 + k, 1.0)
                me = bpy.data.meshes.new("lob")
                me.from_pydata(verts, [], faces)
                me.materials.append(look.plain(f"lob{k}", (.9, .22, .03)))
                ob = bpy.data.objects.new("lob", me)
                bpy.context.scene.collection.objects.link(ob)
                extra.append(ob)
        bpy.context.view_layer.update()
        low = [f"{p} {lowest(o, o.matrix_world):.2f}" for p, o in body.items() if lowest(o, o.matrix_world) < -.25]
        if low:
            print(f"!! pose {title}: under the floor: " + ", ".join(low))
        miss = [f"{p} {v:.2f}" for p, v in clip.miss[0].items() if v > .25]
        if miss and not clip.lies:
            print(f"!! pose {title}: paws short: " + ", ".join(miss))
        pts = stage.corners(list(body.values()) + extra)
        stage.stand(man, stage.beside(pts, turn), turn)
        stage.frame(np.concatenate([pts, stage.man_points(man), [(0, 0, 0)]]), turn, down, 1066, 700)
        row.append(stage.titled(look.shoot(1066, 700), title))
        for ob in extra:
            bpy.data.objects.remove(ob)
        if len(row) == 3:
            rows.append(row)
            row = []
    end = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    stage.save([[stage.caption(f"{card['name']}, {card['tris']} triangles: posed test frames", 1066 * 3, 60)]] + rows, "slagback_poses" + end)


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
