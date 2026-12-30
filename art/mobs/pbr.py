"""From a creature's pieces to the game: smooth planes with hard edges and weighted normals, one atlas, four maps (colour
with occlusion, normal in OpenGL tangent space, roughness with the wetness mask, metalness), an optional emissive map,
a plain colour per part, FBX and the rig file.

    python3 art/mobs/pbr.py antler_king [--size 1024] [--fast]      --fast: 512 px and no FBX, to look at a shape

A creature module (art/mobs/<kind>.py) has creature() that returns a Creature. See docs/combat/CREATURE_HOWTO.md."""
import importlib
import json
import math
import os
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "art", "out", "creatures")


def rgb(r, g, b):
    return (r / 255, g / 255, b / 255)


# The surfaces of the bible. locks: what the normal map and the colour carry, (per square stud, length, half width,
# height, shade jitter, tip light, strands across). They lie along the flow of the surface.
SURFACES = {
    "fur": dict(rough=.85, metal=0, locks=(30, .70, .080, .055, .11, .13, 3)),
    "shortfur": dict(rough=.82, metal=0, locks=(55, .30, .052, .024, .055, .05, 2)),
    "mane": dict(rough=.85, metal=0, locks=(17, 1.15, .130, .100, .18, .20, 4)),
    "feather": dict(rough=.80, metal=0, locks=(14, .90, .160, .060, .10, .10, 1)),
    "horn": dict(rough=.52, metal=0, locks=(9, 1.3, .055, .040, .07, .0, 1), speck=.05),
    "antler": dict(rough=.55, metal=0, locks=(24, 1.7, .048, .040, .05, .0, 1), speck=.04),
    "bone": dict(rough=.50, metal=0, locks=(3, .9, .030, .012, .03, .0, 1), speck=.05),
    "hoof": dict(rough=.42, metal=0, locks=(12, .55, .035, .016, .10, .0, 1), speck=.06),
    "skin": dict(rough=.60, metal=0, locks=(60, .11, .050, .022, .06, .0, 1)),
    "eye": dict(rough=.06, metal=0, locks=None),
    "leather": dict(rough=.65, metal=0, locks=(30, .18, .060, .014, .06, .0, 1), speck=.05),
    "cloth": dict(rough=.90, metal=0, locks=(40, .30, .025, .010, .05, .0, 1), speck=.04),
    "iron": dict(rough=.45, metal=1, locks=(5, .22, .11, .018, .07, .0, 1), speck=.06),
    "gold": dict(rough=.35, metal=1, locks=(3, .18, .10, .012, .04, .0, 1), speck=.03),
    "stone": dict(rough=.85, metal=0, locks=(14, .35, .16, .045, .09, .0, 1), speck=.10),
    "wood": dict(rough=.75, metal=0, locks=(10, 1.4, .060, .040, .14, .0, 2), speck=.04),
    "chitin": dict(rough=.40, metal=0, locks=(8, .40, .14, .018, .06, .0, 1), speck=.04),
    "flesh": dict(rough=.55, metal=0, locks=(10, .70, .10, .045, .09, .0, 1), speck=.06),
    "moss": dict(rough=.92, metal=0, locks=(70, .17, .065, .055, .26, .24, 1), speck=.10),
}


class Creature:
    def __init__(self, name, kind, root, face):
        """name: of the mesh files. kind: of the Luau files. root: where the HumanoidRootPart stands. face: a point to look at."""
        self.name, self.kind, self.root, self.face = name, kind, root, face
        self.parts, self.joints, self.flinch = {}, [], []
        self.mirrors = {}       # right part -> left part it is a mirror of (they share their place in the atlas)
        self.colour = {}        # material name -> (surface, colour)
        self.blend = []         # (part, part, studs): the shading runs over the joint without a seam
        self.scale = 1.0
        self.flow = None        # f(points, part, material) -> directions fur and grain run
        self.paint = None       # f(ctx): changes ctx.colour, ctx.rough, ctx.wet, ctx.glow

    def material(self, name, surface, colour):
        self.colour[name] = (surface, colour)

    def soft(self, part, mat, field, tris, step=0.07, hard=55):
        """field: a shapes.Soft. It is the high poly: the normal map is read from it."""
        self.parts.setdefault(part, []).append(dict(mat=mat, field=field, tris=tris, step=step, hard=hard))

    def mesh(self, part, mat, shape, hard=38, bevel=0.0, flow=None):
        self.parts.setdefault(part, []).append(dict(mat=mat, shape=shape, hard=hard, bevel=bevel, flow=flow))

    def joint(self, name, parent, child, pivot):
        self.joints.append((name, parent, child, tuple(pivot)))


