"""python3 art/mobs/lineup.py [kind ...] [--size 1800]    every enemy in its idle pose next to a player, true to size: renders/lineup.jpg
Four rows: the row in colour, the same in black, and each of them as small as a player sees it (12, 30 and 60 studs)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
KINDS = ("slime", "boar", "wolf", "spitter", "oni", "wendigo", "bramble_witch", "thorn_golem")


def player(look, bpy, x):
    """A plain figure of a player's size with a sword."""
    skin, cloth = look.plain("skin", (.75, .55, .42)), look.plain("cloth", (.12, .16, .30))
    steel = look.plain("steel", (.6, .65, .7))
    out = []
    for size, at, mat in (((1.2, 1.2, 1.2), (0, 0, 4.6), skin), ((2, 1, 2), (0, 0, 3), cloth), ((.95, 1, 2), (-1.5, 0, 3), skin), ((.95, 1, 2), (1.5, 0, 3), skin),
                          ((.95, 1, 2), (-.5, 0, 1), cloth), ((.95, 1, 2), (.5, 0, 1), cloth), ((.25, 3.6, .5), (-1.5, -1.6, 2), steel)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(at[0] + x, at[1], at[2]))
        o = bpy.context.object
        o.scale = size
        o.data.materials.append(mat)
        out.append(o)
    return out


def inside(args):
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    import animate
    import look
    import skeleton as S
    kinds = [a for a in args if a in KINDS] or KINDS
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    x, things, every = 0, {}, []
    look.stage()
    for kind in kinds:
        card, skeleton, clips = animate.load(kind, ("idle",))
        with bpy.data.libraries.load(os.path.join(HERE, "work", kind + ".blend")) as (src, dst):
            dst.objects = [n for n in src.objects if n in card["parts"]]
        parts = skeleton.pose(S.replay(clips["idle"], 0, skeleton.names)[0])
        k, group = card["scale"], []
        for o in dst.objects:
            bpy.context.scene.collection.objects.link(o)
            cf = parts[o.name.split(".")[0]]
            m = M @ Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1))) @ M.inverted()
            o.matrix_world = Matrix.Scale(k, 4) @ m
            group.append(o)
        bpy.context.view_layer.update()
        xs = [(o.matrix_world @ v.co).x for o in group if not o.name.startswith("Whip") for v in o.data.vertices]
        shift = x - min(xs)
        for o in group:
            o.matrix_world = Matrix.Translation((shift, 0, 0)) @ o.matrix_world
        things[kind] = (group, shift + (min(xs) + max(xs)) / 2)
        x += max(xs) - min(xs) + 2.2
        every += group
    man = player(look, bpy, x + 2)
    things["player"] = (man, x + 2)
    every += man
    wide, size = x + 6, int(args[args.index("--size") + 1]) if "--size" in args else 1800
    rows = []

    def row():
        look.camera((wide / 2 - 1, 0, 8.5), 0, 9, 120, ortho=wide).data.sensor_fit = "AUTO"
        rows.append([look.shoot(size, int(size * 21 / wide))])

    def small():
        for far in (30, 60):
            line = []
            for kind, (group, mid) in things.items():
                for o in every:
                    o.hide_render = o not in group
                # his own camera stands 12 studs behind him and a little higher, the field of view is 70 on a 1080 screen
                look.camera((mid, 0, 4), 25, 8, far, fov=70)
                s = bpy.context.scene
                s.render.use_border = s.render.use_crop_to_border = False
                px = look.shoot(1440, 810)
                w = size // len(things)
                line.append(px[405 - 170:405 + 100, 720 - w // 2:720 - w // 2 + w])
            rows.append(line)
        for o in every:
            o.hide_render = False
    row()
    small()
    black = look.plain("black", (0, 0, 0))
    for o in every:
        o.data.materials.clear()
        o.data.materials.append(black)
        for f in o.data.polygons:
            f.material_index = 0
    row()
    small()
    look.sheet(rows, "lineup.jpg")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        import build
        build.blender(os.path.abspath(__file__), sys.argv[1:])
