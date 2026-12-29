"""From shapes to a finished creature: one atlas, painted colour, checks, FBX and the rig card the game needs.

A creature is a Body: parts made of pieces, every piece with a material name. paint(ctx) gives the colour of every texel
from its place on the creature, so stripes, soot and moss run over the joints without a seam."""
import json
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "out", "mobs"))


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def mix(a, b, x):
    x = np.clip(x, 0, 1)
    x = x[..., None] if np.ndim(x) else x
    return a * (1 - x) + b * x


def ramp(x, a, b):
    """0 at a, 1 at b, soft."""
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(P, scale=1.0, seed=0, octaves=3):
    """Soft value noise, about 0 to 1."""
    total, amount, size = 0, 0, 1.0
    P = np.asarray(P, float) * scale
    for o in range(octaves):
        q = P * 2 ** o + seed * 17.3 + o * 5.1
        i = np.floor(q).astype(np.int64)
        f = q - i
        f = f * f * (3 - 2 * f)

        def h(dx, dy, dz):
            n = (i[..., 0] + dx) * 374761393 + (i[..., 1] + dy) * 668265263 + (i[..., 2] + dz) * 2147483647 + seed * 1274126177
            n = (n ^ (n >> 13)) * 1274126177
            return ((n ^ (n >> 16)) & 0xffff) / 65535.0
        x, y, z = f[..., 0], f[..., 1], f[..., 2]
        a = (h(0, 0, 0) * (1 - x) + h(1, 0, 0) * x) * (1 - y) + (h(0, 1, 0) * (1 - x) + h(1, 1, 0) * x) * y
        b = (h(0, 0, 1) * (1 - x) + h(1, 0, 1) * x) * (1 - y) + (h(0, 1, 1) * (1 - x) + h(1, 1, 1) * x) * y
        total = total + (a * (1 - z) + b * z) * size
        amount += size
        size *= 0.5
    return total / amount


def hide(solids, deep=0.012):
    """Takes away faces that lie wholly inside another closed piece of the same part."""
    from mathutils.bvhtree import BVHTree
    trees = [None if open_ else BVHTree.FromBMesh(bm) for _, bm, open_ in solids]
    gone = []
    for i, (_, bm, _) in enumerate(solids):
        lost = []
        for f in bm.faces:
            p = [v.co for v in f.verts]
            points = p + [(p[0] + p[1] + p[2]) / 3] + [(p[k] + p[k - 1]) / 2 for k in range(3)]
            for j, tree in enumerate(trees):
                if j == i or tree is None:
                    continue
                for q in points:
                    near, normal, _, far = tree.find_nearest(q)
                    if near is None or far < deep or (q - near).dot(normal) > 0:
                        break
                    # from the inside every way out goes through a face from behind
                    hit, n, _, _ = tree.ray_cast(q, Vector((.31, .17, .93)))
                    if hit is None or n.dot(Vector((.31, .17, .93))) < 0:
                        break
                else:
                    lost.append(f)
                    break
        gone.append(lost)
    count = 0
    for (_, bm, _), lost in zip(solids, gone):
        count += len(lost)
        bmesh.ops.delete(bm, geom=lost, context="FACES")
    return count