# ---------------------------------------------------------------- the meshes

def soft_mesh(field, step, tris):
    """The distance field as triangles: remeshed so it is watertight, lightly smoothed, then collapsed to the budget."""
    import bpy
    v, f = field.mesh(step)
    me = bpy.data.meshes.new("field")
    me.from_pydata(v, [], f)
    ob = bpy.data.objects.new("field", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", step * .8
    m = ob.modifiers.new("s", "SMOOTH")
    m.factor, m.iterations = .5, 3
    have = len(evaluated(ob).loop_triangles)
    m = ob.modifiers.new("d", "DECIMATE")
    m.use_symmetry, m.symmetry_axis = field.mirror, "X"
    for nudge in (1.0, 1.015, .985, 1.03, .97):
        m.ratio = min(1, tris * nudge / have)
        out = evaluated(ob)
        # a collapse now and then pinches two faces together; a slightly other budget does not
        if not pinched(out):
            break
    got = [tuple(p.co) for p in out.vertices], [tuple(p.vertices) for p in out.polygons]
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return got


def pinched(me):
    uses = {}
    for p in me.polygons:
        for k in p.edge_keys:
            uses[k] = uses.get(k, 0) + 1
    return any(n != 2 for n in uses.values())


def evaluated(ob):
    import bpy
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    me.calc_loop_triangles()
    return me


def build_part(c, part, pieces):
    """One object: every piece smooth with hard edges, faces buried in another piece of the part left out."""
    import bmesh
    import bpy
    from mathutils import Vector

    import kit
    solids, mats = [], list(c.colour)
    for p in pieces:
        if "field" in p:
            v, f = soft_mesh(p["field"], p["step"], p["tris"])
        else:
            v, f = p["shape"]
        one = bmesh.new()
        vs = [one.verts.new(q) for q in v]
        # two faces on the same corners are a flat flap the collapse left behind: both go
        twice = Counter(frozenset(face) for face in f)
        for face in f:
            if len(set(face)) > 2 and twice[frozenset(face)] == 1:
                try:
                    one.faces.new([vs[i] for i in face])
                except ValueError:
                    pass
        bmesh.ops.remove_doubles(one, verts=one.verts[:], dist=1e-4)
        bmesh.ops.dissolve_degenerate(one, edges=one.edges[:], dist=2e-3)
        bmesh.ops.delete(one, geom=[q for q in one.verts if not q.link_faces], context="VERTS")
        bmesh.ops.recalc_face_normals(one, faces=one.faces[:])
        if one.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(one, faces=one.faces[:])
        if p.get("bevel"):
            sharp = [e for e in one.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(p["hard"])]
            bmesh.ops.bevel(one, geom=sharp, offset=p["bevel"], segments=1, affect="EDGES", clamp_overlap=True)
        bmesh.ops.triangulate(one, faces=one.faces[:])
        rim = [e for e in one.edges if len(e.link_faces) == 1]
        if rim:
            bmesh.ops.holes_fill(one, edges=rim, sides=8)
            bmesh.ops.triangulate(one, faces=[f for f in one.faces if len(f.verts) > 3])
            bmesh.ops.recalc_face_normals(one, faces=one.faces[:])
        open_ = sum(1 for e in one.edges if len(e.link_faces) != 2)
        if open_:
            bad = next(e for e in one.edges if len(e.link_faces) != 2)
            where = ", ".join(f"{v:.2f}" for v in bad.verts[0].co)
            print(f"!! {part} {p['mat']}: {open_} open edges, {len(bad.link_faces)} faces on one at ({where})")
        hard = 80 if p.get("bevel") else p["hard"]
        for e in one.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(hard)
        solids.append((p, one, open_))
    cut = kit.hide([(p["mat"], b, o) for p, b, o in solids], 0.03)
    bm = bmesh.new()
    kind = bm.faces.layers.int.new("kind")
    piece = bm.faces.layers.int.new("piece")
    for n, (p, one, _) in enumerate(solids):
        me = bpy.data.meshes.new("piece")
        one.to_mesh(me)
        one.free()
        start = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for face in bm.faces[start:]:
            face[kind], face[piece], face.smooth = mats.index(p["mat"]), n, True
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(part)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(part, me)
    bpy.context.scene.collection.objects.link(ob)
    weighted(ob)
    return ob, cut


def select(obs):
    import bpy
    for o in list(bpy.context.scene.objects):
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]


