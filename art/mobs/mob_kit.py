"""Small pieces shared by the three mobs of Redroot and the hive."""
import math
import random

from mathutils import Vector

import parts_kit as K
from shapes import curve, tube


def V(*p):
    return Vector(p)


def ball(c, part, mat, p, r):
    """What two neighbours share at a pivot."""
    n = 7
    verts, faces = [tuple(V(*p) + V(0, 0, -r))], []
    for z, w in ((-.5, .87), (.5, .87)):
        verts += [tuple(V(*p) + V(math.cos(math.tau * k / n) * r * w, math.sin(math.tau * k / n) * r * w, z * r)) for k in range(n)]
    verts.append(tuple(V(*p) + V(0, 0, r)))
    for k in range(n):
        j = (k + 1) % n
        faces += [(0, 1 + j, 1 + k), (1 + k, 1 + j, 1 + n + j, 1 + n + k), (1 + n + k, 1 + n + j, 1 + 2 * n)]
    c.mesh(part, mat, (verts, faces), 80)


def spike(c, part, mat, pts, radius, sides=4, steps=4, flat=.75):
    path = curve(pts, steps)
    r = [radius * (1 - (i / (steps - 1)) ** 1.5) for i in range(steps)]
    r[-1] = 0
    c.mesh(part, mat, tube(path, r, sides, flat), 50)


def rod(c, part, mat, pts, r0, r1, sides=5, steps=6, flat=1.0, hard=55):
    path = curve(pts, steps)
    c.mesh(part, mat, tube(path, [r0 + (r1 - r0) * i / (steps - 1) for i in range(steps)], sides, flat), hard)


def braid(c, part, mat, pts, base, tip, seed, strands=3, turns=1.2, steps=12, sides=5):
    c.mesh(part, mat, K.twisted_root(pts, base, tip, strands, turns, seed, steps, sides), 55)


def husk(c, part, mat, at, up, out, length, width, lift=.3, thick=.07):
    """A lifted plate of bark: fixed at `at`, its free end standing away from the body."""
    a, up, out = V(*at), V(*up).normalized(), V(*out).normalized()
    across = up.cross(out).normalized()
    rnd = random.Random(int((a.x * 7 + a.z * 13) * 10))
    rows = []
    for k, (s, w, o) in enumerate(((0, .75, -.04), (.45, 1.0, .10), (1.0, .55, 1.0))):
        row = [a + up * (length * s + (rnd.uniform(-.18, .1) * length if k == 2 else 0)) + across * width * w * u / 2 + out * (lift * o - abs(u) * .08)
               for u in (-1, -.35, .35, 1)]
        rows.append(row)
    from shapes import sheet
    c.mesh(part, mat, sheet(rows, thick), 34)


def worn(c, names, width=.08, angle=28):
    """For every texel, how close it lies to a raised hard edge of its own part: 1 on the edge, 0 from `width` studs on.
    For paint(), so dry edges stay light and the form holds at play size."""
    import bmesh
    import bpy
    import numpy as np
    out = np.zeros(len(c.P))
    for name in names:
        at = np.nonzero(c.on(name))[0]
        ob = bpy.data.objects.get(name)
        if ob is None or not len(at):
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.normal_update()
        ends = [[tuple(ob.matrix_world @ v.co) for v in e.verts] for e in bm.edges
                if len(e.link_faces) == 2 and e.is_convex and e.calc_face_angle(0) > math.radians(angle)]
        bm.free()
        if not ends:
            continue
        ends = np.array(ends, float)
        a, ab = ends[:, 0], ends[:, 1] - ends[:, 0]
        length = np.maximum((ab * ab).sum(-1), 1e-9)
        for i in range(0, len(at), 2000):
            pick = at[i:i + 2000]
            ap = c.P[pick][:, None, :] - a
            t = np.clip((ap * ab).sum(-1) / length, 0, 1)
            d = np.sqrt(((ap - ab * t[..., None]) ** 2).sum(-1).min(1))
            out[pick] = np.clip(1 - d / width, 0, 1)
    return out
