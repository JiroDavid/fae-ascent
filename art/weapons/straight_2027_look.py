"""Pictures of the straight scythe and umbrella, into art/out/straight_weapons/shots/ and the two overviews.
    python3 art/weapons/straight_2027_look.py [sheets] [play] [refs] [overview]"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
OUT = os.path.join(ART, "out", "straight_weapons")
SHOTS = os.path.join(OUT, "shots")
sys.path[:0] = [os.path.join(ART, "mobs"), ART, HERE]
TIERS = ("wood", "iron", "fae", "warden")
SUFFIX = "_s01"


def load():
    import bpy
    std, war = (os.path.join(OUT, f"straight_{k}.blend") for k in ("std", "warden"))
    bpy.ops.wm.open_mainfile(filepath=std)
    meshes = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
    if os.path.exists(war):
        with bpy.data.libraries.load(war) as (src, dst):
            dst.objects = [n for n in src.objects if n.startswith("HW_")]
        for o in dst.objects:
            bpy.context.scene.collection.objects.link(o)
            meshes[o.name] = o
    for o in meshes.values():
        o.hide_render = True
    return meshes


def stage(back, sun=3.0, sky=0.8):
    import bpy
    import look
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o, do_unlink=True)
    s = look.stage(sun=sun, sky=sky, ground=False, back=back)
    s.render.engine = "BLENDER_EEVEE"
    return s


def shot(path, centre, wide, size, way=(0, -1, 0), persp=None, up="Y"):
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
    cam.rotation_euler = (-w).to_track_quat("-Z", up).to_euler()
    cam.data.clip_end = 500
    if persp:
        cam.data.type, cam.data.sensor_fit = "PERSP", "VERTICAL"
        cam.data.angle = math.radians(persp[1])
    else:
        cam.data.type, cam.data.sensor_fit, cam.data.ortho_scale = "ORTHO", "AUTO", wide
    s.render.resolution_x, s.render.resolution_y = size
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


def put(meshes, name, m):
    import bpy
    made = []
    for n in (name, name + "_Glow"):
        if n in meshes:
            ob = bpy.data.objects.new("c", meshes[n].data.copy())
            ob.data.transform(m)
            bpy.context.scene.collection.objects.link(ob)
            made.append(ob)
    return made


def join(rows, path):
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
            line.append(px.reshape(h, w, 4)[::-1])
            os.remove(p)
        grid.append(np.concatenate(line, 1))
    a = np.concatenate(grid, 0)[::-1]
    im = bpy.data.images.new("join", a.shape[1], a.shape[0], alpha=True)
    im.pixels.foreach_set(a.ravel().astype(np.float32))
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()
    bpy.data.images.remove(im)


def cells(meshes, names, views, tag):
    """one cell a mesh a view"""
    from mathutils import Matrix
    rows = []
    names = [n for n in names if n in meshes]
    for vi, (way, centre, wide, size, turn) in enumerate(views):
        row = []
        for i, name in enumerate(names):
            made = put(meshes, name, turn if turn is not None else Matrix())
            p = os.path.join(SHOTS, f"_{tag}_{vi}_{i}.png")
            shot(p, centre, wide, size, way)
            row.append(p)
            for o in made:
                o.hide_render = True
        rows.append(row)
    return rows


def sheets(meshes):
    stage((0.55, 0.6, 0.68))
    scy = [f"HW_scythe_{t}" for t in TIERS]
    join(cells(meshes, scy, [((0, -1, 0), (-1.5, 0, 2.1), 9.6, (560, 960), None)], "sa"), os.path.join(SHOTS, "scythe_side.png"))
    join(cells(meshes, scy, [((0, -1, 0), (-1.55, 0, 4.9), 6.6, (900, 660), None)], "sd"), os.path.join(SHOTS, "scythe_heads.png"))
    join(cells(meshes, scy, [((.2, -1, .1), (-.1, 0, 5.3), 2.8, (700, 640), None), ((0.45, -0.7, -0.6), (-1.5, 0, 4.4), 6.4, (700, 560), None),
                             ((1, -0.05, 0), (0, 0, 2.1), 9.6, (700, 960), None)], "sb"), os.path.join(SHOTS, "scythe_close.png"))
    shut = [f"HW_umbrella_{t}" for t in TIERS]
    opened = [f"HW_umbrella_{t}_open" for t in TIERS]
    join(cells(meshes, shut, [((0, -1, 0), (0, 0, 1.8), 8.0, (460, 1000), None)], "ua"), os.path.join(SHOTS, "closed_side.png"))
    join(cells(meshes, shut, [((0.5, -0.6, -0.5), (0, 0, 1.4), 2.7, (600, 600), None), ((0, -1, .2), (0, 0, 4.9), 2.2, (600, 400), None)], "ub"),
         os.path.join(SHOTS, "closed_close.png"))
    join(cells(meshes, opened, [((0, -1, 0), (0, 0, 1.8), 8.0, (760, 760), None), ((0, -0.75, 0.66), (0, 0, 3.3), 8.0, (760, 700), None)], "uc"),
         os.path.join(SHOTS, "open_side.png"))
    join(cells(meshes, opened, [((0, 0, 1), (0, 0, 3.6), 7.8, (760, 760), None), ((0, -0.5, -0.86), (0, 0, 3.0), 7.8, (760, 760), None)], "ud"),
         os.path.join(SHOTS, "open_top_below.png"))
    join(cells(meshes, opened, [((.3, -0.8, .55), (0, -2.9, 3.6), 3.0, (760, 600), None)], "ue"), os.path.join(SHOTS, "open_rim.png"))


def figure(meshes, kind, name, at):
    """a block figure 5 studs tall with the weapon in its right hand"""
    import bpy
    import look
    from mathutils import Matrix, Vector
    made = []
    mats = dict(skin=look.plain("skin", (0.62, 0.38, 0.27)), cloth=look.plain("torso", (0.09, 0.11, 0.16)),
                leg=look.plain("leg", (0.035, 0.032, 0.035)))

    def box(size, c, mat):
        bpy.ops.mesh.primitive_cube_add(size=1, location=Vector(c) + Vector(at))
        o = bpy.context.object
        o.scale = size
        o.data.materials.append(mats[mat])
        made.append(o)
    box((2, 1, 2), (0, 0, 0), "cloth")
    box((1.2, 1.2, 1.2), (0, 0, 1.65), "skin")
    for x in (-0.5, 0.5):
        box((0.95, 1, 2), (x, 0, -2.0), "leg")
    box((1, 1, 2), (-1.55, 0, 0), "skin")
    box((1, 2, 1), (1.55, -0.5, 0.35), "skin")
    hand = Vector(at) + Vector((1.55, -1.2, 0.35))
    if kind == "scythe":
        turn = Matrix.Rotation(math.radians(38), 4, "Y")
    elif kind == "open":
        turn = Matrix.Rotation(math.radians(24), 4, "Y") @ Matrix.Rotation(math.radians(-18), 4, "X")
    else:
        turn = Matrix.Rotation(math.radians(62), 4, "Y")
    made += put(meshes, name, Matrix.Translation(hand) @ turn)
    return made


def play(meshes):
    """the game camera: about 18 studs off, 70 degrees, a dusk sky"""
    stage((0.16, 0.14, 0.24), sun=1.4, sky=0.55)
    for kind, mesh in (("scythe", "HW_scythe_{}"), ("closed", "HW_umbrella_{}"), ("open", "HW_umbrella_{}_open")):
        row = []
        for tier in TIERS:
            if mesh.format(tier) not in meshes:
                continue
            made = figure(meshes, kind, mesh.format(tier), (0, 0, 0))
            p = os.path.join(SHOTS, f"_p_{kind}_{tier}.png")
            shot(p, (0.6, 0, 1.4), 0, (640, 640), (0.25, -1, 0.25), (17, 38), up="Y")
            row.append(p)
            for o in made:
                o.hide_render = True
        join([row], os.path.join(SHOTS, f"play_{kind}.png"))


def refs(meshes):
    """each weapon held the way its reference picture shows it, on the same dark ground"""
    from mathutils import Matrix
    stage((0.03, 0.03, 0.045), sun=3.2, sky=1.5)
    row = lambda names, views, out: join(cells(meshes, names, views, "r"), os.path.join(SHOTS, out))
    lean = Matrix.Rotation(math.radians(-52), 4, "Y")
    row([f"HW_scythe_{t}" for t in TIERS], [((0, -1, 0), (-3.2, 0, 1.6), 9.6, (425, 557), lean)], "ref_scythe.png")
    lean = Matrix.Rotation(math.radians(207), 4, "Y") @ Matrix.Rotation(math.radians(0), 4, "Z")
    row([f"HW_umbrella_{t}" for t in TIERS], [((0, -1, -.25), (-.8, 0, -1.6), 7.9, (430, 740), lean)], "ref_closed.png")
    lean = Matrix.Rotation(math.radians(28), 4, "Y") @ Matrix.Rotation(math.radians(38), 4, "X")
    row([f"HW_umbrella_{t}_open" for t in TIERS], [((0, -1, 0), (1.1, -1.2, 2.3), 8.8, (415, 481), lean)], "ref_open.png")


def overview(meshes):
    from mathutils import Matrix
    stage((0.2, 0.22, 0.3), sun=2.6, sky=0.75)
    os.makedirs(SHOTS, exist_ok=True)
    scy = [f"HW_scythe_{t}" for t in TIERS]
    join(cells(meshes, scy, [((0, -1, 0), (-1.5, 0, 2.17), 9.9, (640, 990), None),
                             ((0.35, -0.8, -0.45), (-1.5, 0, 4.5), 7.0, (640, 540), None)], "os"),
         os.path.join(OUT, "scythe_overview.png"))
    shut = [f"HW_umbrella_{t}" for t in TIERS]
    opened = [f"HW_umbrella_{t}_open" for t in TIERS]
    join(cells(meshes, opened, [((0, -0.8, 0.6), (0, 0, 2.9), 8.0, (600, 600), None),
                                ((0, -0.55, -0.84), (0, 0, 3.0), 8.0, (600, 600), None),
                                ((0, -1, 0), (0, 0, 1.8), 8.0, (600, 640), None)], "oo")
         + cells(meshes, shut, [((0, -1, 0), (0, 0, 1.8), 7.9, (600, 900), None)], "oc"),
         os.path.join(OUT, "umbrella_overview.png"))


if __name__ == "__main__":
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:] or ["sheets", "play", "overview"]
        os.makedirs(SHOTS, exist_ok=True)
        meshes = load()
        for a in args:
            dict(sheets=sheets, play=play, refs=refs, overview=overview)[a](meshes)
    else:
        import importlib.util
        spec = importlib.util.spec_from_file_location("mobbuild", os.path.join(ART, "mobs", "build.py"))
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("CHECK", "!!"))
