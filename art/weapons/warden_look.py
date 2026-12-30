"""Review pictures of the warden set (art/weapons/warden_set.py first).

    python3 art/weapons/warden_look.py sheet              all of them beside the iron ones
    python3 art/weapons/warden_look.py hands              the set in the guard of each weapon on the block body
    python3 art/weapons/warden_look.py close name,name    two looks at each of those
--round N is added to the file names. Writes art/out/review/weapons/."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ART, "mobs"))
if __name__ == "__main__" and "--" not in sys.argv:
    import build
    build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("!!", "set "))
    sys.exit()

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, os.path.join(ART, "combat"))
sys.path.insert(0, os.path.join(ART, "combat", "r6"))
import body6 as B  # noqa: E402
import clip as C  # noqa: E402
import pbr  # noqa: E402

SET = os.path.join(ART, "out", "weapons", "warden")
IRON = os.path.join(ART, "out", "held_weapons")
OUT = os.path.join(ART, "out", "review", "weapons")
TO_EXPORT = Matrix(((0, -1, 0, 0), (0, 0, -1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
# kit (x, y, z) -> weapon space of the game, and the game's world (y up) -> Blender's (z up)
TO_WEAPON = Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))
UP = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
NAMES = dict(greatsword="The Last Watch", daggers="Gate Thorns", rapier="Wardspine", claws="Rootbound Grasp", staff="Warden's Bough",
             scythe="Bramble Vigil", lute="Nightwatch Lament", sword_shield="The Sworn Gate", shield="The Sworn Gate, shield", hammer="Heartwood Maul")
ORDER = ("greatsword", "sword_shield", "shield", "daggers", "rapier", "claws", "staff", "scythe", "lute", "hammer")


def flat(name, colour, rough=.8, metal=0.0, image=None, glow=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*[(v / 255) ** 2.2 for v in colour], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if image:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(image)
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m


def load():
    """The new meshes out of their blend and the iron ones out of their FBX, all in kit space."""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(SET, "warden.blend"))
    new = {p: bpy.data.objects[p] for p in ORDER}
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(IRON, "HeldWeapons.fbx"))
    iron = {}
    for o in set(bpy.data.objects) - before:
        part = o.name[3:].rsplit("_", 1)[0]
        if o.name.startswith("HW_") and o.name.endswith("_iron") and part in new:
            o.data.transform(o.matrix_world)
            o.parent, o.matrix_world = None, Matrix()
            o.data.transform(TO_EXPORT.inverted())
            o.data.materials.clear()
            o.data.materials.append(flat(o.name, (200, 200, 200), .45, .35, os.path.join(IRON, o.name + ".png")))
            iron[part] = o
        else:
            o.hide_render = True
    return new, iron


def copy(o, m, name="c"):
    ob = bpy.data.objects.new(name, o.data.copy())
    ob.data.transform(m)
    if m.determinant() < 0:
        ob.data.flip_normals()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def text(body, at, size=.3, turn=0.0):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.align_x = body, size, "CENTER"
    ob = bpy.data.objects.new("t", cu)
    ob.location, ob.rotation_euler = at, (math.pi / 2, 0, turn)
    m = bpy.data.materials.new("ink")
    m.use_nodes = True
    nt = m.node_tree
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (.75, .75, .72, 1)
    nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    cu.materials.append(m)
    bpy.context.scene.collection.objects.link(ob)


def shot(path, centre, wide, size, way=(0, -1, 0), persp=False, samples=32):
    s = bpy.context.scene
    pbr.gpu(s)
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = size
    s.view_settings.view_transform = "AgX"
    world = bpy.data.worlds.new("w")
    s.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    # metal mirrors its sky: a light above, a dark floor, a flat grey to the camera
    coord, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(coord.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = .0, (.08, .07, .06, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = .8, (1.1, 1.14, 1.2, 1)
    mid = ramp.color_ramp.elements.new(.35)
    mid.color = (.55, .57, .62, 1)
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    back = nt.nodes.new("ShaderNodeBackground")
    back.inputs[0].default_value = (.055, .060, .068, 1)
    mix, ray = nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeLightPath")
    nt.links.new(ray.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(bg.outputs[0], mix.inputs[1])
    nt.links.new(back.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    way = Vector(way).normalized()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    far = wide * 2.6 if persp else 60
    cam.location = Vector(centre) + way * far
    cam.rotation_euler = (-way).to_track_quat("-Z", "Y").to_euler()
    if persp:
        cam.data.lens = 36 * far / wide
    else:
        cam.data.type, cam.data.ortho_scale = "ORTHO", wide
    cam.data.clip_end = 500
    s.camera = cam
    for name, energy, rot in (("key", 2.6, (48, 8, -35)), ("rim", 2.2, (65, 0, 140))):
        sun = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
        sun.data.energy, sun.data.angle = energy, math.radians(8)
        sun.rotation_euler = [math.radians(a) for a in rot]
        s.collection.objects.link(sun)
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("set picture", path)


def facing(part):
    """How a weapon is turned for the camera: claws spread across the fist, the shield is up along kit x, the lute shows
    its face."""
    turn = dict(claws=("Z", 52), shield=("Y", -90), lute=("Z", 180)).get(part)
    return Matrix.Rotation(math.radians(turn[1]), 4, turn[0]) if turn else Matrix()


def sheet(tag):
    new, iron = load()
    keep = []
    for row, parts in enumerate((ORDER[:5], ORDER[5:])):
        x = 0.0
        for part in parts:
            left = x
            for src, label in ((new[part], "warden"), (iron[part], "iron")):
                o = copy(src, facing(part))
                xs = [v.co.x for v in o.data.vertices]
                o.location = (x - min(xs), 0, -row * 9.6)
                text(label, ((x + (max(xs) - min(xs)) / 2), 0, -row * 9.6 - 2.75), .24)
                x += max(xs) - min(xs) + .35
                keep.append(o)
            text(NAMES[part], ((left + x - .35) / 2, 0, -row * 9.6 - 3.2), .3)
            x += 1.1
        for o in keep[-10:]:
            o.location.x -= (x - 1.1) / 2
        for o in bpy.context.scene.collection.objects:
            if o.type == "FONT" and abs(o.location.z + row * 9.6 + 3.0) < .5:
                o.location.x -= (x - 1.1) / 2
    for o in list(new.values()) + list(iron.values()):
        o.hide_render = True
    wide = max(o.location.x + max(v.co.x for v in o.data.vertices) for o in keep) * 2 + 1.6
    shot(os.path.join(OUT, f"warden_sheet{tag}.png"), (0, 0, -3.4), max(wide, 27), (2600, int(2600 * 19.4 / max(wide, 27))))


def close(names, tag):
    new, _ = load()
    for o in list(bpy.context.scene.collection.objects):
        o.hide_render = True
    for part in names:
        zs = [v.co.z for v in new[part].data.vertices]
        xs = [v.co.x for v in new[part].data.vertices]
        tall = max(zs) - min(zs)
        a = copy(new[part], facing(part))
        # the whole of it, three quarters on, and the business end of its hilt or head close
        a.location = (0, 0, 0)
        shot(os.path.join(OUT, f"warden_{part}{tag}.png"), ((max(xs) + min(xs)) / 2, 0, (max(zs) + min(zs)) / 2), tall * 1.08, (900, 1600), (-.45, -1, .12), True, 48)
        look = dict(greatsword=1.3, sword_shield=.95, daggers=.6, rapier=.6, claws=.9, staff=4.25, scythe=3.9, lute=2.6, shield=.2, hammer=3.6)[part]
        side = dict(scythe=-.7).get(part, 0)
        shot(os.path.join(OUT, f"warden_{part}_near{tag}.png"), (side, 0, look), dict(shield=2.6, lute=2.6, scythe=2.6, greatsword=3.0, hammer=3.2).get(part, 2.1),
             (1400, 1400), (-.55, -1, .25), True, 48)
        a.hide_render = True


def block(size, cf, colour):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.data.transform(Matrix.Diagonal((*size, 1)))
    o.data.transform(UP @ cf)
    m = o.modifiers.new("b", "BEVEL")
    m.width, m.segments = .06, 2
    o.data.materials.append(colour)


def matrix(cf):
    return Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1)))


def hands(tag):
    new, _ = load()
    for o in list(bpy.context.scene.collection.objects):
        o.hide_render = True
    skin, cloth, leg = flat("skin", (214, 170, 140)), flat("torso", (88, 92, 104)), flat("leg", (62, 60, 66))
    types = ("greatsword", "sword_shield", "daggers", "rapier", "claws", "staff", "scythe", "lute", "hammer")
    for i, kind in enumerate(types):
        clip = C.Clip("guard", kind, 1)
        clip.key(0, **C.guard(kind))
        parts, _ = B.solve(clip.sample(0))
        at = Matrix.Translation(((i % 5) * 9.0 + (4.5 if i >= 5 else 0), 0, -(i // 5) * 10.0))
        for name in B.PARTS:
            before = set(bpy.context.scene.collection.objects)
            colour = cloth if name == "Torso" else leg if name in ("RL", "LL") else skin
            bpy.ops.mesh.primitive_cube_add(size=1)
            o = bpy.context.object
            o.data.transform(at @ UP @ matrix(parts[name]) @ Matrix.Diagonal((*B.SIZES[name], 1)))
            m = o.modifiers.new("b", "BEVEL")
            m.width, m.segments = .07, 2
            o.data.materials.append(colour)
        held = dict(daggers=("RW", "LW"), claws=("RW", "LW"), lute=("LW",)).get(kind, ("RW",))
        rows = [(kind, h) for h in held] + ([("shield", "LW")] if kind == "sword_shield" else [])
        for part, hand in rows:
            copy(new[part], at @ UP @ matrix(parts[hand]) @ TO_WEAPON)
        text(NAMES[kind], (at.translation.x, 0, at.translation.z - 4.4), .55, math.pi)
    shot(os.path.join(OUT, f"warden_hands{tag}.png"), (18, 0, -5.0), 47, (2600, 1300), (.55, 1, .2))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    tag = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    os.makedirs(OUT, exist_ok=True)
    if args[0] == "close":
        close(args[1].split(","), tag)
    else:
        dict(sheet=sheet, hands=hands)[args[0]](tag)
