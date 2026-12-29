"""The whole arena on its real ground with the boss asleep in the middle, from where players will see it."""
import glob
import math
import os

import bpy
import numpy as np
from mathutils import Matrix

import look
import plot

look.SHOTS = os.path.join(plot.HERE, "renders")
BOSS = {"court": ("thorn_golem", 2.8, 180), "hollow": ("bramble_witch", 1.72, None)}


def land(ground, half):
    n = 101
    xs = np.linspace(-half, half, n)
    X, Z = np.meshgrid(xs, xs)
    H = ground(X, Z)
    verts = [(-X[j, i], Z[j, i], H[j, i]) for j in range(n) for i in range(n)]
    faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    me = bpy.data.meshes.new("land")
    me.from_pydata(verts, [], faces)
    me.flip_normals()
    for f in me.polygons:
        f.use_smooth = True
    m = look.plain("land", (.15, .115, .07))
    t = m.node_tree
    n_, r_ = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeValToRGB")
    n_.inputs["Scale"].default_value, n_.inputs["Detail"].default_value = .9, 9
    geo = t.nodes.new("ShaderNodeNewGeometry")
    t.links.new(geo.outputs["Position"], n_.inputs["Vector"])
    t.links.new(n_.outputs[0], r_.inputs[0])
    r_.color_ramp.elements[0].color, r_.color_ramp.elements[1].color = (.10, .075, .045, 1), (.15, .15, .075, 1)
    r_.color_ramp.elements[0].position, r_.color_ramp.elements[1].position = .35, .65
    t.links.new(r_.outputs[0], next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED").inputs["Base Color"])
    ob = bpy.data.objects.new("land", me)
    ob.data.materials.append(m)
    bpy.context.scene.collection.objects.link(ob)


def bring(path, scale, move=None, only=None, glow=(1, .65, .24)):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = [o for o in src.objects]
    for o in dst.objects:
        if o and o.type == "MESH" and (only is None or only(o.name)):
            bpy.context.scene.collection.objects.link(o)
            o.matrix_world = (move or Matrix()) @ Matrix.Scale(scale, 4) @ o.matrix_world
            for s in o.material_slots:
                if s.material and o.name.startswith("Glow"):
                    s.material = look.plain("glow", glow, True)


def man_():
    me = bpy.data.meshes.new("man")
    v, f = plot.box((2, 1, 5.2), .2)
    me.from_pydata(v, [], f)
    man = bpy.data.objects.new("man", me)
    man.data.materials.append(look.plain("man", (.05, .06, .12)))
    bpy.context.scene.collection.objects.link(man)
    return man


def homes(place):
    """Every home with one of its people and a player, two pictures each."""
    rows = []
    for kind in place.KINDS:
        path = os.path.join(plot.HERE, "work", "Home" + kind.capitalize() + ".blend")
        if not os.path.exists(path):
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        look.stage(sun=3.4, sky=.8, ground=False, back=(.50, .68, .92))
        ground = plot.Ground(kind, plot.GROUND[kind]["datum"])
        land(ground, 40)
        glow = (.35, .95, .86) if kind in ("slime", "wolf") else (1, .65, .24)
        bring(path, plot.S, glow=glow)
        x, z, face = place.STANDS[kind]
        scale = {"slime": 1.0, "boar": 1.0, "wolf": 1.0, "spitter": 1.0, "oni": 1.5, "wendigo": 1.7}[kind]
        turn = Matrix.Rotation(math.radians(90 - face), 4, "Z") @ Matrix.Rotation(math.pi, 4, "Z")
        bring(os.path.join(plot.HERE, "..", "mobs", "work", kind + ".blend"), scale, Matrix.Translation(plot.spot(x, z, float(ground(x, z)))) @ turn, lambda n: n not in ("ground", "land"))
        man = man_()
        row = []
        for X, Z, h, tx, tz, th in place.VIEWS[kind]:
            eye, to = plot.spot(X, Z, float(ground(X, Z)) + h), plot.spot(tx, tz, float(ground(tx, tz)) + th)
            d = eye - to
            look.camera(to, math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(d.z / d.length)), d.length, fov=58)
            way = -d.normalized()
            side = way.cross(plot.Vector((0, 0, 1))).normalized()
            p = eye + plot.Vector((way.x, way.y, 0)).normalized() * 17 + side * 8
            man.location = (p.x, p.y, float(ground(-p.x, p.y)) + 2.6)
            row.append(look.shoot(960, 540))
        rows.append(row)
    look.sheet(rows, "homes.jpg")


def arena(name, place):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    look.stage(sun=3.4, sky=.8, ground=False, back=(.50, .68, .92))
    land(place.ground, place.R + 26)
    for path in sorted(glob.glob(os.path.join(plot.HERE, "work", name.capitalize() + "*.blend"))):
        bring(path, plot.S)
    kind, scale, _ = BOSS[name]
    boss = os.path.join(plot.HERE, "..", "mobs", "work", kind + ".blend")
    g = float(place.ground(0, 0))
    bring(boss, scale, Matrix.Translation((0, 0, g)) @ Matrix.Rotation(getattr(place, "FACE", 0), 4, "Z"), lambda n: n not in ("ground", "land"))
    # a player for the size
    man = man_()
    rows, row = [], []
    for X, Z, h, tx, tz, th, fov in place.VIEWS:
        eye = plot.spot(X, Z, float(place.ground(X, Z)) + h)
        to = plot.spot(tx, tz, float(place.ground(tx, tz)) + th)
        d = eye - to
        look.camera(to, math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(d.z / d.length)), d.length, fov=fov)
        way = (to - eye).normalized()
        flat = way.copy()
        flat.z = 0
        p = eye + flat.normalized() * 14
        man.location = (p.x, p.y, float(place.ground(-p.x, p.y)) + 2.6)
        man.hide_render = h > 30
        row.append(look.shoot(960, 540))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    look.sheet(rows, name + ".jpg")