class Body:
    def __init__(self, name, scale):
        self.name, self.scale = name, scale
        self.parts, self.mats, self.joints = {}, [], []
        self.dense, self.flinch = {}, []

    def add(self, part, mat, shape, smooth=40):
        """smooth: edges sharper than this many degrees stay hard."""
        if mat not in self.mats:
            self.mats.append(mat)
        self.parts.setdefault(part, []).append((mat, shape, smooth))

    def joint(self, name, parent, child, pivot):
        """pivot in Blender space, design units."""
        self.joints.append((name, parent, child, tuple(pivot)))

    # ---- building

    def build(self, size=1024):
        self.objects = {}
        cut = 0
        for part, pieces in self.parts.items():
            solids = []
            bm = bmesh.new()
            kind = bm.faces.layers.int.new("kind")
            for mat, (verts, faces), smooth in pieces:
                one = bmesh.new()
                vs = [one.verts.new(v) for v in verts]
                for f in faces:
                    if len(set(f)) > 2:
                        try:
                            one.faces.new([vs[i] for i in f])
                        except ValueError:
                            pass
                bmesh.ops.remove_doubles(one, verts=one.verts[:], dist=1e-4)
                bmesh.ops.dissolve_degenerate(one, edges=one.edges[:], dist=2e-3)
                loose = [v for v in one.verts if not v.link_faces]
                bmesh.ops.delete(one, geom=loose, context="VERTS")
                bmesh.ops.triangulate(one, faces=one.faces[:])
                bmesh.ops.recalc_face_normals(one, faces=one.faces[:])
                if one.calc_volume(signed=True) < 0:
                    bmesh.ops.reverse_faces(one, faces=one.faces[:])
                open_ = sum(1 for e in one.edges if len(e.link_faces) != 2)
                if open_:
                    print(f"!! {part} {mat}: {open_} open edges")
                for e in one.edges:
                    e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(smooth)
                solids.append((mat, one, open_))
            cut += hide(solids)
            for mat, one, _ in solids:
                me = bpy.data.meshes.new("piece")
                one.to_mesh(me)
                one.free()
                n = len(bm.faces)
                bm.from_mesh(me)
                bm.faces.ensure_lookup_table()
                for f in bm.faces[n:]:
                    f[kind] = self.mats.index(mat)
                    f.smooth = True
                bpy.data.meshes.remove(me)
            me = bpy.data.meshes.new(part)
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(part, me)
            bpy.context.scene.collection.objects.link(ob)
            self.objects[part] = ob
        print(f"mob {self.name}: {cut} buried triangles left out")
        self.unwrap()
        self.size = size
        return self

    def select(self, obs):
        for o in list(bpy.context.scene.objects):
            o.select_set(False)
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]

    def unwrap(self):
        obs = list(self.objects.values())
        for o in obs:
            o.data.uv_layers.new(name="UVMap")
        self.select(obs)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=0.002)
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        bpy.ops.object.mode_set(mode="OBJECT")
        for part, share in self.dense.items():
            uv = self.objects[part].data.uv_layers[0].data
            for l in uv:
                l.uv = l.uv * share
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.uv.select_all(action="SELECT")
        for shape in ("AABB", "CONCAVE"):
            bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.003, shape_method=shape)
        bpy.ops.object.mode_set(mode="OBJECT")

    # ---- colour

    def shade_bake(self):
        """Red: broad occlusion, green: light edges, blue: tight occlusion. Only from the part itself."""
        m = bpy.data.materials.new("bake")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        N, L = nt.nodes.new, nt.links.new
        out, emit, comb = N("ShaderNodeOutputMaterial"), N("ShaderNodeEmission"), N("ShaderNodeCombineColor")
        L(emit.outputs[0], out.inputs["Surface"])
        L(comb.outputs[0], emit.inputs["Color"])
        for i, far in ((0, 0.7), (2, 0.16)):
            ao = N("ShaderNodeAmbientOcclusion")
            ao.samples, ao.only_local = 24, True
            ao.inputs["Distance"].default_value = far
            L(ao.outputs["AO"], comb.inputs[i])
        bev, geo, dot, sub = N("ShaderNodeBevel"), N("ShaderNodeNewGeometry"), N("ShaderNodeVectorMath"), N("ShaderNodeMath")
        bev.samples = 6
        bev.inputs["Radius"].default_value = 0.05
        dot.operation, sub.operation = "DOT_PRODUCT", "SUBTRACT"
        L(bev.outputs[0], dot.inputs[0])
        L(geo.outputs["Normal"], dot.inputs[1])
        sub.inputs[0].default_value = 1
        L(dot.outputs["Value"], sub.inputs[1])
        L(sub.outputs[0], comb.inputs[1])
        img = bpy.data.images.new("shade", self.size, self.size, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        tex = N("ShaderNodeTexImage")
        tex.image = img
        nt.nodes.active = tex
        for o in self.objects.values():
            o.data.materials.clear()
            o.data.materials.append(m)
        s = bpy.context.scene
        s.render.engine = "CYCLES"
        s.cycles.device, s.cycles.samples = "CPU", 12
        self.select(list(self.objects.values()))
        bpy.ops.object.bake(type="EMIT", margin=3, use_clear=True)
        px = np.empty(self.size * self.size * 4, np.float32)
        img.pixels.foreach_get(px)
        return px.reshape(self.size, self.size, 4)[..., :3]

    def texels(self):
        """Place, normal, material and part of every texel that is on the creature."""
        n = self.size
        P, N = np.zeros((n, n, 3)), np.zeros((n, n, 3))
        K, W = -np.ones((n, n), int), -np.ones((n, n), int)
        for w, (part, o) in enumerate(self.objects.items()):
            me = o.data
            uv = me.uv_layers[0].data
            kind = me.attributes["kind"].data
            normals = me.corner_normals
            for f in me.polygons:
                l = list(f.loop_indices)
                a = np.array([uv[i].uv for i in l]) * n - 0.5
                lo, hi = np.floor(a.min(0)).astype(int) - 1, np.ceil(a.max(0)).astype(int) + 1
                lo, hi = np.clip(lo, 0, n - 1), np.clip(hi, 0, n - 1)
                xs, ys = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
                det = (a[1, 1] - a[2, 1]) * (a[0, 0] - a[2, 0]) + (a[2, 0] - a[1, 0]) * (a[0, 1] - a[2, 1])
                if abs(det) < 1e-9:
                    continue
                u = ((a[1, 1] - a[2, 1]) * (xs - a[2, 0]) + (a[2, 0] - a[1, 0]) * (ys - a[2, 1])) / det
                v = ((a[2, 1] - a[0, 1]) * (xs - a[2, 0]) + (a[0, 0] - a[2, 0]) * (ys - a[2, 1])) / det
                b = np.stack([u, v, 1 - u - v], -1)
                # a texel only just outside still belongs to this face, so filtering never reaches the background
                soft = 1.0 / max(math.sqrt(abs(det)), 1)
                ok = (b > -soft).all(-1)
                real = (b > -1e-6).all(-1)
                X, Y = xs[ok], ys[ok]
                take = real[ok] | (K[Y, X] < 0)
                X, Y, b = X[take], Y[take], np.clip(b[ok][take], 0, 1)
                b /= b.sum(-1, keepdims=True)
                P[Y, X] = b @ np.array([me.vertices[me.loops[i].vertex_index].co for i in l])
                N[Y, X] = b @ np.array([normals[i].vector for i in l])
                K[Y, X], W[Y, X] = kind[f.index].value, w
        N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
        return P, N, K, W

    def paint(self, painter):
        shade = self.shade_bake()
        P, N, K, W = self.texels()
        on = K >= 0
        names = list(self.objects)

        class Ctx:
            pass
        c = Ctx()
        c.P, c.N, c.ao, c.edge, c.tight = P[on], N[on], shade[on][:, 0], np.clip(shade[on][:, 1] * 6, 0, 1), shade[on][:, 2]
        c.kind, c.part = K[on], W[on]
        c.mat = lambda *n: np.isin(c.kind, [self.mats.index(m) for m in n if m in self.mats])
        c.on = lambda *n: np.isin(c.part, [names.index(p) for p in n if p in names])
        c.x, c.y, c.z = c.P.T
        flat = np.clip(painter(c), 0, 1)
        img = np.zeros((self.size, self.size, 3))
        img[on] = flat
        # bleed into the gaps
        have = on.copy()
        for _ in range(12):
            total, count = np.zeros_like(img), np.zeros(have.shape)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                h = np.roll(have, (dy, dx), (0, 1))
                total += np.roll(img, (dy, dx), (0, 1)) * h[..., None]
                count += h
            new = ~have & (count > 0)
            img[new] = total[new] / count[new][:, None]
            have |= new
        img[~have] = flat.mean(0)
        self.fill = on.mean()
        self.mean = {p: [int(round(float(x) * 255)) for x in flat[c.part == i].mean(0)] for i, p in enumerate(names)}
        return self.use(img)

    def use(self, img):
        n = self.size
        os.makedirs(OUT, exist_ok=True)
        im = bpy.data.images.new(self.name, n, n, alpha=False)
        px = np.ones((n, n, 4), np.float32)
        px[..., :3] = img
        im.pixels.foreach_set(px.ravel())
        im.filepath_raw, im.file_format = os.path.join(OUT, self.name + ".png"), "PNG"
        im.save()
        m = bpy.data.materials.new(self.name)
        m.use_nodes = True
        bsdf = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        tex = m.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = im
        m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.75
        for o in self.objects.values():
            o.data.materials.clear()
            o.data.materials.append(m)
            for f in o.data.polygons:
                f.material_index = 0
        return self

    # ---- out

    def card(self):
        """What the game needs to put it together, in Roblox space and studs. Pivots are measured from the middle of the
        mesh, because that is where a MeshPart has its Position."""
        s = self.scale
        r = lambda v: (-v[0], v[2], v[1])
        middle, size, tris = {}, {}, {}
        for part, o in self.objects.items():
            co = np.array([v.co for v in o.data.vertices])
            middle[part] = (co.min(0) + co.max(0)) / 2
            d = co.max(0) - co.min(0)
            size[part] = [round(float(x) * s, 4) for x in (d[0], d[2], d[1])]
            tris[part] = len(o.data.polygons)
        root = np.array(self.root)
        middle["HumanoidRootPart"] = root
        joints = []
        for name, parent, child, pivot in self.joints:
            c0 = r((np.array(pivot) - middle[parent]) * s)
            c1 = r((np.array(pivot) - middle[child]) * s)
            joints.append({"name": name, "parent": parent, "child": child, "pivot": [round(float(x), 4) for x in pivot],
                           "c0": [round(float(x), 4) for x in c0], "c1": [round(float(x), 4) for x in c1]})
        self.middle = middle
        return {"name": self.name, "scale": s, "rootHeight": round(float(root[2]) * s, 4), "tris": sum(tris.values()),
                "parts": {p: {"size": size[p], "tris": tris[p]} for p in self.objects}, "joints": joints}

    def export(self):
        """The mesh of every part keeps its place in the standing creature, in studs."""
        card = self.card()
        copies = []
        for part, o in self.objects.items():
            me = o.data.copy()
            me.transform(Matrix.Scale(self.scale, 4))
            o.name = part + "_design"
            c = bpy.data.objects.new(self.name.lower() + "_" + part, me)
            bpy.context.scene.collection.objects.link(c)
            copies.append(c)
        self.select(copies)
        self.fbx(self.name + ".fbx")
        for c in copies:
            me = c.data
            bpy.data.objects.remove(c)
            bpy.data.meshes.remove(me)
        for part, o in self.objects.items():
            o.name = part
        card["flinch"] = self.flinch
        for part in card["parts"]:
            card["parts"][part]["color"] = self.mean[part]
        with open(os.path.join(OUT, self.name + ".rig.json"), "w", newline="\n") as f:
            json.dump(card, f, indent=1)
        # the corners of every part, so clips can be checked against the floor without Blender
        points = {}
        for part, o in self.objects.items():
            co = [tuple(v.co) for v in o.data.vertices]
            far = {max(range(len(co)), key=lambda i: co[i][0] * x + co[i][1] * y + co[i][2] * z)
                   for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z}
            points[part] = [[round(-co[i][0], 3), round(co[i][2], 3), round(co[i][1], 3)] for i in far]
        os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
        with open(os.path.join(HERE, "work", self.name.lower() + ".points.json"), "w") as f:
            json.dump(points, f)
        self.write_rig(card)
        print(f"mob {self.name}: {card['tris']} triangles, atlas {self.fill:.0%} full, " +
              ", ".join(f"{p} {v['tris']}" for p, v in card["parts"].items()))
        return card

    def lite(self, shares):
        """<Name>Lite.fbx: the same parts, places and colour map with fewer triangles, for a crowd. shares: part -> how
        much stays, "*" for the rest. "whole": materials that keep every triangle, eyes and noses fall apart otherwise."""
        copies, total = [], {}
        whole = {self.mats.index(m) for m in shares.get("whole", ())}

        def only(me, kept):
            bm = bmesh.new()
            bm.from_mesh(me)
            kind = bm.faces.layers.int["kind"]
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f[kind] in whole) != kept], context="FACES")
            bm.to_mesh(me)
            bm.free()
            return me
        self.lites = {}
        for part, o in self.objects.items():
            keep = shares.get(part, shares.get("*", 1))
            fine = only(o.data.copy(), True)
            work = bpy.data.objects.new("lite", only(o.data.copy(), False))
            bpy.context.scene.collection.objects.link(work)
            if keep < 1:
                m = work.modifiers.new("d", "DECIMATE")
                m.ratio, m.use_collapse_triangulate = keep, True
            me = bpy.data.meshes.new_from_object(work.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            bpy.data.objects.remove(work)
            if fine.polygons:
                bm = bmesh.new()
                bm.from_mesh(me)
                bm.from_mesh(fine)
                bm.to_mesh(me)
                bm.free()
            # the game stretches a mesh to the size in the rig, so the box stays the one of the full part
            co, full = np.array([v.co for v in me.vertices]), np.array([v.co for v in o.data.vertices])
            a, b, c, d = co.min(0), co.max(0), full.min(0), full.max(0)
            me.vertices.foreach_set("co", ((co - a) / np.maximum(b - a, 1e-6) * (d - c) + c).astype(np.float32).ravel())
            self.lites[part] = me.copy()
            me.transform(Matrix.Scale(self.scale, 4))
            c_ = bpy.data.objects.new(self.name.lower() + "_lite_" + part, me)
            bpy.context.scene.collection.objects.link(c_)
            copies.append(c_)
            total[part] = len(me.polygons)
        self.select(copies)
        self.fbx(self.name + "Lite.fbx")
        for c_ in copies:
            bpy.data.objects.remove(c_)
        print(f"mob {self.name}Lite: {sum(total.values())} triangles, " + ", ".join(f"{p} {n}" for p, n in total.items()))

    def fbx(self, name):
        bpy.ops.export_scene.fbx(
            filepath=os.path.join(OUT, name), use_selection=True, object_types={"MESH"}, global_scale=1.0, apply_unit_scale=True,
            apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
            use_mesh_modifiers=True, mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False,
            bake_anim=False, path_mode="COPY", embed_textures=True)

    def write_rig(self, card):
        """src/shared/Data/MobRigs/<kind>.luau, in design units with the scale next to them."""
        kind, s = self.name.lower(), self.scale
        n = lambda v: "{ " + ", ".join(f"{x / s:.4f}".rstrip("0").rstrip(".") for x in v) + " }"
        out = ["--!strict", f"-- generated by art/mobs/build.py {kind}, do not edit. The meshes: art/out/mobs/{self.name}.fbx, "
               f"one colour map for all: {self.name}.png", "return {", "\tparts = {"]
        for p, v in card["parts"].items():
            c = ", ".join(map(str, v["color"]))
            out.append(f'\t\t{{ name = "{p}", mesh = "{kind}_{p}", size = {n(v["size"])}, color = {{ {c} }} }},')
        out += ["\t},", "\tjoints = {"]
        for j in card["joints"]:
            out += ["\t\t{", f'\t\t\tname = "{j["name"]}",', f'\t\t\tpart0 = "{j["parent"]}",', f'\t\t\tpart1 = "{j["child"]}",',
                    f'\t\t\tc0 = {n(j["c0"])},', f'\t\t\tc1 = {n(j["c1"])},', "\t\t},"]
        out += ["\t},", f"\tscale = {s},", "\tflinch = { " + ", ".join(f'"{x}"' for x in self.flinch) + " },", "}"]
        path = os.path.normpath(os.path.join(HERE, "..", "..", "src", "shared", "Data", "MobRigs", kind + ".luau"))
        with open(path, "w", newline="\n") as f:
            f.write("\n".join(out) + "\n")

    def save(self, path):
        for im in bpy.data.images:
            if im.name == self.name:
                im.pack()
        bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
