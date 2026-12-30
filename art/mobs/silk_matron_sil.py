"""Three rough massings of the Silk Matron in black at play size, to choose one before modelling.

    python3 art/mobs/silk_matron_sil.py"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402


def variants():
    from mathutils import Vector
    from shapes import curve, join, lathe, tube, at, turned

    def blob(c, r):
        prof = [(math.sin(math.pi * i / 10), -math.cos(math.pi * i / 10)) for i in range(11)]
        prof[0], prof[-1] = (0, -1), (0, 1)
        v, f = lathe(prof, 14)
        return [(c[0] + p[0] * r[0], c[1] + p[1] * r[1], c[2] + p[2] * r[2]) for p in v], f

    def t(pts, radii):
        return tube(curve(pts, len(radii)), radii, 8)

    def feeler(root, mid, tip, wide, n=11):
        path = curve([root, mid, tip], n)
        out = [tube(path, [.28] * (n - 1) + [.1], 6)]
        for i in range(1, n - 1):
            p, d = Vector(path[i]), (Vector(path[i + 1]) - Vector(path[i - 1])).normalized()
            side = d.cross(Vector((0, -1, 0))).normalized()
            w = wide * math.sin(math.pi * (i / n) ** .8) + .3
            for s in (1, -1):
                out.append(tube([p, p + side * s * w + d * w * .7], [.26, .1], 4, .45))
        return join(*out)

    def leg(hip, knee, foot, r):
        return join(t([hip, knee], [r, r * .7]), t([knee, foot], [r * .75, .2]))

    def both(f):
        return [f(1), f(-1)]

    # A: throne - abdomen low and long, front upright like a mantis, feelers a V up and forward
    a = [blob((0, 7, 4.2), (4.6, 8, 4.0)), blob((0, 0, 4.5), (3, 3, 3))]
    a += [t([(0, -1, 4), (0, -4, 7), (0, -5, 10.5)], [2.2, 1.3, 1.1]), blob((0, -6, 11.2), (1.3, 1.5, 1.5))]
    a += both(lambda s: feeler((s * .7, -6, 12), (s * 3.2, -7.5, 17), (s * 7, -8, 19.5), 2.2))
    a += both(lambda s: join(leg((s * 1.4, -4.5, 8.5), (s * 5, -7, 12), (s * 3.6, -10, 6), .8), t([(s * 3.6, -10, 6), (s * 3, -9, .2)], [.6, .12])))
    for y, fx, fy in ((-1, 9, -5), (2, 10, 4)):
        a += both(lambda s: leg((s * 2, y, 4.5), (s * 6.5, (y + fy) / 2, 8), (s * fx, fy, 0), .75))

    # B: arch - rear rears up over the back, front low, feelers swept back, legs higher than the body
    b = [blob((0, 3, 4.5), (3.6, 4.2, 3.6)), blob((0, 8, 7.5), (4.3, 4.6, 4.6)), blob((0, 11, 12), (3.4, 3.4, 4)), blob((0, 10, 15.5), (1.8, 2, 2.2))]
    b += [t([(0, 0, 4), (0, -4, 4.5), (0, -7, 6)], [2.2, 1.5, 1.2]), blob((0, -8.5, 6), (1.5, 1.9, 1.4))]
    b += both(lambda s: feeler((s * .8, -8.5, 7), (s * 3.5, -9, 13), (s * 7.5, -4, 17), 2.0))
    for y, fx, fy in ((-5, 8, -11), (-2, 11, -1), (2, 10, 9)):
        b += both(lambda s: leg((s * 1.6, y, 4), (s * 6, (y + fy) / 2, 11), (s * fx, fy, 0), .75))

    # C: tower - front very tall with a fur ruff and veil, stilt blade arms, abdomen on the ground, a dead orchard tree rising behind
    c = [blob((0, 9, 3.6), (4.4, 7, 3.6)), blob((0, 2.5, 4), (3.2, 3.4, 3.2))]
    c += [t([(0, 0, 3.5), (0, -3, 7), (0, -3.6, 12)], [2.4, 1.0, 1.4]), blob((0, -3.6, 12.3), (2.8, 2.0, 1.7)), blob((0, -4.6, 14), (1.0, 1.2, 1.4))]
    c += [t([(0, -3.6, 14.8), (0, -1.5, 13), (0, 1, 6)], [.9, 2.0, 2.8])]
    c += both(lambda s: feeler((s * .5, -4.5, 15), (s * 2.0, -5, 18), (s * 6.5, -5.5, 19.6), 1.8))
    c += both(lambda s: join(leg((s * 2.2, -3.8, 12), (s * 7, -4.5, 13), (s * 5.5, -8, 6.5), .8), t([(s * 5.5, -8, 6.5), (s * 4.2, -10.5, 0)], [.75, .1])))
    for y, fx, fy in ((0, 9, -3), (3, 9, 7)):
        c += both(lambda s: leg((s * 2, y, 4), (s * 6, (y + fy) / 2, 7.5), (s * fx, fy, 0), .7))
    c += [t([(3, 8, 5), (5, 10, 11), (8, 11, 15)], [1.0, .7, .3]), t([(5, 10, 11), (4, 12, 16)], [.45, .2]), t([(6, 10.5, 13), (9.5, 9, 13)], [.4, .2])]
    return [("A throne", join(*a)), ("B arch", join(*b)), ("C tower", join(*c))]


def inside(args):
    import bpy
    import numpy as np
    import look
    import stage

    bpy.ops.wm.read_factory_settings(use_empty=True)
    stage.studio(False)
    bpy.context.scene.objects["ground"].hide_render = True
    bg = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.75, 0.73, 0.68, 1), 1.0
    black = look.plain("black", (0, 0, 0))
    nt = black.node_tree
    nt.nodes.clear()
    out, emit = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    emit.inputs[0].default_value = (0, 0, 0, 1)
    nt.links.new(emit.outputs[0], out.inputs["Surface"])
    man = stage.block_player()
    man.data.materials[0] = black
    rows = []
    for name, (v, f) in variants():
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in v], [], f)
        me.materials.append(black)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        pts = stage.corners([o])
        strip = []
        for turn in (90, 40, 0):
            stage.stand(man, stage.beside(pts, turn, -1), turn)
            cam = stage.frame(np.concatenate([pts, stage.man_points(man)]), turn, 10, 600, 420)
            cam.data.sensor_fit = "HORIZONTAL"
            cam.data.ortho_scale = 600 / (64 / 5)
            strip.append(look.shoot(600, 420))
        rows.append([stage.titled(np.concatenate(strip, 1), f"{name}: side, three quarter, front at play size")])
        bpy.data.objects.remove(o)
    stage.save(rows, "silk_matron_silhouettes")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
