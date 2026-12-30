"""The warden set's own bake: art/mobs/pbr.py's occlusion and texel tables, but the surfaces are laid from tiling CC0
sources that follow each piece (bark along every root, grain along every billet, scratches along every blade).

Sources, all Poly Haven CC0: bark_brown_02 (art/out/tex), brown_planks_03 (art/out/tex/pbr/src), rusty_metal_02 and
brown_leather (art/weapons/fetch_tex.py)."""
import math
import os

import bmesh
import bpy
import numpy as np

import pbr
from pbr import rgb

ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAU = math.tau


def load(path, size=None):
    """size: (width, height) to shrink to, so a source is never much finer than the sheet and does not turn to speckle."""
    im = bpy.data.images.load(path)
    if size:
        im.scale(*size)
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    bpy.data.images.remove(im)
    return px.reshape(h, w, 4)[..., :3].copy()


def lum(a):
    return a @ np.array((.3, .59, .11), np.float32)


def sample(tile, u, v):
    """Bilinear, wrapping; u and v count tiles."""
    h, w = tile.shape[:2]
    x, y = (u % 1.0) * w - .5, (v % 1.0) * h - .5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    if tile.ndim == 3:
        fx, fy = fx[:, None], fy[:, None]
    x0, y0, x1, y1 = x0 % w, y0 % h, (x0 + 1) % w, (y0 + 1) % h
    return (tile[y0, x0] * (1 - fx) * (1 - fy) + tile[y0, x1] * fx * (1 - fy) + tile[y1, x0] * (1 - fx) * fy + tile[y1, x1] * fx * fy)


def flatten(a):
    """Luminance around 0 with its broad shading taken out: what is left is the grain."""
    g = lum(a)
    soft = g
    for axis in (0, 1):
        k = soft.shape[0] // 20
        pad = np.concatenate([soft.take(range(soft.shape[axis] - k, soft.shape[axis]), axis), soft, soft.take(range(k), axis)], axis)
        total = np.cumsum(pad, axis=axis, dtype=np.float64)
        n = soft.shape[axis]
        soft = ((total.take(range(2 * k, 2 * k + n), axis) - total.take(range(0, n), axis)) / (2 * k)).astype(np.float32)
    d = g - soft
    return d / max(float(d.std()), 1e-4)


def scratches(size=1024, count=1100, seed=5):
    """Thin broken lines, nearly all along v."""
    rnd = np.random.default_rng(seed)
    out = np.zeros((size, size), np.float32)
    for _ in range(count):
        a = rnd.normal(0, .07) if rnd.random() < .9 else rnd.uniform(-1.2, 1.2)
        long = rnd.uniform(20, 190)
        x, y = rnd.uniform(0, size), rnd.uniform(0, size)
        strength = rnd.uniform(.35, 1.0)
        t = np.arange(0, long, .7)
        fade = np.sin(np.pi * t / long) ** .4
        xs, ys = (x + np.sin(a) * t).astype(int) % size, (y + np.cos(a) * t).astype(int) % size
        out[ys, xs] = np.maximum(out[ys, xs], strength * fade)
    return out


def sources():
    tex, pbr_src, own = os.path.join(ART, "out", "tex"), os.path.join(ART, "out", "tex", "pbr", "src"), os.path.join(ART, "out", "weapons", "tex")
    planks = (os.path.join(pbr_src, f"brown_planks_03_{k}.jpg") for k in ("Diffuse", "nor_gl", "Rough"))
    sets = dict(bark=[os.path.join(tex, f"bark_{k}.jpg") for k in ("color", "normal", "rough")], wood=list(planks),
                metal=[os.path.join(own, f"metal_{k}.jpg") for k in ("color", "normal", "rough")],
                leather=[os.path.join(own, f"leather_{k}.jpg") for k in ("color", "normal", "rough")])
    out = {}
    for name, (c, n, r) in sets.items():
        small = dict(bark=(160, 256), metal=(320, 320), leather=(160, 160)).get(name)
        colour, normal, rough = load(c, small), load(n, small), lum(load(r, small))
        if name == "wood":
            # one board out of the floor of boards, mirrored so it meets itself
            w = colour.shape[1]
            cut = slice(int(w * .125), int(w * .215))
            colour, normal, rough = colour[:, cut], normal[:, cut], rough[:, cut]
            colour = np.concatenate([colour, colour[:, ::-1]], 1)
            flipped = normal[:, ::-1].copy()
            flipped[..., 0] = 1 - flipped[..., 0]
            normal, rough = np.concatenate([normal, flipped], 1), np.concatenate([rough, rough[:, ::-1]], 1)
        n3 = normal * 2 - 1
        slope = -n3[..., :2] / np.maximum(n3[..., 2:], .3)
        out[name] = dict(colour=colour, detail=flatten(colour), slope=slope.astype(np.float32), rough=rough)
    metal = out["metal"]["colour"]
    out["rust"] = np.clip((metal[..., 0] - metal[..., 2] - .12) * 2.6, 0, 1)
    out["scratch"] = scratches()
    return out


