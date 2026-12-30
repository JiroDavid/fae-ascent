"""The one standard render of a creature, the same for every one of them.

    python3 art/mobs/stage.py <kind> [--round N] [--only sheet,poses,close,shading]

Reads art/out/creatures/<kind>/<kind>.blend (art/mobs/pbr.py writes it), writes art/out/review/creatures/<kind>_*.png:
  sheet    three quarter, side, front, back with the player's height beside it, day and night, then at play size
           (a player 64 px tall): black silhouette, grey, colour
  poses    the frames of POSES in the creature's module, to prove that no joint opens, and how deep each joint is covered
  close    head, shoulder, hind leg and hooves from near
  shading  the flat facets of the old bible against smooth planes with the normal map (only when asked for)"""
import importlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "art", "out", "creatures")
REVIEW = os.path.join(ROOT, "art", "out", "review", "creatures")
TILE_W, TILE_H = 800, 720
PLAYER = 5.0


def studio(night=False):
    """Day: a warm sun, blue sky light and a cool rim. Night: a low moon and one warm lamp far off."""
    import bpy

    import look
    s = bpy.context.scene
    for o in list(s.collection.objects):
        if o.type == "LIGHT" or o.name.startswith("ground"):
            bpy.data.objects.remove(o)
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 24
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.022, 0.032, 0.062, 1) if night else (0.46, 0.55, 0.66, 1)
    bg.inputs[1].default_value = 2.2 if night else 0.85
    s.world = w
    lights = ((("moon", (52, 0, -40), 2.1, (.55, .68, 1.0)), ("moonrim", (68, 0, 150), 3.0, (.45, .6, 1.0)), ("lamp", (78, 0, 60), 1.2, (1.0, .66, .36)))
              if night else
              (("sun", (46, 0, 38), 3.3, (1.0, .93, .82)), ("rim", (62, 0, 205), 1.6, (.82, .9, 1.0)), ("fill", (70, 0, -65), .5, (.85, .9, 1.0))))
    for name, turn, power, colour in lights:
        light = bpy.data.lights.new(name, "SUN")
        light.energy, light.color, light.angle = power, colour, 0.06
        o = bpy.data.objects.new(name, light)
        o.rotation_euler = [math.radians(a) for a in turn]
        s.collection.objects.link(o)
    me = bpy.data.meshes.new("ground")
    me.from_pydata([(-4000, -4000, -.02), (4000, -4000, -.02), (4000, 4000, -.02), (-4000, 4000, -.02)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new("ground", me)
    g.data.materials.append(look.plain("floor", (0.022, 0.028, 0.038) if night else (0.20, 0.23, 0.17)))
    s.collection.objects.link(g)


def block_player():
    """The height of a player, 5 studs, standing at the origin."""
    import bmesh
    import bpy

    import look
    old = bpy.context.scene.objects.get("player")
    if old:
        bpy.data.objects.remove(old)
    mat = look.plain("player", (0.30, 0.31, 0.34))
    bm = bmesh.new()
    for size, place in (((1.2, 1.2, 1.2), (0, 0, 4.4)), ((2, 1, 1.85), (0, 0, 2.85)), ((.9, 1, 1.85), (-1.48, 0, 2.85)),
                        ((.9, 1, 1.85), (1.48, 0, 2.85)), ((.95, 1, 1.9), (-.51, 0, .95)), ((.95, 1, 1.9), (.51, 0, .95))):
        got = bmesh.ops.create_cube(bm, size=1)
        for v in got["verts"]:
            v.co = (v.co.x * size[0] + place[0], v.co.y * size[1] + place[1], v.co.z * size[2] + place[2])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.08, segments=2, affect="EDGES")
    me = bpy.data.meshes.new("player")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new("player", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def corners(objects):
    import numpy as np
    pts = []
    for o in objects:
        m = np.array(o.matrix_world)
        co = np.array([v.co for v in o.data.vertices])
        pts.append(co @ m[:3, :3].T + m[:3, 3])
    return np.concatenate(pts)


def frame(points, turn, down, w, h, margin=1.06, lens=None):
    """A camera that just holds the points. ortho unless a field of view is given."""
    import numpy as np
    from mathutils import Vector

    import look
    t, d = math.radians(turn), math.radians(down)
    way = Vector((math.sin(t) * math.cos(d), -math.cos(t) * math.cos(d), math.sin(d)))
    look_at = (-way).to_track_quat("-Z", "Y")
    right, up = np.array(look_at @ Vector((1, 0, 0))), np.array(look_at @ Vector((0, 1, 0)))
    a, b = points @ right, points @ up
    mid = right * (a.max() + a.min()) / 2 + up * (b.max() + b.min()) / 2
    depth = points @ np.array(way)
    mid = mid + np.array(way) * (depth.max() + depth.min()) / 2
    wide, tall = (a.max() - a.min()) * margin, (b.max() - b.min()) * margin
    ortho = max(wide, tall * w / h) if w >= h else max(tall, wide * h / w)
    cam = look.camera(tuple(mid), turn, down, 120, ortho=ortho)
    cam.data.sensor_fit = "AUTO"
    return cam


def save(rows, name, pad=(0.09, 0.09, 0.10)):
    """Rows of pictures; a row narrower than the widest is centred."""
    import bpy
    import numpy as np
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
    os.makedirs(REVIEW, exist_ok=True)
    im.filepath_raw, im.file_format = os.path.join(REVIEW, name + ".png"), "PNG"
    im.save()
    bpy.data.images.remove(im)
    print("sheet " + os.path.join(REVIEW, name + ".png").replace("\\", "/") + f" {w}x{h}")


def caption(text, w, h=54):
    """A strip with words, drawn by Blender itself in a scene of its own."""
    import bpy
    import numpy as np
    s = bpy.data.scenes.new("caption")
    s.render.engine = "BLENDER_WORKBENCH"
    s.display.shading.light, s.display.shading.color_type = "FLAT", "SINGLE"
    s.display.shading.single_color = (0.85, 0.83, 0.78)
    s.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("black")
    world.color = (0.009, 0.009, 0.01)
    s.world = world
    curve = bpy.data.curves.new("t", "FONT")
    curve.body, curve.size, curve.align_x, curve.align_y = text, h * .52, "CENTER", "CENTER"
    o = bpy.data.objects.new("t", curve)
    s.collection.objects.link(o)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    cam.data.type, cam.data.ortho_scale = "ORTHO", w
    cam.location = (0, 0, 100)
    s.collection.objects.link(cam)
    s.camera = cam
    s.render.resolution_x, s.render.resolution_y = w, h
    path = os.path.join(bpy.app.tempdir, "cap.png")
    s.render.filepath = path
    s.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True, scene=s.name)
    im = bpy.data.images.load(path, check_existing=False)
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    bpy.data.images.remove(im)
    bpy.data.scenes.remove(s)
    return px.reshape(h, w, 4)[::-1, :, :3].copy()


def titled(tile, text):
    import numpy as np
    return np.concatenate([caption(text, tile.shape[1], 44), tile], 0)


def beside(pts, turn, side=-1, gap=2.6):
    """A place on the floor next to the creature on the screen. side -1 left, 1 right."""
    import numpy as np
    t = math.radians(turn)
    right = np.array((math.cos(t), math.sin(t), 0))
    a = pts @ right
    edge = a.max() if side > 0 else a.min()
    return tuple(right * (edge + side * gap))


def views(body):
    """(name, turn, down, where the player stands)"""
    pts = corners(body)
    listed = (("three quarter", 40, 9, -1), ("side", 90, 3, -1), ("front", 0, 3, 1), ("back", 180, 3, 1))
    return tuple((n, t, d, beside(pts, t, s)) for n, t, d, s in listed), pts, None


def sheet(body, name, tag):
    import numpy as np

    import look
    man = block_player()
    listed, pts, _ = views(body)
    rows = []
    for night in (False, True):
        studio(night)
        row = []
        for title, turn, down, place in listed:
            stand(man, place, turn)
            frame(np.concatenate([pts, man_points(man)]), turn, down, TILE_W, TILE_H)
            row.append(titled(look.shoot(TILE_W, TILE_H), f"{title}, {'night' if night else 'day'}"))
        rows.append(row)
    rows.append(play_size(body, man))
    save([[caption(f"{name}   grey block = player, 5 studs", TILE_W * 4, 60)]] + rows, tag)


def stand(man, place, turn):
    import bpy
    man.location = place
    man.rotation_euler = (0, 0, math.radians(turn))
    bpy.context.view_layer.update()


def man_points(man):
    return corners([man])


def play_size(body, man):
    """As the game shows it on 1080p from 60 studs: a player is 64 px tall. Not enlarged."""
    import bpy
    import numpy as np

    import look
    per = 64 / PLAYER
    listed, pts, _ = views(body)
    studio(False)
    ground = bpy.context.scene.objects["ground"]
    black = look.plain("black", (0, 0, 0), False)
    black.node_tree.nodes.clear()
    out = black.node_tree.nodes.new("ShaderNodeOutputMaterial")
    emit = black.node_tree.nodes.new("ShaderNodeEmission")
    emit.inputs[0].default_value = (0, 0, 0, 1)
    black.node_tree.links.new(emit.outputs[0], out.inputs["Surface"])
    keep = {o: o.data.materials[0] for o in body + [man]}
    rows = []
    w, h = TILE_W * 4 // 3, 300
    for mode in ("silhouette", "grey", "colour"):
        world = bpy.context.scene.world
        bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
        if mode == "silhouette":
            ground.hide_render = True
            bg.inputs[0].default_value, bg.inputs[1].default_value = (0.75, 0.73, 0.68, 1), 1.0
            for o in keep:
                o.data.materials[0] = black
        else:
            studio(False)
            ground = bpy.context.scene.objects["ground"]
            for o, m in keep.items():
                o.data.materials[0] = m
        strip = []
        for title, turn, down, place in (listed[1], listed[0], listed[2]):
            stand(man, place, turn)
            allp = np.concatenate([pts, man_points(man)])
            cam = frame(allp, turn, 12, w // 3, h)
            cam.data.sensor_fit = "HORIZONTAL"
            cam.data.ortho_scale = (w // 3) / per
            strip.append(look.shoot(w // 3, h))
        tile = np.concatenate(strip, 1)
        if mode == "grey":
            lum = tile @ np.array((.2126, .7152, .0722), np.float32)
            tile = np.repeat(lum[..., None], 3, 2)
        rows.append(titled(tile, f"{mode} at play size"))
    for o, m in keep.items():
        o.data.materials[0] = m
    return rows


# ---------------------------------------------------------------- poses

def posed(kind, body, names):
    """name -> matrix per object, from the same solver the clips will use."""
    from mathutils import Matrix

    import fourleg
    import skeleton as S
    with open(os.path.join(OUT, kind, kind + ".rig.json")) as f:
        card = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    animal = fourleg.Animal(kind, joints, (), 9, 12)
    poses = importlib.import_module(kind).POSES
    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    out = {}
    for name in names:
        clip = animal.clip(name, 1)
        clip.key(0, **{**{p: (0, 0, 0, 0) for p in fourleg.PAWS}, "ride": (0, 0, 0), **poses[name]})
        clip.lies = name == "fallen"
        frames = clip.frames()
        if clip.lies:
            S.prop(animal.skeleton, animal.points, frames, "Neck", [p for p in animal.points if p.startswith(("Head", "Jaw", "Antler"))])
        parts = animal.skeleton.pose(frames[0])
        out[name] = {}
        for part, cf in parts.items():
            m = Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1)))
            out[name][part] = M @ m @ M.inverted()
        for paw, v in clip.miss[0].items():
            if v > .1:
                print(f"!! pose {name}: {paw} misses its place by {v:.2f}")
    return out, card


def joint_cover(body, card):
    """How far inside both neighbours every pivot lies. A ball that size is shared, so no turn can open the joint."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    trees = {o.name: BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]) for o in body}

    def depth(part, q):
        near, normal, _, far = trees[part].find_nearest(q)
        ways = [Vector(w).normalized() for w in ((.31, .17, .93), (-.9, .2, -.3), (.1, -.95, .2))]
        inside = 0
        for w in ways:
            hit, n, _, _ = trees[part].ray_cast(q, w)
            inside += hit is not None and n.dot(w) > 0
        return far if inside >= 2 else -far
    worst = []
    for j in card["joints"]:
        if j["parent"] == "HumanoidRootPart":
            continue
        q = Vector(j["pivot"])
        worst.append((min(depth(j["parent"], q), depth(j["child"], q)), j["name"]))
    print("sheet joint cover in studs: " + ", ".join(f"{n} {d:.2f}" for d, n in worst if "Right" not in n))
    bad = [n for d, n in worst if d < .08]
    if bad:
        print("!! joints with too little cover: " + ", ".join(bad))


def pose_sheet(kind, body, name, tag):
    import numpy as np

    import look
    names = list(importlib.import_module(kind).POSES)
    mats, card = posed(kind, body, names)
    joint_cover(body, card)
    studio(False)
    man = block_player()
    rows, row = [], []
    for pose in names:
        for o in body:
            o.matrix_world = mats[pose][o.name]
        import bpy
        bpy.context.view_layer.update()
        pts = corners(body)
        stand(man, beside(pts, 72), 72)
        frame(np.concatenate([pts, man_points(man)]), 72, 8, 1066, 820)
        row.append(titled(look.shoot(1066, 820), pose))
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    for o in body:
        o.matrix_world = mats["standing"][o.name]
    save([[caption(f"{name}: posed test frames", 1066 * 3, 60)]] + rows, tag)


def close_sheet(body, name, tag):
    """Near enough to judge the surface."""
    import look
    studio(False)
    mod = importlib.import_module(tag.split("_close")[0])
    rows, row = [], []
    for title, target, turn, down, size in mod.CLOSE:
        look.camera(target, turn, down, 80, ortho=size).data.sensor_fit = "AUTO"
        row.append(titled(look.shoot(1000, 900), title))
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    save(rows, tag)


def shading_sheet(kind, body, name, tag):
    """A: the old bible, planned facets and flat shading, colour only. B: smooth planes, hard edges, weighted normals
    and the baked normal map. Head and shoulder, near and at play distance, day and night."""
    import bpy
    import numpy as np

    import look
    flat_objects = []
    for o in body:
        me = o.data.copy()
        f = bpy.data.objects.new(o.name + "_flat", me)
        bpy.context.scene.collection.objects.link(f)
        have = sum(len(p.vertices) - 2 for p in me.polygons)
        area = sum(p.area for p in me.polygons)
        d = f.modifiers.new("d", "DECIMATE")
        # facets about 0.6 studs on a side
        d.ratio = min(1, area / 0.17 / have)
        d.use_collapse_triangulate = True
        baked = bpy.data.meshes.new_from_object(f.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        f.modifiers.clear()
        f.data = baked
        if "custom_normal" in baked.attributes:
            baked.attributes.remove(baked.attributes["custom_normal"])
        for p in baked.polygons:
            p.use_smooth = False
        m = o.data.materials[0].copy()
        nt = m.node_tree
        bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
        for link in list(bsdf.inputs["Normal"].links):
            nt.links.remove(link)
        baked.materials.clear()
        baked.materials.append(m)
        flat_objects.append(f)
    print(f"sheet flat version: {sum(len(o.data.polygons) for o in flat_objects)} triangles against {sum(len(o.data.polygons) for o in body)}")
    mod = importlib.import_module(kind)
    same = []
    for o in body:
        me = o.data.copy()
        if "custom_normal" in me.attributes:
            me.attributes.remove(me.attributes["custom_normal"])
        for p in me.polygons:
            p.use_smooth = False
        m = flat_objects[0].data.materials[0]
        me.materials.clear()
        me.materials.append(m)
        f = bpy.data.objects.new(o.name + "_same", me)
        bpy.context.scene.collection.objects.link(f)
        same.append(f)
    variants = (("A flat, facets of 0.6 studs", flat_objects), ("A2 flat, the same triangles as B", same), ("B smooth planes, normal map", body))
    everything = flat_objects + same + body
    rows = []
    for label, objects in variants:
        row = []
        for night in (False, True):
            studio(night)
            for o in everything:
                o.hide_render = o not in objects
            _, target, turn, down, size = mod.CLOSE[0]
            look.camera(target, turn, down, 80, ortho=size).data.sensor_fit = "AUTO"
            row.append(titled(look.shoot(1000, 900), f"{label}: close, {'night' if night else 'day'}"))
            # play distance: 60 studs, 70 degrees of view on a 1080 screen, the middle of the screen cut out
            cam = look.camera((0, -2.0, 8.5), 50, 8, 60, fov=70)
            cam.data.sensor_fit = "VERTICAL"
            px = look.shoot(1920, 1080)
            crop = px[540 - 150:540 + 150, 960 - 170:960 + 170]
            row.append(titled(np.kron(crop, np.ones((3, 3, 1), np.float32))[0:900, 10:1010], f"{label}: 60 studs, 3x"))
        rows.append(row)
    for o in same:
        bpy.data.objects.remove(o)
    for o in body:
        o.hide_render = False
    for o in flat_objects:
        bpy.data.objects.remove(o)
    save(rows, tag)


def kit_sheet(pieces):
    """Every kit piece in plain clay."""
    import bpy
    import numpy as np
    from mathutils import Vector

    import look
    studio(False)
    bpy.context.scene.objects["ground"].hide_render = True
    bg = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.16, 0.17, 0.19, 1)
    clay = look.plain("clay", (0.55, 0.45, 0.33))
    next(n for n in clay.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = .6
    rows, row = [], []
    for name, (v, f) in pieces.items():
        me = bpy.data.meshes.new(name)
        me.from_pydata(v, [], f)
        me.materials.append(clay)
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(38))
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        holes = sum(1 for e in bm.edges if len(e.link_faces) != 2)
        bm.free()
        if holes:
            print(f"!! kit {name}: {holes} open edges")
        frame(corners([o]), 35, 22, 480, 440, 1.15)
        row.append(titled(look.shoot(480, 440), f"{name}  {sum(len(p.vertices) - 2 for p in me.polygons)} tris"))
        bpy.data.objects.remove(o)
        if len(row) == 6:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    save(rows, "parts_kit")


def inside(args):
    import bpy
    kind = args[0]
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, kind, kind + ".blend"))
    with open(os.path.join(OUT, kind, kind + ".rig.json")) as f:
        card = json.load(f)
    body = [bpy.context.scene.objects[p] for p in card["parts"]]
    only = args[args.index("--only") + 1].split(",") if "--only" in args else ("sheet", "poses", "close")
    end = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    name = f"{card['name']}, {card['tris']} triangles"
    if "sheet" in only:
        sheet(body, name, kind + end)
    if "close" in only:
        close_sheet(body, name, kind + "_close" + end)
    if "shading" in only:
        shading_sheet(kind, body, name, kind + "_shading" + end)
    if "poses" in only:
        pose_sheet(kind, body, name, kind + "_poses" + end)


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        import build
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
