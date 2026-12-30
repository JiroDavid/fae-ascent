"""New crowns for the Warden kit's trees and thickets, as leaf meshes only: every card stands with its stem on a point
of the tree's own bark, at a mixed angle, so none floats. The bark is the uploaded one (same seeds).
python3 art/warden_leaves.py  writes art/out/warden/WardenLeaves.fbx and the "leaves" block of WardenSample.luau
(typed ids are kept). The renders use swap() to show the same crowns."""

import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

try:
    import bpy
except ImportError:
    sys.path.insert(0, os.path.join(HERE, "mobs"))
    import build
    build.blender(os.path.abspath(__file__), sys.argv[1:])
    sys.exit()

from mathutils import Matrix, Vector

import redroot_kit as K
import warden_kit as W

OUT = os.path.join(HERE, "out", "warden")
TEX = os.path.join(OUT, "tex")
DATA = os.path.join(HERE, "..", "src", "shared", "Data", "WardenSample.luau")
BEGIN, END = "\t-- leaves: begin (art/warden_leaves.py)", "\t-- leaves: end"
TAU = math.tau

# clusters, cards a cluster, card size, share of gold, anchors from this share of the height up, seed
CROWNS = {
    "ElderA": (29, 5, (9.0, 13.0), 0.35, 0.5, 1),
    "ElderB": (23, 5, (8.0, 12.0), 0.45, 0.45, 2),
    "FarTree": (14, 4, (12.0, 16.0), 0.3, 0.45, 3),
    "Thicket": (16, 3, (10.0, 14.0), 0.2, 0.0, 4),
    "ThicketRed": (16, 3, (10.0, 13.5), 1.0, 0.0, 5),
}


def crown(name, bark):
    """bark: the points of the piece's own wood, piece local"""
    clusters, cards, (lo, hi), golden, from_, seed = CROWNS[name]
    r = random.Random(seed)
    p = K.Piece(name + "Crown")
    top = max(v.z for v in bark)
    # thin wood only: out on a limb, or high
    wood = [v for v in bark if v.z > max(1.0, top * from_) and (from_ == 0 or math.hypot(v.x, v.y) > 3.0 or v.z > top * 0.72)]
    anchors = [max(wood, key=lambda v: v.z)]
    far = [(v - anchors[0]).length for v in wood]
    while len(anchors) < clusters:
        i = max(range(len(wood)), key=far.__getitem__)
        anchors.append(wood[i])
        far = [min(d, (v - wood[i]).length) for d, v in zip(far, wood)]
    for at in anchors:
        key = "gold" if r.random() < golden * (0.6 + 0.8 * at.z / top) else "olive"
        m = p.m("leaf", key)
        out = Vector((at.x, at.y, 0))
        out = out.normalized() if out.length > 0.5 else Vector((1, 0, 0))
        for k in range(cards):
            turn = Matrix.Rotation(k / cards * TAU + r.uniform(-0.5, 0.5), 3, "Z")
            d = (turn @ out + out * 0.6 + Vector((0, 0, r.uniform(-0.25, 1.1)))).normalized()
            size = r.uniform(lo, hi)
            side = d.orthogonal().normalized()
            side.rotate(Matrix.Rotation(r.uniform(0, TAU), 3, d))
            side *= size / 2
            base = at - d * size * 0.04
            shade = 0.72 + 0.28 * min(1.0, at.z / top + 0.15 * d.z)
            tint = (shade * 0.82, shade * 0.46, shade * 0.42) if name == "ThicketRed" else (shade, shade, shade)
            ids = [m.vert(q, tint) for q in (base - side, base + side, base + side + d * size, base - side + d * size)]
            m.face(ids, [(0, 0), (1, 0), (1, 1), (0, 1)])
        p.two_sided.add("leaf_" + key)
    p.keep, p.buried = 1.0, False
    return p


def colour(o):
    """the cards' own shade as vertex colour. Not K.occlusion: rays against whole cards would blacken the crown"""
    me = o.data
    tint = me.attributes["tint"].data
    attr = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    for loop in me.loops:
        attr.data[loop.index].color_srgb = (*tint[loop.vertex_index].vector, 1.0)


