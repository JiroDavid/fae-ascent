"""Pictures of the umbrella and the fan: each tier alone (both states, face on and from the side), and in the fists of
the six block body, seen from the game camera and as a black shape at 30 studs.
    python3 art/weapons/night_soft_look.py sheet|hands|far [tier...]"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out", "night_soft")
SHOTS = os.path.join(ART, "out", "work", "night31", "models", "soft")
sys.path[:0] = [os.path.join(ART, "mobs"), ART, HERE, os.path.join(ART, "combat"), os.path.join(ART, "combat", "r6")]
TIERS = ("wood", "iron", "fae", "warden")
PARTS = ("umbrella", "umbrella_open", "fan", "fan_open")


def name_of(part, tier):
    kind, _, state = part.partition("_")
    return f"HW_{kind}_{tier}" + ("_open" if state else "")


def load():
    import bpy
    from mathutils import Matrix
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "night_soft.blend"))
    meshes = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
    for o in meshes.values():
        if o.name.endswith("_Glow"):
            continue
        img = bpy.data.images.load(os.path.join(OUT, o.name + ".png"))
        mat = o.data.materials[0]
        tex = next((n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"), None)
        if tex:
            tex.image = img
    with bpy.data.libraries.load(os.path.join(OUT, "night_soft_warden.blend")) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("HW_")]
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
        meshes[o.name] = o
    for o in meshes.values():
        o.hide_render = True
    return meshes


def stage(back=(0.55, 0.6, 0.68)):
    import look
    s = look.stage(sun=3.0, sky=0.8, ground=False, back=back)
    s.render.engine = "BLENDER_EEVEE"
    return s


def shot(path, centre, wide, size, way=(0, -1, 0), persp=None):
    import bpy
    from mathutils import Vector
    s = bpy.context.scene
    cam = s.camera
    if not cam:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        s.collection.objects.link(cam)
        s.camera = cam
    w = Vector(way).normalized()
    cam.location = Vector(centre) + w * (persp[0] if persp else 60)
    cam.rotation_euler = (-w).to_track_quat("-Z", "Y").to_euler()
    cam.data.clip_end = 500
    if persp:
        cam.data.type, cam.data.sensor_fit = "PERSP", "VERTICAL"
        cam.data.angle = math.radians(persp[1])
    else:
        cam.data.type, cam.data.ortho_scale = "ORTHO", wide
    s.render.resolution_x, s.render.resolution_y = size
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


def copy(o, m):
    import bpy
    ob = bpy.data.objects.new("c", o.data.copy())
    ob.data.transform(m)
    if m.determinant() < 0:
        ob.data.flip_normals()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def put(meshes, name, m):
    made = [copy(meshes[name], m)]
    if name + "_Glow" in meshes:
        made.append(copy(meshes[name + "_Glow"], m))
    return made


def sheet(tiers):
    from mathutils import Matrix
    meshes = load()
    stage()
    for tier in tiers:
        made = []
        for i, part in enumerate(PARTS):
            x = (0, 4.6, 9.4, 15.2)[i]
            made += put(meshes, name_of(part, tier), Matrix.Translation((x, 0, 0)))
            turned = Matrix.Translation((x, 0, -8.6)) @ Matrix.Rotation(math.radians(48), 4, "Z")
            if "umbrella" in part:
                turned = Matrix.Translation((x, 0, -8.6)) @ Matrix.Rotation(math.radians(-38), 4, "X") \
                    @ Matrix.Rotation(math.radians(22), 4, "Z")
            made += put(meshes, name_of(part, tier), turned)
        shot(os.path.join(SHOTS, f"sheet_{tier}.png"), (7.8, 0, -1.9), 22.5, (2000, 1440))
        for o in made:
            o.hide_render = True


def holds():
    """(part, hand, pose changes): the way each is carried ready."""
    from clip6 import fist
    base = {"hips": (0, -0.3, 0, -4, -18, 0), "head": (0, 0, 0), "right_foot": (0.85, 0.6, 0, -28), "left_foot": (-0.7, -0.7, 0, 6)}
    idle_r = fist("right", (0.3, -0.92, -0.2), (0.3, -0.15, -0.95), (0, 1, 0))
    idle_l = fist("left", (-0.3, -0.92, -0.2), (-0.3, -0.15, -0.95), (0, 1, 0))
    return {
        "umbrella": dict(base, right=fist("right", (0.75, -0.6, -0.4), (0.22, 0.95, -0.2), (1, 0, 0)), left=idle_l),
        "umbrella_open": dict(base, right=fist("right", (0.35, -0.35, -0.88), (-0.06, 0.98, 0.18), (1, 0, 0)), left=idle_l),
        "fan": dict(base, right=idle_r, left=fist("left", (-0.75, -0.55, -0.4), (-0.3, 0.95, -0.1), (1, 0, 0))),
        "fan_open": dict(base, right=idle_r, left=fist("left", (-0.95, -0.12, -0.3), (-0.12, 0.99, -0.05), (1, 0, -0.25))),
    }


def body(meshes, part, tier, at, mats):
    import bpy
    from mathutils import Matrix
    import body6 as B
    import clip6
    import warden_look as L
    pose = holds()[part]
    clip = clip6.Six("guard", "fan" if "fan" in part else "umbrella", 1, pose)
    clip.guard(0)
    parts, _ = B.solve(clip.sample(0))
    made = []
    for name in B.PARTS:
        L.block(B.SIZES[name], L.matrix(parts[name]), mats[name])
        o = bpy.context.object
        o.data.transform(at)
        made.append(o)
    face = parts["Head"]
    hand = "LW" if "fan" in part else "RW"
    made += put(meshes, name_of(part, tier), at @ L.UP @ L.matrix(parts[hand]) @ L.TO_WEAPON)
    return made


def block_mats():
    import look
    skin, cloth, leg = look.plain("skin", (0.62, 0.38, 0.27)), look.plain("torso", (0.09, 0.11, 0.16)), look.plain("leg", (0.035, 0.032, 0.035))
    return {"Torso": cloth, "Head": skin, "RA": skin, "LA": skin, "RL": leg, "LL": leg}


def hands(tiers):
    from mathutils import Matrix
    meshes = load()
    stage()
    mats = block_mats()
    for tier in tiers:
        rows = []
        # front quarter, then the game camera: behind, above
        for tag, way in (("front", (0.45, 1, 0.18)), ("back", (-0.35, -1, 0.3))):
            cells = []
            for part in PARTS:
                made = body(meshes, part, tier, Matrix(), mats)
                path = os.path.join(SHOTS, f"_{tag}_{part}.png")
                shot(path, (0, 0.4, 0.8), 10.5, (600, 680), way)
                cells.append(path)
                for o in made:
                    o.hide_render = True
            rows.append(cells)
        join(rows, os.path.join(SHOTS, f"hands_{tier}.png"))


def far(tiers):
    """Black shapes 30 studs away through the game's 70 degree camera on a 1080 high screen, cut out and not scaled."""
    from mathutils import Matrix
    import look
    meshes = load()
    stage(back=(0.8, 0.82, 0.85))
    black = look.plain("black", (0, 0, 0))
    mats = {n: black for n in ("Torso", "Head", "RA", "LA", "RL", "LL")}
    rows = []
    for tier in tiers:
        cells = []
        for part in PARTS:
            made = body(meshes, part, tier, Matrix(), mats)
            for o in made:
                o.data.materials.clear()
                o.data.materials.append(black)
                for f in o.data.polygons:
                    f.material_index = 0
            path = os.path.join(SHOTS, f"_far_{tier}_{part}.png")
            shot(path, (0, 0, 0.8), 0, (1920, 1080), (0.25, -1, 0.2), (30, 70))
            cells.append(path)
            for o in made:
                o.hide_render = True
        rows.append(cells)
    join(rows, os.path.join(SHOTS, "far_30_studs.png"), crop=(810, 390, 1110, 660))