# ---------------------------------------------------------------- where on its piece a texel lies

def along_path(P, path, radius):
    """A root: how far along, how far round, and which way both run."""
    pts = np.array(path, float)
    tan = np.gradient(pts, axis=0)
    tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-9)
    n1 = np.zeros_like(pts)
    seed = np.array((1.0, 0, 0)) if abs(tan[0][0]) < .8 else np.array((0, 1.0, 0))
    for i in range(len(pts)):
        seed = seed - tan[i] * (seed @ tan[i])
        seed /= max(np.linalg.norm(seed), 1e-9)
        n1[i] = seed
    n2 = np.cross(tan, n1)
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    near = np.concatenate([np.argmin(((P[i:i + 4000, None] - pts[None]) ** 2).sum(-1), 1) for i in range(0, len(P), 4000)])
    d = P - pts[near]
    s = length[near] + (d * tan[near]).sum(-1)
    angle = np.arctan2((d * n2[near]).sum(-1), (d * n1[near]).sum(-1))
    around = n2[near] * np.cos(angle)[:, None] - n1[near] * np.sin(angle)[:, None]
    wraps = max(1, round(TAU * float(radius) / .55))
    return angle / TAU * wraps, s, around, tan[near]


def frame_of(shape, forced=None):
    co = np.array(shape[0], float)
    extent = co.max(0) - co.min(0)
    if forced is not None:
        a = np.array(forced, float)
    elif extent[2] > .35 * extent.max():
        a = np.array((0, 0, 1.0))
    else:
        a = np.linalg.svd(co - co.mean(0), full_matrices=False)[2][0]
    a = a / np.linalg.norm(a)
    b = np.cross((0, 1.0, 0) if abs(a[1]) < .9 else (1.0, 0, 0), a)
    b /= np.linalg.norm(b)
    return a, b, np.cross(a, b)


def boxed(P, N, frame):
    """Three flat projections in the piece's own frame, each texel taking the one it faces. v runs along the piece."""
    a, b, c = frame
    na, nb, nc = np.abs(N @ a), np.abs(N @ b), np.abs(N @ c)
    u, v = P @ b, P @ a
    Ud, Vd = np.tile(b, (len(P), 1)), np.tile(a, (len(P), 1))
    side = nb > nc
    u[side], Ud[side] = (P @ c)[side], c
    end = (na > nb) & (na > nc)
    u[end], v[end], Ud[end], Vd[end] = (P @ b)[end], (P @ c)[end], b, c
    return u, v, Ud, Vd


