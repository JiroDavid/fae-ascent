"""Three rough massings of the Red Cradle in black at play size, to choose one before modelling.

    python3 art/mobs/red_cradle_sil.py"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402


def variants():
    from shapes import curve, join, lathe, tube

    def blob(c, r):
        prof = [(math.sin(math.pi * i / 10), -math.cos(math.pi * i / 10)) for i in range(11)]
        prof[0], prof[-1] = (0, -1), (0, 1)
        v, f = lathe(prof, 14)
        return [(c[0] + p[0] * r[0], c[1] + p[1] * r[1], c[2] + p[2] * r[2]) for p in v], f

    def t(pts, radii, flat=1.0):
        n = 10
        w = [radii[0] + (radii[-1] - radii[0]) * i / (n - 1) for i in range(n)] if len(radii) == 2 else \
            [radii[min(int(i / (n - 1) * (len(radii) - 1)), len(radii) - 2)] * (1 - (i / (n - 1) * (len(radii) - 1)) % 1) +
             radii[min(int(i / (n - 1) * (len(radii) - 1)) + 1, len(radii) - 1)] * ((i / (n - 1) * (len(radii) - 1)) % 1) for i in range(n)]
        w[-1] = radii[-1]
        return tube(curve(pts, n), w, 8, flat)

    def sac(c):
        return [blob(c, (1.7, 1.9, 2.1)), t([(c[0], c[1], c[2] + 1.8), (c[0], c[1] + .3, c[2] + 4)], [.45, .35])]

    # A stoop: the spine climbs behind the legs, bows over and hangs its blunt end in front, ribs curtain the sac
    a = []
    spine = [(0, 2.6, 5.2), (0, 4.4, 8.8), (0, 2.4, 12), (0, -1.6, 12.4), (0, -4.4, 10.4), (0, -5.0, 7.8)]
    a += [t(spine, [2.0, 1.7, 1.7, 1.35, 1.2, .45])]
    a += [blob((0, 2.6, 5.4), (2.6, 2.2, 1.9))]
    for s in (1, -1):
        a += [t([(s * 1.6, 2.4, 6), (s * 4.6, .4, 5.6)], [1.6, 1.25]), t([(s * 4.6, .4, 5.6), (s * 4.0, 1.8, 2.8), (s * 4.8, .2, 0)], [1.3, .8, 1.15])]
        a += [t([(s * 1, 3.6, 4.6), (s * 3, 6.4, 3.4), (s * 3.2, 7.6, 0)], [.8, .35, .3])]
    for i, (y, z, reach, low) in enumerate(((3.6, 11.0, 3.4, 5.4), (2.0, 11.8, 4.3, 4.2), (.2, 12.1, 4.6, 3.6), (-1.6, 11.9, 4.4, 3.4), (-3.2, 11.0, 3.6, 4.0), (-4.4, 9.8, 2.4, 5.2))):
        for s in (1, -1):
            a += [t([(s * .5, y, z), (s * reach, y - .2, z - 2), (s * reach * .92, y - .3, low + 2), (s * reach * .28, y - .4, low)], [.55, .48, .34, .07], .55)]
    a += sac((0, -1.2, 6.4))
    # B gate: the arch stands across the player's way, legs at the ends, ribs as a portcullis
    b = []
    for s in (1, -1):
        b += [t([(s * 5.6, 0, 0), (s * 4.6, .6, 3.6), (s * 6, 0, 7), (s * 4.2, 0, 10.8), (0, 0, 12.4)], [1.3, .9, 1.7, 1.4, 1.2])]
        b += [t([(s * 5.4, .5, 1.5), (s * 5, 4, 1.4), (s * 5.6, 5, 0)], [.6, .3, .3])]
        for x, low in ((1.3, 2.6), (2.8, 4.0), (4.3, 6.0)):
            for d in (1, -1):
                b += [t([(s * x, 0, 11.8 - x * .25), (s * x * 1.05, d * 2.6, 9), (s * x * .9, d * 2.4, low + 1.5), (s * x * .55, d * .6, low)], [.5, .4, .3, .06], .55)]
    b += sac((0, 0, 6.2))
    # C vault: a long low spine, highest over the shoulders, ribs down almost to the floor like a cage
    c = [t([(0, 7.4, 4.5), (0, 4.6, 9), (0, 0, 10.4), (0, -4, 12.6), (0, -6.6, 11), (0, -7.4, 9)], [.7, 1.4, 1.5, 2.2, 1.2, .4])]
    for s in (1, -1):
        c += [t([(s * 1.5, -3.5, 10.5), (s * 5.2, -3.4, 6.8), (s * 4.2, -2.4, 3.4), (s * 4.8, -4.6, 0)], [1.8, 1.4, .8, 1.2])]
        c += [t([(s * 1, 6.4, 6), (s * 3.2, 7.6, 4.4), (s * 3.4, 8.2, 0)], [.9, .5, .3])]
        for y, z, reach, low in ((5, 8.6, 3, 3.6), (3, 9.8, 3.8, 1.6), (1, 10.2, 4.2, .9), (-1, 10.8, 4, 1.2), (-5.4, 11.4, 2.8, 4.4), (-6.6, 10.2, 2, 6)):
            c += [t([(s * .5, y, z), (s * reach, y + .4, z - 3), (s * reach * .9, y + .6, low + 1.6), (s * reach * .35, y + .2, low)], [.55, .45, .32, .07], .55)]
    c += sac((0, .8, 5.0))
    return [("A stoop", join(*a)), ("B gate", join(*b)), ("C vault", join(*c))]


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
        # large to judge the shape, then as small as play shows it
        for per, w, h in ((30, 640, 500), (64 / 5, 640, 230)):
            strip = []
            for turn in (90, 40, 0):
                stage.stand(man, stage.beside(pts, turn, -1, 2.0), turn)
                cam = stage.frame(np.concatenate([pts, stage.man_points(man)]), turn, 8, w, h)
                cam.data.sensor_fit = "HORIZONTAL"
                cam.data.ortho_scale = w / per
                strip.append(look.shoot(w, h))
            title = f"{name}: side, three quarter, front" if per == 30 else f"{name} at play size"
            rows.append([stage.titled(np.concatenate(strip, 1), title)])
        bpy.data.objects.remove(o)
    stage.save(rows, "red_cradle_silhouettes")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