def make(pieces):
    """name -> the new leaf piece, for the trees that pieces (warden_kit.build_all()) holds"""
    out = {}
    for name in CROWNS:
        bark = [Vector(v) for key, m in pieces[name].meshes.items() if key.startswith("bark") for v in m.v]
        out[name] = crown(name, bark)
    return out


def materials(material):
    """material: the scene's own material()"""
    out = {key: material("warden_leaf_" + key, os.path.join(TEX, f"warden_leaf_{key}.png"), alpha=True, rv=0.85, spec=0.15) for key in ("olive", "gold")}
    for m in out.values():
        # the engine lights a two sided card from both sides; a ray tracer leaves its back black, so give it some of
        # its own colour back
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        link = b.inputs["Base Color"].links[0].from_socket
        m.node_tree.links.new(link, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 0.25
    return out


def swap(pieces, objs, collection, mats, material):
    """a copy of objs where the trees wear the new crowns; objs itself is left for the export"""
    looks = materials(material)
    out = dict(objs)
    for name, p in make(pieces).items():
        made = K.realise(p, collection, {**mats, "leaf": looks["olive"]}, ao=False, ground=False)
        for key, o in made.items():
            o.data.materials.clear()
            o.data.materials.append(looks[key.split("_")[1]])
            colour(o)
            o.hide_render = True
        out[name] = {**{k: o for k, o in objs[name].items() if not k.startswith("leaf")}, **made}
    return out


def block(data_text):
    """the leaves block of a data file, or nothing: warden_scene keeps it when it writes the file again"""
    if BEGIN not in data_text:
        return ""
    return data_text[data_text.index(BEGIN): data_text.index(END) + len(END)] + "\n"


def rb(v):
    return (-v[0], v[2], v[1])


def fmt(v):
    return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") for a in v)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "NONE"
    kit = bpy.data.collections.new("kit")
    scene.collection.children.link(kit)
    plain = bpy.data.materials.new("leaf")
    pieces = W.build_all()
    rows, everything = {}, []
    for name, p in make(pieces).items():
        rows[name] = []
        for key, o in K.realise(p, kit, {"leaf": plain}, ao=False, ground=False).items():
            o.name = o.data.name = f"W{name}_{key}"
            colour(o)
            co = [v.co for v in o.data.vertices]
            low = Vector([min(c[i] for c in co) for i in range(3)])
            high = Vector([max(c[i] for c in co) for i in range(3)])
            rows[name].append((key, (low + high) / 2, high - low, K.tris(o)))
            everything.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in everything:
        o.select_set(True)
    bpy.context.view_layer.objects.active = everything[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "WardenLeaves.fbx"), use_selection=True, object_types={"MESH"}, global_scale=1.0,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                             mesh_smooth_type="FACE", use_triangles=True, colors_type="SRGB", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")

    text = open(DATA).read()
    old = block(text)
    ids = {k: (re.search(r"\b" + k + r" = (\d+)", old) or [0, 0])[1] for k in ("model", "olive", "gold", "rough")}
    if old:
        text = text.replace(old, "")
    out = [BEGIN, "\t-- WardenLeaves.fbx and warden_leaf_{olive,gold}.png; until all three are typed in, the old crowns stand",
           "\tcrowns = {", f"\t\tmodel = {ids['model']},", f"\t\tolive = {ids['olive']},", f"\t\tgold = {ids['gold']},", f"\t\trough = {ids['rough']},", "\t\tpieces = {"]
    for name, meshes in rows.items():
        out.append(f"\t\t\t{name} = {{")
        for key, centre, size, tris in meshes:
            out.append(f'\t\t\t\t{{ name = "W{name}_{key}", set = "leaf", material = "SmoothPlastic", color = {{ 255, 255, 255 }}, '
                       f"size = {{ {fmt((size.x, size.z, size.y))} }}, offset = {{ {fmt(rb(centre))} }}, tris = {tris}, doubleSided = true }},")
        out.append("\t\t\t},")
    out += ["\t\t},", "\t},", END]
    cut = text.rindex("\n}")
    text = text[: cut + 1] + "\n".join(out) + "\n" + text[cut + 1:]
    with open(DATA, "w", newline="\n") as f:
        f.write(text)
    print("mob leaves " + " ".join(f"{n}:{sum(m[3] for m in g)}" for n, g in rows.items()))


if __name__ == "__main__":
    main()
