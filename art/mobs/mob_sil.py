"""python3 art/mobs/mob_sil.py      two black blockouts at play size for each of the three mobs, to pick a silhouette."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if __name__ == "__main__" and "--" not in sys.argv:
    import build
    build.blender(os.path.abspath(__file__), [], keep=("mob ", "!!", "sheet "))
    sys.exit()


def tube(a, b, r0, r1=None):
    return ("t", a, b, r0, r0 if r1 is None else r1)


def box(c, s):
    return ("b", c, s)


def bandit(hump):
    out = [box((-.5, 0, .9), (.95, .95, 1.8)), box((.55, .1, .9), (1.1, 1.1, 1.8)), box((0, -.15, 2.75), (2.0, 1.1, 1.9)),
           box((-.15, -.55, 4.3), (1.2, 1.2, 1.2)), box((-1.5, -.1, 2.7), (.9, .9, 1.9)), tube((-1.5, -.4, 1.9), (-2.1, -2.0, 1.3), .14, .32),
           tube((.1, -.2, 4.7), (.9, .4, 5.7), .28, .05), tube((-.2, -.1, 4.8), (-.3, .6, 5.5), .2, .05)]
    if hump:
        return out + [tube((.7, .1, 3.6), (1.9, .9, 5.0), .9, .6), tube((1.9, .9, 5.0), (2.6, 1.8, 2.2), .55, .7), tube((2.6, 1.8, 2.2), (2.7, 2.4, .5), .75, .85)]
    return out + [tube((.8, 0, 3.6), (2.2, -.2, 2.7), .9, .65), tube((2.2, -.2, 2.7), (2.6, -.9, 1.1), .6, .8), tube((2.6, -.9, 1.1), (2.7, -1.7, .65), .85, .7),
                  tube((1.0, .2, 4.0), (1.7, .5, 5.2), .3, .04), tube((.6, .4, 4.0), (.7, 1.0, 5.4), .25, .04)]


def drone(curl_up):
    out = []
    for s in (-1, 1):
        out += [tube((s * .5, 0, 3.0), (s * .9, -.7, 1.7), .26, .18), tube((s * .9, -.7, 1.7), (s * 1.0, .2, .1), .18, .1), tube((s * 1.0, .2, .1), (s * 1.1, -.5, .08), .1, .04)]
    out += [tube((0, .1, 3.0), (0, -.2, 4.8), .35, .6), tube((0, -.3, 5.0), (0, -.6, 5.9), .42, .24), tube((0, -.6, 5.8), (-.5, -.5, 6.6), .08, .02),
            tube((0, -.6, 5.8), (.5, -.5, 6.6), .08, .02),
            tube((-.7, -.1, 4.6), (-1.5, .1, 3.6), .2, .2), tube((-1.5, .1, 3.6), (-1.6, -3.6, 2.6), .34, .02),
            tube((.7, -.1, 4.6), (1.35, -.1, 3.5), .18, .14), tube((1.35, -.1, 3.5), (1.0, -1.0, 3.1), .14, .06)]
    if curl_up:
        return out + [tube((0, .3, 3.0), (0, 1.9, 2.4), .7, .5), tube((0, 1.9, 2.4), (0, 2.6, 4.2), .5, .35), tube((0, 2.6, 4.2), (0, 1.5, 5.4), .35, .03),
                      tube((0, .5, 4.7), (0, 1.6, 3.6), .9, .5)]
    return out + [tube((0, .4, 3.0), (0, 1.6, 2.0), .65, .55), tube((0, 1.6, 2.0), (0, 1.2, .9), .55, .2),
                  tube((.25, .5, 4.6), (1.1, 1.5, 6.9), .45, .04), tube((-.25, .5, 4.6), (-1.1, 1.5, 6.9), .45, .04)]


def grub(arched):
    jaws = lambda y, z: [tube((s * .35, y, z), (s * .6, y - .8, z - .1), .17, .12) for s in (-1, 1)] + \
        [tube((s * .6, y - .8, z - .1), (s * .12, y - 1.2, z - .25), .12, .02) for s in (-1, 1)]
    if arched:
        seq = [((0, 1.6, .45), .48), ((0, .75, 1.05), .66), ((0, -.15, 1.35), .72), ((0, -.95, 1.05), .6), ((0, -1.6, 1.35), .52)]
    else:
        seq = [((0, 1.9, .3), .32), ((0, 1.0, .5), .55), ((0, .1, .75), .75), ((0, -.6, 1.4), .68), ((0, -.9, 2.2), .55)]
    out = [tube(a[0], b[0], a[1], b[1]) for a, b in zip(seq, seq[1:])]
    for p, r in seq[:-1]:
        out.append(tube((0, p[1], p[2] + r * .7), (0, p[1] + .45, p[2] + r + .55), .16, .02))
        out += [tube((s * r * .7, p[1], p[2] - r * .4), (s * (r + .3), p[1] - .1, .04), .12, .03) for s in (-1, 1)]
    return out + jaws(seq[-1][0][1] - .2, seq[-1][0][2])


def inside():
    import bpy
    import numpy as np
    from mathutils import Vector

    import look
    import stage
    bpy.ops.wm.read_factory_settings(use_empty=True)
    stage.studio(False)
    bpy.context.scene.objects["ground"].hide_render = True
    bg = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.75, 0.73, 0.68, 1), 1.0
    black = bpy.data.materials.new("black")
    black.use_nodes = True
    nt = black.node_tree
    nt.nodes.clear()
    out, emit = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    emit.inputs[0].default_value = (0, 0, 0, 1)
    nt.links.new(emit.outputs[0], out.inputs["Surface"])
    man = stage.block_player()
    man.data.materials[0] = black

    def mesh(name, verts, faces):
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(black)
        return ob

    def make(shape):
        if shape[0] == "b":
            c, s = Vector(shape[1]), shape[2]
            v = [tuple(c + Vector((x * s[0], y * s[1], z * s[2])) / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
            return mesh("b", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        a, b, r0, r1 = Vector(shape[1]), Vector(shape[2]), shape[3], shape[4]
        d = (b - a).normalized()
        u = d.orthogonal().normalized()
        w = d.cross(u)
        n = 10
        verts = [tuple(p + (u * np.cos(k * 6.2832 / n) + w * np.sin(k * 6.2832 / n)) * r) for p, r in ((a, r0), (b, r1)) for k in range(n)]
        faces = [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        return mesh("t", verts, faces)

    rows = []
    per = 64 / stage.PLAYER
    for title, shapes in (("bandit A: fist drags in front", bandit(False)), ("bandit B: arm as a hump, drags behind", bandit(True)),
                          ("drone A: tail curled over", drone(True)), ("drone B: two wing blades up, tail under", drone(False)),
                          ("grub A: arched", grub(True)), ("grub B: front reared", grub(False))):
        obs = [make(s) for s in shapes]
        strip = []
        for turn in (90, 35, 0):
            stage.stand(man, (4.6, 0, 0), turn)
            pts = np.concatenate([stage.corners(obs), stage.man_points(man)])
            cam = stage.frame(pts, turn, 12, 260, 170)
            cam.data.sensor_fit = "HORIZONTAL"
            cam.data.ortho_scale = 260 / per
            strip.append(look.shoot(260, 170))
        rows.append(stage.titled(np.concatenate(strip, 1), title))
        for o in obs:
            bpy.data.objects.remove(o)
    stage.save([rows[0:2], rows[2:4], rows[4:6]], "mobs_hive_redroot_silhouettes")


inside()