def join(rows, path, crop=None):
    """pictures side by side, with Blender's own image buffers (no Pillow in there)."""
    import bpy
    import numpy as np
    grid = []
    for row in rows:
        line = []
        for p in row:
            im = bpy.data.images.load(p, check_existing=False)
            w, h = im.size
            px = np.empty(w * h * 4, np.float32)
            im.pixels.foreach_get(px)
            bpy.data.images.remove(im)
            a = px.reshape(h, w, 4)[::-1]
            if crop:
                a = a[crop[1]:crop[3], crop[0]:crop[2]]
            line.append(a)
            os.remove(p)
        grid.append(np.concatenate(line, 1))
    a = np.concatenate(grid, 0)[::-1]
    im = bpy.data.images.new("join", a.shape[1], a.shape[0], alpha=True)
    im.pixels.foreach_set(a.ravel().astype(np.float32))
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()
    bpy.data.images.remove(im)


if __name__ == "__main__":
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        os.makedirs(SHOTS, exist_ok=True)
        dict(sheet=sheet, hands=hands, far=far)[args[0]](args[1:] or list(TIERS))
    else:
        import importlib.util
        spec = importlib.util.spec_from_file_location("mobbuild", os.path.join(ART, "mobs", "build.py"))
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("CHECK", "!!"))
