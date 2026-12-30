"""The silhouette test of the Dust Heir: three ways of carrying his wings, black, at play size and large.

    python3 art/mobs/dust_heir_sil.py        art/out/review/creatures/dust_heir_silhouettes.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if __name__ == "__main__" and "--" not in sys.argv:
    import build
    build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
    sys.exit()

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import dust_heir as D  # noqa: E402
import look  # noqa: E402
import stage  # noqa: E402

# name: forewing (tilt, sweep) left and right, hindwing tilt
VARIANTS = (("A torn coat: wings hang down the back", ((68, 46), (60, 40)), 0),
            ("B low spread: wings wide and low", ((14, 13), (6, 10)), -2),
            ("C one wing up, one a coat", ((62, 40), (-20, 8)), 0))


def build(fore, hind):
    plain_wing = D.Wing

    def wing_of(at, sx, tilt, sweep, seed, scale=1.0):
        if seed in (3, 8):
            tilt, sweep = fore[0] if sx > 0 else fore[1]
        return plain_wing(at, sx, tilt, sweep, seed, scale)
    D.Wing = wing_of
    c = D.creature()
    D.Wing = plain_wing
    out = []
    for part, pieces in c.parts.items():
        verts, faces = [], []
        for p in pieces:
            v, f = p["field"].mesh(.08) if "field" in p else p["shape"]
            n = len(verts)
            verts += [tuple(q) for q in v]
            faces += [tuple(i + n for i in q) for q in f]
        me = bpy.data.meshes.new(part)
        me.from_pydata(verts, [], faces)
        o = bpy.data.objects.new(part, me)
        bpy.context.scene.collection.objects.link(o)
        out.append(o)
    return out


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    stage.studio(False)
    black = look.plain("black", (0, 0, 0), False)
    black.node_tree.nodes.clear()
    out = black.node_tree.nodes.new("ShaderNodeOutputMaterial")
    emit = black.node_tree.nodes.new("ShaderNodeEmission")
    emit.inputs[0].default_value = (0, 0, 0, 1)
    black.node_tree.links.new(emit.outputs[0], out.inputs["Surface"])
    man = stage.block_player()
    man.data.materials[0] = black
    bpy.context.scene.objects["ground"].hide_render = True
    bg = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.75, 0.73, 0.68, 1), 1.0
    rows = []
    for name, fore, hind in VARIANTS:
        body = build(fore, hind)
        for o in body:
            o.data.materials.append(black)
        pts = stage.corners(body)
        big, small = [], []
        for turn in (0, 40, 90, 180):
            stage.stand(man, stage.beside(pts, turn, -1 if turn < 100 else 1), turn)
            allp = np.concatenate([pts, stage.man_points(man)])
            stage.frame(allp, turn, 8, 520, 480)
            big.append(look.shoot(520, 480))
            cam = stage.frame(allp, turn, 10, 260, 200)
            cam.data.sensor_fit = "HORIZONTAL"
            cam.data.ortho_scale = 260 / (64 / 5.0)
            small.append(look.shoot(260, 200))
        pad = np.full((480, 1040, 3), big[0][0, 0], np.float32)
        s = np.concatenate([np.concatenate(small[:2], 1), np.concatenate(small[2:], 1)], 0)
        pad[40:440, 260:780] = s
        rows.append([stage.titled(np.concatenate(big + [pad], 1), name + "   (right: at play size)")])
        for o in body:
            bpy.data.objects.remove(o)
    stage.save(rows, "dust_heir_silhouettes")


if __name__ == "__main__" and "--" in sys.argv:
    main()