def edge_wear(P, part, piece, obs, width=.024, angle=28):
    """mob_kit.worn, piece by piece: a texel only asks the hard edges of the piece it lies on, which is what makes a
    2048 sheet bake in minutes."""
    out = np.zeros(len(P))
    for w, ob in enumerate(obs):
        owner = [d.value for d in ob.data.attributes["piece"].data]
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.normal_update()
        bm.faces.ensure_lookup_table()
        edges = {}
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.is_convex and e.calc_face_angle(0) > math.radians(angle):
                edges.setdefault(owner[e.link_faces[0].index], []).append([tuple(v.co) for v in e.verts])
        bm.free()
        for q, ends in edges.items():
            at = np.nonzero((part == w) & (piece == q))[0]
            ends = np.array(ends, float)
            a, ab = ends[:, 0], ends[:, 1] - ends[:, 0]
            long = np.maximum((ab * ab).sum(-1), 1e-9)
            step = max(1, 400000 // len(ends))
            for i in range(0, len(at), step):
                pick = at[i:i + step]
                ap = P[pick][:, None, :] - a
                t = np.clip((ap * ab).sum(-1) / long, 0, 1)
                d = np.sqrt(((ap - ab * t[..., None]) ** 2).sum(-1).min(1))
                out[pick] = np.clip(1 - d / width, 0, 1)
    return out


# ---------------------------------------------------------------- the maps

def bake(c, obs, size, folder, name, buds, blades, src):
    names = list(obs)
    ao, _ = pbr.bake_ao([obs[p] for p in names], size)
    img, K, W, Q = pbr.texels(c, obs, size)
    on = K >= 0
    P = img["P"][on].astype(float)
    N, T, B = (pbr.unit(img[k][on].astype(float)) for k in "NTB")
    kind, part, piece = K[on], W[on], Q[on]
    mats = list(c.colour)
    M = len(P)

    class Ctx:
        pass
    x = Ctx()
    x.P, x.N, x.part = P, N, part
    x.on = lambda *n: np.isin(part, [names.index(p) for p in n if p in names])
    x.noise = pbr.noise
    mat = lambda *n: np.isin(kind, [mats.index(m) for m in n])

    # where every texel lies on its own piece, in studs
    U, V = np.zeros(M), np.zeros(M)
    Ud, Vd = np.zeros((M, 3)), np.zeros((M, 3))
    rooted = np.zeros(M, bool)
    for w, p in enumerate(names):
        for q, row in enumerate(c.parts[p]):
            sel = np.nonzero((part == w) & (piece == q))[0]
            if not len(sel):
                continue
            if "path" in row:
                U[sel], V[sel], Ud[sel], Vd[sel] = along_path(P[sel], row["path"], row["girth"])
                rooted[sel] = True
            else:
                U[sel], V[sel], Ud[sel], Vd[sel] = boxed(P[sel], N[sel], frame_of(row["shape"], row.get("axis")))

    colour = np.array([c.colour[m][1] for m in mats], float)[kind]
    surface = [pbr.SURFACES[c.colour[m][0]] for m in mats]
    rough = np.array([s["rough"] for s in surface], float)[kind]
    metalness = np.array([s["metal"] for s in surface], float)[kind]
    slope = np.zeros((M, 3))
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)

    def lay(value, amount, only=None):
        a = np.clip(amount, 0, 1)
        if only is not None:
            a = a * only
        colour[:] = colour * (1 - a[:, None]) + np.asarray(value) * a[:, None]

    def relief(where, table, tu, tv, strength):
        """The source's own slopes, turned to follow the piece."""
        s = sample(table, tu, tv)
        slope[where] += (Ud[where] * s[:, :1] + Vd[where] * s[:, 1:]) * strength

    def gradient_map(d, stops):
        at = [s[0] for s in stops]
        return np.stack([np.interp(d, at, [s[1][i] for s in stops]) for i in range(3)], -1)

    fine, mid = pbr.noise(P, 26.0, 71, 2), pbr.noise(P, 7.0, 5, 3)
    hollow = ramp(1 - ao[on][:, 1], .12, .6)

    # ---- root bark: furrows along the root
    w = np.nonzero(mat("root"))[0]
    if len(w):
        tu = np.where(rooted[w], U[w], U[w] / .55)
        tv = V[w] / 1.15
        bark = src["bark"]
        d = sample(bark["detail"], tu, tv)
        colour[w] = gradient_map(d, ((-1.8, rgb(22, 9, 11)), (-.7, rgb(46, 21, 22)), (.1, rgb(80, 40, 32)), (1.0, rgb(114, 66, 48)), (2.2, rgb(156, 108, 80))))
        rough[w] = .55 + sample(bark["rough"], tu, tv) * .35
        relief(w, bark["slope"], tu, tv, 1.35)

    # ---- sawn heart and pale board: grain along the piece
    for material, stops in (("heart", ((-2.0, rgb(30, 14, 12)), (-.6, rgb(72, 40, 28)), (.3, rgb(112, 68, 46)), (1.8, rgb(166, 114, 76)))),
                            ("board", ((-2.0, rgb(78, 52, 34)), (-.6, rgb(130, 98, 70)), (.3, rgb(172, 140, 104)), (1.8, rgb(214, 188, 150))))):
        w = np.nonzero(mat(material))[0]
        if not len(w):
            continue
        wood = src["wood"]
        tu, tv = U[w] / .8, V[w] / 4.5
        colour[w] = gradient_map(sample(wood["detail"], tu, tv), stops)
        rough[w] = .45 + sample(wood["rough"], tu, tv) * .4
        relief(w, wood["slope"], tu, tv, 1.2)

    # ---- leather and thong
    w = np.nonzero(mat("leather", "wrap"))[0]
    if len(w):
        hide = src["leather"]
        tu, tv = U[w] / .5, V[w] / .5
        colour[w] *= np.clip(1 + sample(hide["detail"], tu, tv) * .2, .5, 1.6)[:, None]
        relief(w, hide["slope"], tu, tv, 1.6)
        lay(rgb(160, 120, 84), ramp(mid, .56, .66) * ramp(fine, .45, .6) * .55, mat("leather", "wrap"))

    # ---- metal: pitting, old rust, scratches down the length
    steel, iron, bronze, gold = mat("steel"), mat("iron"), mat("bronze"), mat("gold")
    metal = steel | iron | bronze | gold
    w = np.nonzero(metal)[0]
    tu, tv = U[w] / 1.3, V[w] / 1.3
    plate = src["metal"]
    pit, rust, scratch = np.zeros(M), np.zeros(M), np.zeros(M)
    pit[w] = sample(plate["detail"], tu, tv)
    rust[w] = sample(src["rust"], tu * .8 + .37, tv * .8)
    scratch[w] = sample(src["scratch"], U[w] / 3.2, V[w] / 3.2)
    relief(w, plate["slope"], tu, tv, .45)
    colour[w] *= np.clip(1 + pit[w] * .085, .72, 1.3)[:, None]
    rough[w] += (sample(plate["rough"], tu, tv) - .5) * .25
    # crisp patches of forge scale and rust, not clouds
    lay(rgb(88, 92, 106), ramp(mid + pit * .06, .6, .66) * .7, steel)
    lay(rgb(102, 56, 36), ramp(rust, .65, .9) * ramp(mid, .54, .62) * .6, steel | iron)
    lay(rgb(34, 30, 34), ramp(-pit, .7, 1.6) * .6, iron)
    lay(rgb(54, 40, 26), ramp(mid, .52, .62) * .65, bronze)
    lay(rgb(70, 104, 86), ramp(rust, .5, .8) * .5, bronze)
    lay(rgb(128, 90, 34), ramp(-pit, .9, 1.8) * .5, gold)

    # a full mirror only shows a dark sky: the steel keeps some colour of its own, as the iron tier does
    metalness[steel] = .7
    # blade flats and honed bevels
    blade = steel & x.on(*blades)
    honed = blade & (np.abs(N[:, 1]) < .93)
    lay(rgb(236, 242, 252), np.full(M, .78), honed)
    rough[honed] -= .13
    for p, half, z0, z1 in (("sword_shield", .1, .85, 2.55), ("greatsword", .17, 2.25, 4.65)):
        groove = steel & x.on(p)
        lay(rgb(30, 32, 40), ramp(half - np.abs(P[:, 0]), 0, .012) * ramp(P[:, 2] - z0, 0, .06) * ramp(z1 - P[:, 2], 0, .06) * .88, groove)
    cut = ramp(scratch, .3, .6)
    lay(rgb(226, 232, 242), cut * np.where(steel, .55, .25), steel | iron)
    rough[metal] -= (cut * .12)[metal]
    slope[w] += Ud[w] * (cut[w] * .25)[:, None]

    # ---- small things
    flesh = mat("bud")
    lay(rgb(74, 8, 24), ramp(mid, .48, .56) * .8, flesh)
    lay(rgb(222, 70, 58), ramp(fine, .6, .68) * .5, flesh)
    lay(rgb(72, 50, 40), ramp(fine, .55, .66) * .45, mat("thorn"))
    lay(rgb(150, 140, 116), ramp(mid, .5, .62) * .5, mat("string"))

    # ---- edge wear: narrow and broken, bright on metal
    edge = edge_wear(P, part, piece, [obs[p] for p in names])
    chip = ramp(edge, .3, .6) * ramp(pbr.noise(P, 9.0, 83, 3), .47, .55)
    for where, value, amount in ((steel, rgb(246, 248, 252), 1.0), (iron, rgb(196, 188, 176), .95), (bronze, rgb(240, 208, 148), .95),
                                 (gold, rgb(255, 232, 160), .9), (mat("heart", "board"), rgb(226, 194, 150), .65),
                                 (mat("root"), rgb(152, 104, 76), .45), (mat("leather", "wrap"), rgb(150, 116, 90), .55),
                                 (mat("thorn"), rgb(100, 72, 56), .5)):
        lay(value, chip * amount, where)
    rough[metal] -= (chip * .12)[metal]

    # ---- dirt packed in the joints
    dirt = hollow * (.55 + .45 * ramp(mid, .4, .6))
    lay(rgb(20, 14, 12), dirt * .9)
    rough += dirt * .25
    metalness *= 1 - dirt * .5

    # ---- glow: a thin seam in each bud
    glow = np.zeros((M, 3))
    for p, base, way, long in buds:
        if p not in names:
            continue
        d = P - np.array(base)
        way = np.array(way)
        t = d @ way / long
        near = (np.linalg.norm(d, axis=1) < long * 1.25) & flesh & x.on(p)
        s1 = np.cross(way, (0, 1.0, 0) if abs(way[1]) < .9 else (1.0, 0, 0))
        s1 /= np.linalg.norm(s1)
        around = np.arctan2(d @ np.cross(way, s1), d @ s1)
        seam = ramp(np.cos(around * 3 + 1.0), .6, .92) * ramp(t, .2, .4) + ramp(t, .78, .95)
        m = near & (seam > .05)
        glow[m] = np.clip(seam[m], 0, 1)[:, None] * np.array(rgb(196, 30, 42))
        lay(rgb(232, 66, 58), seam * .8, near)

    wet = ramp(pbr.noise(P, 4.0, 91, 2), .68, .71) * mat("root", "bud", "thorn") + ramp(pbr.noise(P, 4.5, 92, 2), .74, .77) * metal * .8
    colour *= (1 - .14 * wet)[:, None]
    rough = rough * (1 - wet) + .14 * wet
    occlusion = np.clip(ao[on][:, 0], 0, 1) ** .9
    colour *= (.55 + .45 * occlusion)[:, None]

    flat = slope - N * (slope * N).sum(-1)[:, None]
    steep = np.linalg.norm(flat, axis=-1, keepdims=True)
    flat *= np.minimum(1, 1.2 / np.maximum(steep, 1e-6))
    bent = pbr.unit(N - flat * .8)
    ts = np.stack([(bent * T).sum(-1), (bent * B).sum(-1), (bent * N).sum(-1)], -1)
    ts[:, 2] = np.maximum(ts[:, 2], .25)
    ts = pbr.unit(ts)

    out = {}
    for key, value in (("color", colour), ("normal", ts * .5 + .5), ("roughness", np.clip(rough, .08, 1)), ("metalness", metalness),
                       ("emissive", glow)):
        if key == "emissive" and not value.any():
            continue
        px = np.zeros((size, size, 3), np.float32)
        px[on] = np.clip(value if value.ndim == 2 else value[:, None], 0, 1)
        px = pbr.bleed(px, on, 8)
        out[key] = pbr.save_png(os.path.join(folder, f"{name}_{key}.png"), px)
    return out, float(on.mean())
