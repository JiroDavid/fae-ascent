"""Pictures of a creature: turnaround, silhouettes at play size and the grey line-up next to a player."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "renders")


def stage(sun=2.6, sky=0.75, ground=True, back=(0.62, 0.68, 0.70)):
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (*back, 1), sky
    s.world = w
    for name, turn, power, colour in (("key", (48, 0, 35), sun, (1, .95, .87)), ("rim", (60, 0, 200), sun * .45, (.8, .9, 1))):
        l = bpy.data.lights.new(name, "SUN")
        l.energy, l.color, l.angle = power, colour, 0.1
        o = bpy.data.objects.new(name, l)
        o.rotation_euler = [math.radians(a) for a in turn]
        s.collection.objects.link(o)
    if ground:
        me = bpy.data.meshes.new("ground")
        me.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)])
        o = bpy.data.objects.new("ground", me)
        o.data.materials.append(plain("ground", (0.36, 0.44, 0.30)))
        s.collection.objects.link(o)
    return s


def plain(name, colour, emit=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value = 0.9
    if emit:
        b.inputs["Emission Color"].default_value = (*colour, 1)
        b.inputs["Emission Strength"].default_value = 1.2
    return m


def camera(target, turn, down, far, lens=None, ortho=None, fov=None):
    """turn 0 looks at the front, 90 at the creature's left side."""
    s = bpy.context.scene
    cam = s.camera
    if not cam:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        s.collection.objects.link(cam)
        s.camera = cam
    t, d = math.radians(turn), math.radians(down)
    way = Vector((math.sin(t) * math.cos(d), -math.cos(t) * math.cos(d), math.sin(d)))
    cam.location = Vector(target) + way * far
    cam.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler()
    cam.data.clip_end = 1000
    if ortho:
        cam.data.type, cam.data.ortho_scale = "ORTHO", ortho
    else:
        cam.data.type, cam.data.sensor_fit = "PERSP", "VERTICAL"
        cam.data.angle = math.radians(fov or 40)
    return cam


def shoot(w, h):
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = w, h
    path = os.path.join(bpy.app.tempdir, "shot.png")
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path, check_existing=False)
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    bpy.data.images.remove(im)
    return px.reshape(h, w, 4)[::-1, :, :3].copy()


def sheet(rows, name):
    """Rows of pictures of one height into one file."""
    wide = max(sum(p.shape[1] for p in r) for r in rows)
    out = []
    for r in rows:
        line = np.concatenate(r, 1)
        pad = np.ones((line.shape[0], wide - line.shape[1], 3), np.float32) * 0.9
        out.append(np.concatenate([line, pad], 1))
    img = np.concatenate(out, 0)[::-1]
    h, w = img.shape[:2]
    im = bpy.data.images.new("sheet", w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = img
    im.pixels.foreach_set(px.ravel())
    os.makedirs(SHOTS, exist_ok=True)
    im.filepath_raw, im.file_format = os.path.join(SHOTS, name + (".png" if not name.endswith(".jpg") else "")), "PNG"
    if name.endswith(".jpg"):
        im.file_format = "JPEG"
    im.save()
    print("look " + im.filepath_raw.replace("\\", "/"))


def turnaround(body, name, height, px=520, wide=1):
    """Design units: the objects as built."""
    mid = (0, 0, height * 0.5)
    big = [shoot(px, px) for a in (0, 40, 90, 180, 320) if camera(mid, a, 8, 60, ortho=height * 1.32 * wide)]
    up = [shoot(px, px) for t, a, d, o in ((body.face, 0, 4, .42), (body.face, 35, 5, .42), (body.face, 90, 5, .42), (mid, 30, 40, 1.35 * wide), (mid, 200, 35, 1.35 * wide))
          if camera(t, a, d, 60, ortho=height * o)]
    sheet([big, up], name + "_turn")


def compare(body, name, height):
    """The full creature and the light one, close and as far away as the light one is meant for."""
    keep = {p: o.data for p, o in body.objects.items()}
    rows = []
    for lite in (False, True):
        for p, o in body.objects.items():
            o.data = body.lites[p] if lite else keep[p]
        row = []
        for a, z, zoom in ((25, .5, 1.3), (200, .5, 1.3), (20, .8, .55)):
            camera((0, 0, height * z), a, 8, 60, ortho=height * zoom)
            row.append(shoot(480, 480))
        rows.append(row)
    for p, o in body.objects.items():
        o.data = keep[p]
    sheet(rows, name + "_lite")


def silhouette(objects, name, height):
    """Black, as tall as on a phone at 30 and 45 studs, shown four times larger."""
    black = plain("black", (0, 0, 0))
    keep = [(o, o.data.materials[0]) for o in objects]
    for o in objects:
        o.data.materials[0] = black
    s = bpy.context.scene
    g = s.objects.get("ground")
    if g:
        g.hide_render = True
    rows = []
    for far, k in ((30, 5), (45, 5)):
        row = []
        for a in (0, 45, 90, 180):
            size = int(375 / (1.4 * far) * height * 1.35)
            camera((0, 0, height * .5), a, 12, 60, ortho=height * 1.35)
            row.append(np.kron(shoot(size, size), np.ones((k, k, 1), np.float32)))
        rows.append(row)
    sheet(rows, name + "_small")
    for o, m in keep:
        o.data.materials[0] = m
    if g:
        g.hide_render = False
