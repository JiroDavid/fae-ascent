"""Three rough massings of the Assayer in black at play size, to choose one before modelling.

    python3 art/mobs/assayer_sil.py"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402


def variants():
    from shapes import curve, join, lathe, tube, box, at, rot, turned

    def blob(c, r):
        prof = [(math.sin(math.pi * i / 10), -math.cos(math.pi * i / 10)) for i in range(11)]
        prof[0], prof[-1] = (0, -1), (0, 1)
        v, f = lathe(prof, 14)
        return [(c[0] + p[0] * r[0], c[1] + p[1] * r[1], c[2] + p[2] * r[2]) for p in v], f

    def t(pts, radii):
        return tube(curve(pts, len(radii)), radii, 10)

    def b(c, size, bevel=.2):
        return turned(box(size, bevel), at(*c))

    def seated(lean=0.0, hood=True):
        out = [b((0, 1.2, 2.2), (7.6, 6.0, 4.4)), b((0, 3.9, 6.6), (6.8, 1.0, 5.0))]
        out += [blob((0, .8, 5.4), (2.5, 2.0, 1.2)), t([(0, .9, 5.2), (0, .9, 8), (0, .9 - lean, 10.4)], [2.0, 1.8, 2.5])]
        out += [blob((0, .8 - lean, 10.2), (3.4, 1.7, 1.3))]
        for s in (1, -1):
            out += [t([(s * 1.4, .6, 5.3), (s * 1.9, -3.4, 5.4)], [1.2, 1.0]), t([(s * 1.9, -3.4, 5.2), (s * 2.0, -3.8, .5)], [1.0, .75]),
                    b((s * 2.0, -4.4, .4), (1.4, 2.4, .8))]
        out += [b((0, -3.5, 3.2), (3.4, .5, 3.8))]
        if hood:
            out += [blob((0, .5 - lean * 1.4, 12.2), (1.65, 1.6, 1.9)), t([(0, .9 - lean, 11), (0, 1.0 - lean, 13.6), (0, 1.8 - lean, 14.0)], [2.0, 1.1, .1])]
        return out

    def pan(x, z_beam, drop, y=0.0, r=1.6):
        z = z_beam - drop
        out = [lathe([(0, z - .5), (r * .7, z - .3), (r, z), (r * .93, z + .08), (0, z - .15)], 14)]
        out = [turned(out[0], at(x, y, 0))]
        for a in (0, 2.1, 4.2):
            out.append(tube([(x + r * .92 * math.cos(a), y + r * .92 * math.sin(a), z), (x, y, z_beam)], [.14, .14], 4))
        return join(*out)

    def arm(s, sh, el, hand):
        return join(t([(s * sh[0], sh[1], sh[2]), (s * el[0], el[1], el[2])], [1.15, .85]), t([(s * el[0], el[1], el[2]), (s * hand[0], hand[1], hand[2])], [.95, .6]),
                    blob((s * hand[0], hand[1], hand[2]), (.75, .75, .75)))

    # A: atlas - both hands raise the beam over the hood
    a = seated()
    a += [arm(1, (2.9, .8, 10.2), (5.0, -.4, 11.8), (3.6, -.8, 15.0)), arm(-1, (2.9, .8, 10.2), (5.0, -.4, 11.8), (3.6, -.8, 15.0))]
    a += [t([(-9.5, -.8, 15.6), (0, -.8, 15.4), (9.5, -.8, 15.6)], [.3, .65, .3]), blob((0, -.8, 16.2), (.8, .6, .9)), pan(9.0, 15.5, 6.5), pan(-9.0, 15.5, 6.5)]
    # B: judge - one hand holds the balance high by its ring, tilted; the other rests open on the knee
    bb = seated()
    bb += [arm(-1, (2.9, .8, 10.2), (5.2, -.8, 11.6), (2.0, -2.8, 15.4))]
    bb += [arm(1, (2.9, .8, 10.2), (4.2, -.2, 7.0), (2.4, -3.4, 6.8))]
    bb += [t([(-2.0, -2.8, 15.4), (-1.0, -2.8, 14.4)], [.3, .3]), t([(-10.4, -2.8, 12.2), (-1.0, -2.8, 14.2), (8.4, -2.8, 16.2)], [.3, .65, .3]),
           pan(-10.0, 12.3, 7.5, -2.8), pan(8.0, 16.1, 6.0, -2.8)]
    # C: yoke - the beam across the nape, hood bowed under it, arms hooked over
    c = seated(1.6)
    for s in (1, -1):
        c += [arm(s, (2.9, -.6, 10.4), (5.6, .6, 10.0), (5.8, .4, 12.6))]
    c += [t([(-9.5, .4, 11.6), (0, .6, 12.0), (9.5, .4, 11.6)], [.35, .75, .35]), t([(0, .6, 12), (0, 1.4, 16.5)], [.45, .2]), pan(9.0, 11.6, 6.0, .4), pan(-9.0, 11.6, 6.0, .4)]
    return [("A raised in both hands", join(*a)), ("B judge, one hand high", join(*bb)), ("C yoke", join(*c))]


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
        for turn in (90, 35, 0):
            stage.stand(man, stage.beside(pts, turn, -1, 1.6), turn)
            cam = stage.frame(np.concatenate([pts, stage.man_points(man)]), turn, 10, 600, 380)
            cam.data.sensor_fit = "HORIZONTAL"
            cam.data.ortho_scale = 600 / (64 / 5)
            strip.append(look.shoot(600, 380))
        rows.append([stage.titled(np.concatenate(strip, 1), f"{name}: side, three quarter, front at play size")])
        bpy.data.objects.remove(o)
    stage.save(rows, "assayer_silhouettes")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
