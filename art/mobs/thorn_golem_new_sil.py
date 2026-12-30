"""Three rough massings of the new Thorn Golem in black at play size, to choose one before modelling.

    python3 art/mobs/thorn_golem_new_sil.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402


def variants():
    from shapes import curve, join, box, at, rot, turned, tube

    def b(c, size, roll=0.0, bevel=.25):
        return turned(box(size, bevel), at(*c, rot(0, roll, 0)))

    def t(pts, radii):
        return tube(curve(pts, len(radii)), radii, 10)

    def horn(root, tip, r=.35):
        mid = [(a + b_) / 2 for a, b_ in zip(root, tip)]
        mid[2] += 1.0
        return t([root, mid, tip], [r, r * .6, .03])

    def legs(spread=2.1, high=5.0):
        out = []
        for s in (1, -1):
            out += [b((s * spread, 0, high - 1.2), (2.4, 2.4, 2.4)), b((s * (spread + .2), 0, 1.9), (2.1, 2.1, 2.2)), b((s * (spread + .3), -.5, .65), (3.1, 3.8, 1.3))]
        return out

    def briar_arm(sx, sh, el, wr, r, thorns=6):
        out = [t([sh, el], [r * .8, r * .75, r * .7]), t([el, (sx * (abs(wr[0]) + .2), wr[1], wr[2] + 1), wr], [r * .8, r * 1.15, r * 1.05, r * .6])]
        for k in range(thorns):
            u = k / (thorns - 1)
            p = [e + (w - e) * u for e, w in zip(el, wr)]
            p[2] += 1.2 * (1 - u)
            out.append(horn((p[0] + sx * r * .7, p[1], p[2]), (p[0] + sx * (r + 1.7), p[1], p[2] + .5 - 1.2 * u)))
        out += [b((wr[0], wr[1] - .2, wr[2] - .9), (2.2, 2.4, 2.0))]
        for d in (-.8, 0, .8):
            out.append(horn((wr[0] + d, wr[1] - 1.2, wr[2] - 1.0), (wr[0] + d * 1.6, wr[1] - 2.4, wr[2] - 2.4), .3))
        return out

    def a():
        """pier shoulders: two gate piers for shoulders, the head sunk between"""
        out = legs()
        out += [b((0, 0, 5.6), (4.6, 2.8, 1.6)), b((0, 0, 7.4), (4.4, 2.9, 2.2)), b((0, 0, 10.0), (6.6, 3.6, 3.2))]
        out += [b((0, -1.6, 11.6), (1.9, 1.6, 1.8))]
        out += [b((-4.6, 0, 11.8), (3.8, 3.6, 3.0), 6), b((-4.6, 0, 13.55), (4.2, 3.9, .7), 6), b((-5.2, 0, 8.7), (2.0, 2.2, 3.2), 5),
                b((-5.6, -.2, 5.2), (3.2, 3.2, 4.2)), b((-5.6, -.4, 2.3), (2.9, 3.0, 2.0))]
        out += [b((3.9, 0, 11.4), (2.6, 3.0, 2.4), -12)]
        out += briar_arm(1, (4.2, 0, 11.3), (5.2, 0, 8.0), (5.6, -.4, 3.6), 1.5)
        for x, z, dx, dz in ((3.0, 12.4, 1.2, 3.2), (4.4, 12.2, 2.8, 2.2), (2.0, 11.8, .2, 3.0), (5.0, 11.0, 2.6, .8)):
            out.append(horn((x, .6, z), (x + dx, .9, z + dz), .55))
        return out

    def c():
        """arch back: hunched low, what is left of a gate arch standing over its back"""
        out = legs(2.2, 4.6)
        out += [b((0, .3, 5.4), (4.8, 3.0, 1.8)), b((0, -.4, 7.6), (6.0, 3.6, 2.8))]
        out += [b((0, -2.4, 8.6), (1.8, 1.6, 1.7))]
        pts = [(-4.6, 1.2, 7.0), (-4.4, 1.4, 11.5), (-2.4, 1.6, 14.4), (.6, 1.6, 15.2), (2.6, 1.6, 13.8)]
        out.append(t(pts, [1.3, 1.1, 1.0, .9, .7]))
        for s, r in ((-1, 1.3), (1, 1.5)):
            out += [b((s * 4.0, -.2, 8.8), (2.8, 3.0, 2.4))]
        out += [b((-4.9, -.4, 6.0), (2.0, 2.2, 3.0), 6), b((-5.4, -.8, 2.9), (3.0, 3.0, 3.6))]
        out += briar_arm(1, (4.2, 0, 8.8), (5.0, 0, 6.0), (5.4, -.8, 3.2), 1.4)
        return out

    def d():
        """wedge: one huge masonry forearm like a ram, the other side all briar standing high"""
        out = legs(1.9, 4.6)
        out += [b((0, 0, 5.4), (3.6, 2.6, 1.8)), b((0, -.1, 7.6), (5.0, 3.0, 2.8)), b((-.4, -.2, 10.4), (7.4, 3.8, 3.0), 8)]
        out += [b((.4, -1.8, 12.0), (1.7, 1.6, 1.6))]
        out += [b((-4.6, 0, 11.4), (3.0, 3.2, 3.0), 14), b((-5.8, -.2, 8.4), (2.2, 2.4, 3.4), 16), b((-6.6, -.6, 4.4), (4.0, 3.8, 5.4), 8),
                b((-6.9, -.8, 1.2), (3.2, 3.2, 1.8))]
        out += briar_arm(1, (3.4, 0, 10.6), (4.8, 0, 8.6), (5.4, -.6, 5.6), 1.2, 5)
        for x, z, dx, dz in ((2.6, 11.6, .6, 4.6), (3.8, 11.0, 3.0, 3.8), (1.2, 11.6, -1.2, 3.4), (4.4, 10.0, 3.6, 1.2)):
            out.append(horn((x, .7, z), (x + dx, 1.0, z + dz), .65))
        return out

    return (("A pier shoulders", join(*a())), ("B arch back", join(*c())), ("C wedge ram", join(*d())))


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
    black = look.plain("black", (0, 0, 0), True)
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
    stage.save(rows, "thorn_golem_new_silhouettes")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