def weighted(ob):
    """Weighted normals: large planes stay flat and the turn is taken up at the edges."""
    import bpy
    select([ob])
    m = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    m.keep_sharp, m.weight, m.mode = True, 50, "FACE_AREA_WITH_ANGLE"
    bpy.ops.object.modifier_apply(modifier=m.name)


def mirror_object(source, name):
    import bpy
    from mathutils import Matrix
    me = source.data.copy()
    me.name = name
    normals = [(-n.vector.x, n.vector.y, n.vector.z) for n in me.corner_normals]
    # flip_normals keeps the first corner and turns the others round, the saved normals have to follow
    order = []
    for f in me.polygons:
        loop = list(f.loop_indices)
        order += [loop[0]] + loop[:0:-1]
    me.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
    me.flip_normals()
    me.normals_split_custom_set([normals[i] for i in order])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def unwrap(obs, dense):
    import bpy
    for o in obs.values():
        o.data.uv_layers.new(name="UVMap")
    select(list(obs.values()))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.002)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    for part, share in dense.items():
        if part in obs:
            for loop in obs[part].data.uv_layers[0].data:
                loop.uv = loop.uv * share
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.0025, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


# ---------------------------------------------------------------- the maps

def gpu(scene):
    import bpy
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        found = [d for d in prefs.devices if d.type == kind]
        for d in prefs.devices:
            d.use = d.type == kind
        if found:
            scene.cycles.device = "GPU"
            return kind
    scene.cycles.device = "CPU"
    return "CPU"


def bake_ao(obs, size):
    """Only from the part itself: what moves must not carry another part's shadow."""
    import bpy
    import numpy as np
    m = bpy.data.materials.new("bake")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    new, link = nt.nodes.new, nt.links.new
    out, emit, comb = new("ShaderNodeOutputMaterial"), new("ShaderNodeEmission"), new("ShaderNodeCombineColor")
    link(emit.outputs[0], out.inputs["Surface"])
    link(comb.outputs[0], emit.inputs["Color"])
    for i, far in ((0, 2.2), (1, 0.45)):
        ao = new("ShaderNodeAmbientOcclusion")
        ao.samples, ao.only_local = 16, True
        ao.inputs["Distance"].default_value = far
        link(ao.outputs["AO"], comb.inputs[i])
    img = bpy.data.images.new("ao", size, size, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    tex = new("ShaderNodeTexImage")
    tex.image = img
    nt.nodes.active = tex
    for o in obs:
        o.data.materials.clear()
        o.data.materials.append(m)
    s = bpy.context.scene
    device = gpu(s)
    s.cycles.samples = 8
    select(obs)
    bpy.ops.object.bake(type="EMIT", margin=4, use_clear=True)
    px = np.empty(size * size * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(size, size, 4)[..., :3].copy(), device


def texels(c, obs, size):
    """For every texel on the creature: place, normal, tangent frame, material, part, piece and flow."""
    import numpy as np
    n = size
    keys = dict(P=3, N=3, T=3, B=3, F=3)
    img = {k: np.zeros((n, n, d), np.float32) for k, d in keys.items()}
    K, W, Q = -np.ones((n, n), int), -np.ones((n, n), int), -np.ones((n, n), int)
    for w, (part, o) in enumerate(obs.items()):
        me = o.data
        me.calc_tangents(uvmap="UVMap")
        uv = np.array([d.uv for d in me.uv_layers[0].data])
        co = np.array([v.co for v in me.vertices])
        vi = np.array([l.vertex_index for l in me.loops])
        nor = np.array([l.normal for l in me.loops])
        tan = np.array([l.tangent for l in me.loops])
        bit = np.cross(nor, tan) * np.array([l.bitangent_sign for l in me.loops])[:, None]
        kind = np.array([d.value for d in me.attributes["kind"].data])
        piece = np.array([d.value for d in me.attributes["piece"].data])
        for f in me.polygons:
            loops = list(f.loop_indices)
            a = uv[loops] * n - 0.5
            lo = np.clip(np.floor(a.min(0)).astype(int) - 1, 0, n - 1)
            hi = np.clip(np.ceil(a.max(0)).astype(int) + 1, 0, n - 1)
            xs, ys = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
            det = (a[1, 1] - a[2, 1]) * (a[0, 0] - a[2, 0]) + (a[2, 0] - a[1, 0]) * (a[0, 1] - a[2, 1])
            if abs(det) < 1e-9:
                continue
            u = ((a[1, 1] - a[2, 1]) * (xs - a[2, 0]) + (a[2, 0] - a[1, 0]) * (ys - a[2, 1])) / det
            v = ((a[2, 1] - a[0, 1]) * (xs - a[2, 0]) + (a[0, 0] - a[2, 0]) * (ys - a[2, 1])) / det
            b = np.stack([u, v, 1 - u - v], -1)
            soft = 1.0 / max(math.sqrt(abs(det)), 1)
            ok = (b > -soft).all(-1)
            real = (b > -1e-6).all(-1)
            X, Y = xs[ok], ys[ok]
            take = real[ok] | (K[Y, X] < 0)
            X, Y, b = X[take], Y[take], np.clip(b[ok][take], 0, 1)
            b /= b.sum(-1, keepdims=True)
            img["P"][Y, X] = b @ co[vi[loops]]
            img["N"][Y, X] = b @ nor[loops]
            img["T"][Y, X] = b @ tan[loops]
            img["B"][Y, X] = b @ bit[loops]
            K[Y, X], W[Y, X], Q[Y, X] = kind[f.index], w, piece[f.index]
        me.free_tangents()
    return img, K, W, Q


def unit(a):
    import numpy as np
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def smin(a, b, k):
    import numpy as np
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


def gradient(f, P, eps=0.025):
    import numpy as np
    g = np.empty_like(P)
    for i in range(3):
        d = np.zeros(3, P.dtype)
        d[i] = eps
        g[:, i] = f(P + d) - f(P - d)
    return unit(g)


def high_normals(c, names, P, N, W, Q):
    """The normal of the distance field the low mesh was made from: the creases and muscles the triangles lost."""
    import numpy as np
    fields = {p: [(n, q["field"]) for n, q in enumerate(c.parts[p]) if "field" in q] for p in names}

    def whole(part):
        def f(X):
            d = np.full(len(X), 1e3)
            for _, field in fields[part]:
                d = np.minimum(d, field.value(X))
            return d
        return f
    out = N.copy()
    for w, part in enumerate(names):
        for n, field in fields[part]:
            sel = np.nonzero((W == w) & (Q == n))[0]
            if not len(sel):
                continue
            X = P[sel].astype(float)
            g = gradient(field.value, X)
            for a, b, k in c.blend:
                other = b if a == part else a if b == part else None
                if other not in fields or not fields[other]:
                    continue
                o = whole(other)
                near = np.clip(1 - np.abs(o(X)) / k, 0, 1)
                m = near > 0
                if m.any():
                    j = gradient(lambda Y: smin(field.value(Y), o(Y), k), X[m])
                    g[m] = unit(g[m] * (1 - near[m, None]) + j * near[m, None])
            # where the field and the triangle disagree wildly (a tip the mesh cut off) the triangle wins
            agree = np.clip(((g * N[sel]).sum(-1) - .1) / .4, 0, 1)
            out[sel] = unit(N[sel] * (1 - agree[:, None]) + g * agree[:, None])
    return out


def sample(obs_part, count_per, rng):
    """Points spread by area over the triangles of one object, with their normals and kind."""
    import numpy as np
    me = obs_part.data
    co = np.array([v.co for v in me.vertices])
    tri = np.array([[me.loops[i].vertex_index for i in f.loop_indices] for f in me.polygons])
    kind = np.array([d.value for d in me.attributes["kind"].data])
    piece = np.array([d.value for d in me.attributes["piece"].data])
    a, b, c = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    cr = np.cross(b - a, c - a)
    area = np.linalg.norm(cr, axis=1) / 2
    want = area * count_per[kind]
    count = np.floor(want + rng.random(len(want))).astype(int)
    idx = np.repeat(np.arange(len(tri)), count)
    r1, r2 = np.sqrt(rng.random(len(idx))), rng.random(len(idx))
    P = a[idx] * (1 - r1)[:, None] + b[idx] * (r1 * (1 - r2))[:, None] + c[idx] * (r1 * r2)[:, None]
    return P, unit(cr[idx]), kind[idx], piece[idx]


def locks(c, obs, names, P, N, F, K, W, rng):
    """Locks of fur, grooves and pores as small shapes laid on the surface. Returns their height, slope and shade."""
    import numpy as np
    mats = list(c.colour)
    M = len(P)
    height, grad = np.zeros(M), np.zeros((M, 3))
    shade, tip = np.zeros(M), np.zeros(M)
    density = np.array([(SURFACES[c.colour[m][0]]["locks"] or (0,))[0] for m in mats], float)
    for w, part in enumerate(names):
        if part in c.mirrors:
            continue
        mine = np.nonzero(W == w)[0]
        if not len(mine):
            continue
        sp, sn, sk, sq = sample(obs[part], density, rng)
        for mi, m in enumerate(mats):
            spec = SURFACES[c.colour[m][0]]["locks"]
            here = mine[K[mine] == mi]
            pts = sp[sk == mi]
            if not spec or not len(here) or not len(pts):
                continue
            _, length, half, high, jitter, light, strands = spec
            nor = sn[sk == mi]
            flow = c.flow(pts, part, m) if c.flow else np.tile((0, .45, -1.0), (len(pts), 1))
            for q in np.unique(sq[sk == mi]):
                own = c.parts[part][q].get("flow")
                if own:
                    at = sq[sk == mi] == q
                    flow[at] = own(pts[at])
            flow = unit(flow + rng.normal(0, .14, flow.shape))
            flow = unit(flow - nor * (flow * nor).sum(-1)[:, None])
            side = np.cross(nor, flow)
            cell = length
            X = P[here]
            low = X.min(0)
            ids = np.floor((X - low) / cell).astype(np.int64)
            key = ids[:, 0] * 1000003 + ids[:, 1] * 1009 + ids[:, 2]
            order = np.argsort(key)
            skey = key[order]
            uniq, start = np.unique(skey, return_index=True)
            table = {int(u): (int(s), int(e)) for u, s, e in zip(uniq, start, list(start[1:]) + [len(skey)])}
            best = np.zeros(len(here))
            for i in range(len(pts)):
                # the lock runs from its root to its tip, the middle is half way along
                mid = pts[i] + flow[i] * length * .5
                lo = np.floor((mid - low - length * .6) / cell).astype(int)
                hi = np.floor((mid - low + length * .6) / cell).astype(int)
                got = []
                for x in range(lo[0], hi[0] + 1):
                    for y in range(lo[1], hi[1] + 1):
                        for z in range(lo[2], hi[2] + 1):
                            span = table.get(x * 1000003 + y * 1009 + z)
                            if span:
                                got.append(order[span[0]:span[1]])
                if not got:
                    continue
                j = np.concatenate(got)
                d = X[j] - pts[i]
                u = d @ flow[i] / length
                v = d @ side[i]
                on = (u > 0) & (u < 1) & (np.abs(d @ nor[i]) < max(length * .35, .1))
                j, u, v = j[on], u[on], v[on]
                if not len(j):
                    continue
                wide = half * np.sqrt(np.clip(np.sin(np.pi * np.clip(u * .85 + .1, 0, 1)), 0, 1))
                t = v / wide
                on = np.abs(t) < 1
                j, u, t, wide = j[on], u[on], t[on], wide[on]
                # later locks lie over earlier ones, more so towards their tips
                lift = high * (.35 + .65 * np.sqrt(u)) * (1 - t * t)
                score = lift * (.75 + .5 * rng.random())
                win = score > best[j]
                j, u, t, wide, lift = j[win], u[win], t[win], wide[win], lift[win]
                best[j] = score[win]
                comb = np.cos(t * np.pi * strands) if strands > 1 else np.zeros_like(t)
                k = here[j]
                height[k] = lift + comb * high * .18
                dv = high * (.35 + .65 * np.sqrt(u)) * (-2 * t / wide) - (high * .18 * np.pi * strands * np.sin(t * np.pi * strands) / wide if strands > 1 else 0)
                du = high * .65 * .5 / np.sqrt(np.maximum(u, .06)) * (1 - t * t) / length
                grad[k] = side[i] * np.atleast_1d(dv)[:, None] + flow[i] * du[:, None]
                shade[k] = rng.normal(0, 1) * jitter * .7 + comb * jitter * .3 - np.abs(t) * jitter * .5
                tip[k] = light * u ** 2
    return height, grad, shade, tip


def noise(P, scale=1.0, seed=0, octaves=3):
    import kit
    return kit.noise(P, scale, seed, octaves)


def bleed(img, on, rounds=16):
    import numpy as np
    have = on.copy()
    for _ in range(rounds):
        total, count = np.zeros_like(img), np.zeros(have.shape)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            h = np.roll(have, (dy, dx), (0, 1))
            total += np.roll(img, (dy, dx), (0, 1)) * h[..., None]
            count += h
        new = ~have & (count > 0)
        img[new] = total[new] / count[new][:, None]
        have |= new
    img[~have] = img[on].mean(0)
    return img


def save_png(path, px, grey=False):
    import bpy
    import numpy as np
    n = px.shape[0]
    im = bpy.data.images.new(os.path.basename(path), n, n, alpha=False)
    if "color" not in path and "emissive" not in path:
        im.colorspace_settings.name = "Non-Color"
    full = np.ones((n, n, 4), np.float32)
    full[..., :3] = px
    im.pixels.foreach_set(full.ravel())
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()
    return im


def maps(c, obs, size, folder):
    import numpy as np
    names = list(obs)
    base = [p for p in names if p not in c.mirrors]
    ao, device = bake_ao([obs[p] for p in base], size)
    img, K, W, Q = texels(c, {p: obs[p] for p in base}, size)
    on = K >= 0
    P = img["P"][on].astype(float)
    N, T, B = unit(img["N"][on].astype(float)), unit(img["T"][on].astype(float)), unit(img["B"][on].astype(float))
    kind, part, piece = K[on], W[on], Q[on]
    mats = list(c.colour)
    rng = np.random.default_rng(7)
    t = time.time()
    hi = high_normals(c, base, P, N, part, piece)
    print(f"mob high normals {time.time() - t:.0f} s")
    t = time.time()
    height, grad, shade, tip = locks(c, obs, base, P, N, img["F"][on], kind, part, rng)
    print(f"mob surface detail {time.time() - t:.0f} s")

    class Ctx:
        pass
    x = Ctx()
    x.P, x.N, x.kind, x.part = P, hi, kind, part
    x.x, x.y, x.z = P.T
    x.ao, x.tight = ao[on][:, 0], ao[on][:, 1]
    x.height = height
    x.mat = lambda *n: np.isin(kind, [mats.index(m) for m in n if m in mats])
    x.on = lambda *n: np.isin(part, [base.index(p) for p in n if p in base])
    x.noise = noise
    surface = [SURFACES[c.colour[m][0]] for m in mats]
    x.colour = np.array([c.colour[m][1] for m in mats], float)[kind]
    x.rough = np.array([s["rough"] for s in surface], float)[kind]
    x.metal = np.array([s["metal"] for s in surface], float)[kind]
    speck = np.array([s.get("speck", .03) for s in surface], float)[kind]
    x.wet, x.glow = np.zeros(len(P)), np.zeros((len(P), 3))
    x.shade, x.tip = shade, tip
    if c.paint:
        c.paint(x)

    colour = x.colour * (1 + x.shade + x.tip)[:, None]
    # broad patches and fine speckle, so no surface is one flat fill
    broad = noise(P, .75, 3, 3) - .5
    fine = noise(P, 7.0, 9, 2) - .5
    colour = colour * (1 + broad * .15 + fine * speck * 3)[:, None]
    occlusion = np.clip(x.ao, 0, 1) ** 1.1 * (.55 + .45 * np.clip(x.tight, 0, 1))
    colour = colour * (.30 + .70 * occlusion)[:, None]
    zs = P[:, 2]
    fall = np.clip((zs - zs.min()) / max(zs.max() - zs.min(), 1e-6), 0, 1)
    colour = colour * (.86 + .2 * fall)[:, None]
    # valleys between locks are darker
    deep = np.array([(s["locks"] or (0, 1, 1, 1))[3] for s in surface], float)[kind]
    colour = colour * (.86 + .14 * np.clip(x.height / np.maximum(deep, 1e-3), 0, 1.2))[:, None]
    wet = np.clip(x.wet, 0, 1)
    colour = colour * (1 - .12 * wet)[:, None]
    rough = x.rough * (1 - wet) + .18 * wet + (noise(P, 3.0, 21, 2) - .5) * .12

    flat = grad - hi * (grad * hi).sum(-1)[:, None]
    slope = np.linalg.norm(flat, axis=-1, keepdims=True)
    flat = flat * np.minimum(1, 1.1 / np.maximum(slope, 1e-6))
    bent = unit(hi - flat * .8)
    ts = np.stack([(bent * T).sum(-1), (bent * B).sum(-1), (bent * N).sum(-1)], -1)
    ts[:, 2] = np.maximum(ts[:, 2], .25)
    ts = unit(ts)

    out = {}
    for name, value in (("color", colour), ("normal", ts * .5 + .5), ("roughness", rough), ("metalness", x.metal),
                        ("emissive", x.glow)):
        if name == "emissive" and not value.any():
            continue
        px = np.zeros((size, size, 3), np.float32)
        px[on] = np.clip(value if value.ndim == 2 else value[:, None], 0, 1)
        px = bleed(px, on)
        out[name] = save_png(os.path.join(folder, f"{c.kind}_{name}.png"), px)
    means = {}
    flat_colour = np.clip(colour, 0, 1)
    for i, p in enumerate(base):
        means[p] = [int(round(float(v) * 255)) for v in flat_colour[part == i].mean(0)]
    for right, left in c.mirrors.items():
        means[right] = means[left]
    return out, means, dict(fill=float(on.mean()), device=device)


def pbr_material(name, images):
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")

    def tex(key):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = images[key]
        return t
    nt.links.new(tex("color").outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex("roughness").outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(tex("metalness").outputs["Color"], bsdf.inputs["Metallic"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("normal").outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if "emissive" in images:
        nt.links.new(tex("emissive").outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 2.0
    bsdf.inputs["Specular IOR Level"].default_value = .35
    return m


# ---------------------------------------------------------------- out

def card(c, obs, means):
    """Sizes and joints in Roblox space. A MeshPart's Position is the middle of its mesh."""
    import numpy as np
    s = c.scale
    swap = lambda v: (-v[0], v[2], v[1])
    middle, parts = {}, {}
    for part, o in obs.items():
        co = np.array([v.co for v in o.data.vertices])
        middle[part] = (co.min(0) + co.max(0)) / 2
        d = co.max(0) - co.min(0)
        parts[part] = {"size": [round(float(v) * s, 4) for v in (d[0], d[2], d[1])], "tris": len(o.data.polygons), "color": means[part]}
    root = np.array(c.root, float)
    middle["HumanoidRootPart"] = root
    joints = []
    for name, parent, child, pivot in c.joints:
        joints.append({"name": name, "parent": parent, "child": child, "pivot": [round(float(v), 4) for v in pivot],
                       "c0": [round(float(v), 4) for v in swap((np.array(pivot) - middle[parent]) * s)],
                       "c1": [round(float(v), 4) for v in swap((np.array(pivot) - middle[child]) * s)]})
    return {"name": c.name, "kind": c.kind, "scale": s, "rootHeight": round(float(root[2]) * s, 4),
            "tris": sum(p["tris"] for p in parts.values()), "parts": parts, "joints": joints, "flinch": c.flinch}


def write_rig(c, card_):
    s = c.scale
    n = lambda v: "{ " + ", ".join(f"{x / s:.4f}".rstrip("0").rstrip(".") for x in v) + " }"
    out = ["--!strict", f"-- generated by art/mobs/pbr.py {c.kind}, do not edit. Meshes and maps: art/out/creatures/{c.kind}",
           f"-- stand (Mobs.luau) for this rig: {card_['rootHeight']}", "return {", "\tparts = {"]
    for p, v in card_["parts"].items():
        col = ", ".join(map(str, v["color"]))
        out.append(f'\t\t{{ name = "{p}", mesh = "{c.kind}_{p}", size = {n(v["size"])}, color = {{ {col} }} }},')
    out += ["\t},", "\tjoints = {"]
    for j in card_["joints"]:
        out += ["\t\t{", f'\t\t\tname = "{j["name"]}",', f'\t\t\tpart0 = "{j["parent"]}",', f'\t\t\tpart1 = "{j["child"]}",',
                f'\t\t\tc0 = {n(j["c0"])},', f'\t\t\tc1 = {n(j["c1"])},', "\t\t},"]
    out += ["\t},", f"\tscale = {s},", "\tflinch = { " + ", ".join(f'"{x}"' for x in c.flinch) + " },", "}"]
    with open(os.path.join(ROOT, "src", "shared", "Data", "MobRigs", c.kind + ".luau"), "w", newline="\n") as f:
        f.write("\n".join(out) + "\n")


def export(c, obs, folder):
    import bpy
    from mathutils import Matrix
    copies = []
    for part, o in obs.items():
        o.name = part + "_design"
        me = o.data.copy()
        me.transform(Matrix.Scale(c.scale, 4))
        ob = bpy.data.objects.new(f"{c.kind}_{part}", me)
        bpy.context.scene.collection.objects.link(ob)
        copies.append(ob)
    select(copies)
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(folder, c.kind + ".fbx"), use_selection=True, object_types={"MESH"}, global_scale=1.0, apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
        use_mesh_modifiers=True, mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False,
        bake_anim=False, path_mode="STRIP")
    for ob in copies:
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    for part, o in obs.items():
        o.name = part


def points_file(c, obs):
    """The corners of every part, so clips and poses can be checked against the floor (art/mobs/fourleg.py)."""
    import numpy as np
    points = {}
    for part, o in obs.items():
        co = np.array([v.co for v in o.data.vertices])
        far = {int(np.argmax(co @ np.array((x, y, z)))) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z}
        points[part] = [[round(float(-co[i][0]), 3), round(float(co[i][2]), 3), round(float(co[i][1]), 3)] for i in sorted(far)]
    os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
    with open(os.path.join(HERE, "work", c.kind + ".points.json"), "w") as f:
        json.dump(points, f)


def make(kind, size=1024, fast=False):
    import bpy
    start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = importlib.import_module(kind).creature()
    folder = os.path.join(OUT, kind)
    os.makedirs(folder, exist_ok=True)
    obs, cut = {}, 0
    for part, pieces in c.parts.items():
        obs[part], n = build_part(c, part, pieces)
        cut += n
    for right, left in c.mirrors.items():
        obs.pop(right, None)
    unwrap(obs, getattr(c, "dense", {}))
    for right, left in c.mirrors.items():
        obs[right] = mirror_object(obs[left], right)
    print(f"mob meshes {time.time() - start:.0f} s, {cut} buried triangles left out")
    images, means, info = maps(c, obs, size, folder)
    m = pbr_material(c.kind, images)
    for o in obs.values():
        o.data.materials.clear()
        o.data.materials.append(m)
        for f in o.data.polygons:
            f.material_index = 0
    card_ = card(c, obs, means)
    points_file(c, obs)
    if not fast:
        write_rig(c, card_)
        export(c, obs, folder)
    with open(os.path.join(folder, c.kind + ".rig.json"), "w", newline="\n") as f:
        json.dump(card_, f, indent=1)
    for im in images.values():
        im.pack()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, kind + ".blend"), compress=True)
    print(f"mob {c.name}: {card_['tris']} triangles, atlas {info['fill']:.0%} full at {size}, AO on {info['device']}, "
          f"{time.time() - start:.0f} s")
    print("mob " + ", ".join(f"{p} {v['tris']}" for p, v in card_["parts"].items()))


def inside(args):
    fast = "--fast" in args
    size = int(args[args.index("--size") + 1]) if "--size" in args else 512 if fast else 1024
    make(args[0], size, fast)


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        import build
        build.blender(os.path.abspath(__file__), sys.argv[1:])
