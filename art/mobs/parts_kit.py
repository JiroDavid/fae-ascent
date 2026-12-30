"""The shared creature kit (docs/combat/CREATURES.md 1b). Every function returns (verts, faces) of a closed mesh in
Blender space: x the creature's left, -y its front, z up. Pieces made along a path take their points in place; the others
sit at the origin facing -y, move them with shapes.turned(piece, matrix).

    python3 art/mobs/parts_kit.py      renders every piece: art/out/review/creatures/parts_kit.png"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if __name__ == "__main__" and "--" not in sys.argv:
    import build
    build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
    sys.exit()

from mathutils import Vector  # noqa: E402

from shapes import TAU, at, curve, join, lathe, rot, turned  # noqa: E402  # noqa: E402


def circle(n, flat=1.0, phase=0.0):
    return [(math.cos(TAU * i / n + phase), math.sin(TAU * i / n + phase) * flat) for i in range(n)]


def rect(w, h, chamfer):
    """A cross section with its corners cut, so an edge catches light."""
    a, b, c = w / 2, h / 2, min(chamfer, w / 3, h / 3)
    return [(a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b)]


def loft(path, sections, up=(0, 0, 1)):
    """sections: one list of (side, up) per point of the path, all the same length. A single point closes to a tip."""
    pts = [Vector(p) for p in path]
    verts, rings, side = [], [], None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if side is None:
            side = d.cross(Vector(up))
            side = side.normalized() if side.length > 1e-4 else d.cross(Vector((1, 0, 0))).normalized()
        side = (side - d * side.dot(d)).normalized()
        other = side.cross(d)
        rings.append(list(range(len(verts), len(verts) + len(sections[i]))))
        verts += [tuple(p + side * a + other * b) for a, b in sections[i]]
    faces = []
    for a, b in zip(rings, rings[1:]):
        n = max(len(a), len(b))
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1:
                faces.append((a[0], b[i], b[j]))
            elif len(b) == 1:
                faces.append((a[j], a[i], b[0]))
            else:
                faces.append((a[j], a[i], b[i], b[j]))
    if len(rings[0]) > 1:
        faces.append(tuple(rings[0]))
    if len(rings[-1]) > 1:
        faces.append(tuple(reversed(rings[-1])))
    return verts, faces


def taper(path, widths, section, up=(0, 0, 1), tip=True):
    """section scaled by widths[i] along the path."""
    secs = [[(a * w, b * w) for a, b in section] for w in widths]
    if tip:
        secs[-1] = [(0, 0)]
    return loft(path, secs, up)


def along(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


# ---------------------------------------------------------------- horn, tooth, claw

def horn(points, base, tip=0.0, sides=12, steps=16, flat=0.85, ridges=0, depth=0.06, up=(0, 0, 1)):
    """A curved horn through the points. ridges: raised growth rings."""
    path = curve(points, steps)
    w = [base + (tip - base) * (i / (steps - 1)) ** 0.9 for i in range(steps)]
    if ridges:
        w = [r * (1 + depth * max(0, math.sin(i / (steps - 1) * ridges * TAU)) * (1 - i / steps)) for i, r in enumerate(w)]
    return taper(path, w, circle(sides, flat), up, tip <= 0)


def tusk(root, length, radius, way=(0, -1, 0), lift=(0, 0, 1), curl=0.6, sides=10):
    r, w, u = Vector(root), Vector(way).normalized(), Vector(lift).normalized()
    pts = [r + w * length * t + u * length * curl * t ** 2.2 for t in (0, .25, .5, .75, 1)]
    return horn(pts, radius, 0, sides, 14, 0.8, up=tuple(u))


def claw(root, length, width, way=(0, -1, 0), down=(0, 0, -1), hook=0.7):
    """Deep at the root, thin underneath, hooked."""
    r, w, d = Vector(root), Vector(way).normalized(), Vector(down).normalized()
    pts = [r + w * length * t + d * length * hook * t ** 2.4 for t in (0, .2, .4, .6, .8, 1)]
    sec = [(-.5, -.2), (0, -1), (.5, -.2), (.42, .55), (0, .75), (-.42, .55)]
    return taper(pts, [width * (1 - (i / 5) ** 1.8) for i in range(6)], sec, tuple(-d))


def hoof(width, length, height, split=True, gap=0.05):
    """A cloven hoof standing on z=0, toes towards -y. The pastern enters from above near y=+0.15*length."""
    out = []
    for s in ((-1, 1) if split else (0,)):
        w = width / 2 if split else width
        cx = s * (w / 2 + gap / 2)
        # rings from the sole to the coronet: (z, front, back, half width)
        rings = ((0.0, -.50, .34, .50), (.07, -.52, .36, .53), (.42, -.40, .36, .50), (.78, -.25, .34, .46), (1.0, -.16, .30, .40))
        verts, faces, n = [], [], 10
        for z, front, back, half in rings:
            mid, rad = (front + back) / 2 * length, (back - front) / 2 * length
            for i in range(n):
                t = TAU * i / n
                c, sn = math.cos(t), math.sin(t)
                x = c * half * w * (1 if not s or c * s > 0 else .72)
                # the toe comes to a point towards the cleft
                y = mid + sn * rad * (1.0 + (.18 if sn < 0 and s and c * s < 0 else 0))
                verts.append((cx + x, y, z * height))
        for r in range(len(rings) - 1):
            for i in range(n):
                a, b = r * n + i, r * n + (i + 1) % n
                faces.append((a, b, b + n, a + n))
        faces.append(tuple(reversed(range(n))))
        faces.append(tuple((len(rings) - 1) * n + i for i in range(n)))
        out.append((verts, faces))
    return join(*out)


def eye(radius, sides=12):
    prof = [(radius * math.sin(a), -radius * math.cos(a)) for a in [math.pi * i / 8 for i in range(9)]]
    prof[0], prof[-1] = (0, -radius), (0, radius)
    return lathe(prof, sides)


def ear(base, tip, width, face=(0, -1, 0), cup=0.55, steps=12):
    """A leaf of a shell: hollow towards face."""
    b, t, f = Vector(base), Vector(tip), Vector(face).normalized()
    pts = [b.lerp(t, i / (steps - 1)) - f * math.sin(math.pi * i / (steps - 1)) * width * .12 for i in range(steps)]
    secs = []
    for i in range(steps):
        u = i / (steps - 1)
        w = width * (0.45 + .62 * math.sin(math.pi * min(u * .9 + .05, 1))) * math.sqrt(max(1 - u ** 2.6, 0))
        deep = cup * w * .55
        # outer arc bulges back, inner arc lies inside it, so there is an edge with thickness
        outer = [(math.cos(a) * w / 2, -math.sin(a) * deep - .04) for a in [math.pi * k / 8 for k in range(9)]]
        inner = [(math.cos(a) * w * .40, -math.sin(a) * deep * .62 + .03) for a in [math.pi * k / 8 for k in range(8, -1, -1)]]
        secs.append(outer + inner)
    secs[-1] = [(0, 0)]
    d = (t - b).normalized()
    front = (f - d * f.dot(d)).normalized()
    return loft(pts, secs, tuple(front))


# ---------------------------------------------------------------- fur, feather, cloth, cord, wood

def fur_clump(points, width, thick=0.45, steps=9, up=(1, 0, 0), teeth=0):
    """One large lock: a diamond section, widest a third along, sharp at the end."""
    path = curve(points, steps)
    w = []
    for i in range(steps):
        u = i / (steps - 1)
        w.append(width * (0.55 + 0.45 * math.sin(math.pi * min(u * 1.6 + .1, 1) * .75)) * (1 - u ** 2.0))
        if teeth and i % 2:
            w[-1] *= 1 - teeth
    sec = [(0, -thick * .7), (.42, -thick * .35), (.5, 0), (.30, thick * .6), (0, thick), (-.30, thick * .6), (-.5, 0), (-.42, -thick * .35)]
    return taper(path, w, sec, up)


def feather_clump(root, length, width, way, count=5, spread=25, seed=0, up=(0, 0, 1)):
    rnd, out = random.Random(seed), []
    r, w, u = Vector(root), Vector(way).normalized(), Vector(up).normalized()
    side = w.cross(u).normalized()
    for i in range(count):
        a = math.radians(spread * (i - (count - 1) / 2) / max(count - 1, 1) * 2)
        d = (w * math.cos(a) + side * math.sin(a)).normalized()
        ln = length * rnd.uniform(.8, 1.1) * (1 - abs(i - (count - 1) / 2) * .08)
        base = r + u * (i % 2) * width * .12
        out.append(fur_clump([base, base + d * ln * .5 + u * width * .12, base + d * ln], width, .18, 8, tuple(u)))
    return join(*out)


def cloth_strip(points, width, thick=0.08, seed=0, torn=0.35, steps=10):
    """A strip with a ragged cut end. Cloth, sail, wrap."""
    rnd = random.Random(seed)
    path = curve(points, steps)
    out, cols = [], 4
    for c in range(cols):
        # four narrow strips side by side, each ends at its own length
        cut = steps - (0 if c == 0 else int(rnd.random() * torn * steps))
        sub = [Vector(p) for p in path[:max(cut, 3)]]
        d = (sub[-1] - sub[0]).normalized()
        side = d.cross(Vector((0, -1, 0)))
        side = side.normalized() if side.length > 1e-3 else Vector((1, 0, 0))
        off = side * width * ((c + .5) / cols - .5)
        secs = [rect(width / cols * 1.04, thick, thick * .25) for _ in sub]
        secs[-1] = [(a * .15, b) for a, b in secs[-1]]
        out.append(loft([p + off for p in sub], secs, tuple(side.cross(d))))
    return join(*out)


def rope(points, radius, strands=3, turns=3.5, steps=64, sides=5):
    path = [Vector(p) for p in curve(points, steps)]
    out = []
    for s in range(strands):
        pts = []
        for i, p in enumerate(path):
            d = (path[min(i + 1, steps - 1)] - path[max(i - 1, 0)]).normalized()
            a = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()
            b = d.cross(a)
            t = TAU * (turns * i / (steps - 1) + s / strands)
            pts.append(p + (a * math.cos(t) + b * math.sin(t)) * radius * .55)
        out.append(taper(pts, [radius * .62] * steps, circle(sides), tip=False))
    return join(*out)


def twisted_root(points, base, tip, strands=3, turns=1.6, seed=0, steps=24, sides=8):
    """A few roots wound round each other, thick to thin."""
    rnd, out = random.Random(seed), []
    path = [Vector(p) for p in curve(points, steps)]
    for s in range(strands):
        pts, w = [], []
        length = rnd.uniform(.8, 1.0) if s else 1.0
        for i, p in enumerate(path[:max(4, int(steps * length))]):
            u = i / (steps - 1)
            d = (path[min(i + 1, steps - 1)] - path[max(i - 1, 0)]).normalized()
            a = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()
            t = TAU * (turns * u + s / strands)
            r = base + (tip - base) * u
            pts.append(p + (a * math.cos(t) + d.cross(a) * math.sin(t)) * r * .55)
            w.append(r * (.62 if s else .72) * (1 + .12 * math.sin(u * 23 + s)))
        out.append(taper(pts, w, circle(sides, .85), tip=True))
    return join(*out)


def plank(length, width, thick, seed=0, chamfer=0.07):
    """Lies along x, broken ends."""
    rnd = random.Random(seed)
    xs = [-length / 2, -length / 2 + .12, -length * .1, length * .25, length / 2 - .12, length / 2]
    secs = [rect(width * rnd.uniform(.94, 1.03), thick, chamfer) for _ in xs]
    secs[0] = [(a * .9, b * .7) for a, b in secs[0]]
    secs[-1] = [(a * .9, b * .7) for a, b in secs[-1]]
    return loft([(x, 0, rnd.uniform(-.02, .02)) for x in xs], secs)


def iron_band(points, width, thick=0.1, steps=20):
    path = curve(points, steps)
    return loft(path, [rect(thick, width, thick * .3)] * steps)


strap = iron_band


def buckle(size, thick=0.1):
    s = size / 2
    loop = [(-s, 0, -s * .7), (s, 0, -s * .7), (s, 0, s * .7), (-s, 0, s * .7), (-s, 0, -s * .7)]
    bars = [loft([loop[i], loop[i + 1]], [rect(thick, thick, thick * .3)] * 2, up=(0, -1, 0)) for i in range(4)]
    bars.append(loft([(0, -thick * .4, -s * .7), (0, -thick * .4, s * .7)], [rect(thick * .6, thick * .6, thick * .15)] * 2, up=(0, -1, 0)))
    return join(*bars)


# ---------------------------------------------------------------- stone and armour

def plate_slab(size="mid", seed=0, chamfer=0.09):
    """A broken slab standing on z=0, thin along y. size: small, mid or big."""
    w, h, t = {"small": (1.0, 1.2, .35), "mid": (1.7, 2.3, .55), "big": (2.6, 3.8, .8)}[size]
    rnd = random.Random(seed)
    outline = [(-.5, 0), (.5, 0), (.52, .45), (.34, .80), (.06, 1.0), (-.30, .86), (-.52, .5)]
    outline = [(x + rnd.uniform(-.06, .06), z + (rnd.uniform(-.07, .07) if z else 0)) for x, z in outline]
    verts, faces, n = [], [], len(outline)
    for y, k in ((-t / 2, 1), (-t / 2 + chamfer, 1), (t / 2 - chamfer, 1), (t / 2, 1)):
        edge = abs(abs(y) - t / 2) < 1e-6
        for x, z in outline:
            inset = 1 - (chamfer * 2 / w if edge else 0)
            verts.append((x * w * inset, y + (rnd.uniform(-.03, .03) if edge else 0), z * h * (inset if edge else 1)))
    for r in range(3):
        for i in range(n):
            a, b = r * n + i, r * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(3 * n + i for i in range(n)))
    return verts, faces


def armour_lame(width, height, arc=120, radius=None, thick=0.1, steps=10):
    """A curved band of plate round the z axis, bulging towards -y, with a rolled lower edge."""
    r = radius or width / (2 * math.sin(math.radians(arc) / 2))
    path, secs = [], []
    for i in range(steps):
        a = math.radians(-arc / 2 + arc * i / (steps - 1))
        path.append((math.sin(a) * r, -math.cos(a) * r, 0))
        dip = 1 - .18 * abs(i / (steps - 1) * 2 - 1) ** 3
        h = height * dip
        secs.append([(-thick * .5, -h / 2), (thick * .1, -h / 2 - .02), (thick * .9, -h / 2 + .03), (thick * .5, -h / 2 + .09), (thick * .5, h / 2 - .02), (thick * .3, h / 2), (-thick * .5, h / 2)])
    # loft takes side along the plate normal here
    return loft(path, secs, up=(0, 0, 1))


def rivet_strip(points, radius=0.09, count=6):
    path = curve(points, count)
    return join(*[turned(lathe([(0, -radius * .6), (radius, -radius * .3), (radius * .8, radius * .35), (0, radius * .65)], 7), at(*p, rot(90))) for p in path])


def pauldron(radius, lames=3, variant="round", thick=0.1):
    """Over the shoulder at the origin, open downwards. variant: round, ridge (a comb) or point (swept up)."""
    out = []
    for i in range(lames):
        r = radius * (1 + i * .09)
        z = -i * radius * .34
        lame = armour_lame(r * 2, radius * .46, 200, r, thick)
        out.append(turned(lame, at(0, 0, z) @ rot(0, 0, 90)))
    cap = []
    steps = 6
    for k in range(steps + 1):
        a = math.pi / 2 * k / steps
        cap.append((radius * math.cos(a) * 1.0, radius * .2 + radius * .55 * math.sin(a)))
    cap = [(cap[0][0] * .9, cap[0][1] - thick)] + cap
    cap[-1] = (0, cap[-1][1])
    out.append(lathe(cap, 14))
    if variant == "ridge":
        out.append(horn([(0, -radius * .92, radius * .34), (0, -radius * .5, radius * .68), (0, 0, radius * .78), (0, radius * .5, radius * .68), (0, radius * .92, radius * .34)], radius * .11, radius * .08, 8, 14, .6))
    elif variant == "point":
        out.append(horn([(0, 0, radius * .6), (radius * .5, .05, radius * 1.0), (radius * .7, .1, radius * 1.55)], radius * .3, 0, 8, 10, .6))
    return join(*out)


def greave(length, radius, variant="round", thick=0.1):
    """A shin plate from z=0 up, facing -y, with a knee cop."""
    zs = [0, length * .12, length * .5, length * .82, length]
    rs = [.78, .70, .92, 1.0, 1.04]
    out, secs, n = [], [], 9
    for r in rs:
        r *= radius
        outer = [(math.cos(a) * r, math.sin(a) * r) for a in [math.pi * k / (n - 1) for k in range(n)]]
        inner = [(x * (1 - thick / r), y * (1 - thick / r)) for x, y in reversed(outer)]
        secs.append(outer + inner)
    out.append(loft([(0, 0, z) for z in zs], secs, up=(1, 0, 0)))
    cop = lathe([(0, -.05), (radius * .62, 0), (radius * .45, radius * .28), (0, radius * (.6 if variant == "point" else .36))], 10)
    out.append(turned(cop, at(0, -radius * .92, length, rot(90))))
    if variant == "ridge":
        out.append(horn([(0, -radius * .70, length * .12), (0, -radius * .92, length * .5), (0, -radius * 1.0, length * .82)], radius * .10, radius * .10, 6, 8, .6))
    return join(*out)


def gauntlet(size, variant="round", thick=0.1):
    """A fist pointing to -y with its flared cuff behind, the wrist at the origin."""
    s = size
    out = [lathe([(s * .26, -s * .02), (s * .34, -s * .42), (s * .37, -s * .44), (s * .29, s * .02)], 10)]
    out = [turned(out[0], rot(-90))]
    out.append(loft([(0, s * .05, 0), (0, -s * .25, .03 * s), (0, -s * .52, 0)],
                    [rect(s * .52, s * .34, s * .09), rect(s * .64, s * .42, s * .12), rect(s * .60, s * .36, s * .10)]))
    for i in range(4):
        x = s * .15 * (i - 1.5)
        out.append(loft([(x, -s * .48, s * .10), (x, -s * .70, s * .04), (x, -s * .68, -s * .18), (x, -s * .48, -s * .20)],
                        [rect(s * .14, s * .14, s * .04)] * 4, up=(0, 1, 1)))
    out.append(loft([(s * .30, -s * .18, -.02), (s * .34, -s * .46, -s * .16), (s * .14, -s * .60, -s * .22)], [rect(s * .15, s * .15, s * .04)] * 3))
    if variant in ("ridge", "point"):
        for i in range(4):
            x = s * .15 * (i - 1.5)
            out.append(horn([(x, -s * .66, s * .08), (x, -s * .74, s * .16), (x, -s * (.80 if variant == "ridge" else .95), s * .20)], s * .055, 0, 6, 6, 1))
    return join(*out)


# ---------------------------------------------------------------- growth, bone, shell

def sac(radius, length, seed=0, sides=14, folds=7):
    """Hangs from the origin: a neck, a belly with flat folds."""
    rnd = random.Random(seed)
    prof = ((.0, 0), (.22, -.06), (.30, -.18), (.72, -.34), (1.0, -.58), (.94, -.78), (.62, -.93), (.0, -1.0))
    fold = [1 + .09 * math.sin(i * folds / sides * TAU) + rnd.uniform(-.03, .03) for i in range(sides)]
    verts, rings = [], []
    for r, z in prof:
        if r == 0:
            rings.append([len(verts)])
            verts.append((0, 0, z * length))
            continue
        rings.append(list(range(len(verts), len(verts) + sides)))
        verts += [(math.cos(TAU * i / sides) * r * radius * fold[i], math.sin(TAU * i / sides) * r * radius * fold[i], z * length) for i in range(sides)]
    faces = []
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((a[0], b[i], b[j]) if len(a) == 1 else (a[j], a[i], b[0]) if len(b) == 1 else (a[j], a[i], b[i], b[j]))
    return verts, faces


def growth_fold(points, width, height, seed=0, steps=16):
    """A raised wet welt with a crease down its middle, ends sunk into the body."""
    rnd = random.Random(seed)
    path = curve(points, steps)
    w = [math.sin(math.pi * (i + .5) / steps) ** .6 * rnd.uniform(.85, 1.1) for i in range(steps)]
    sec = [(-.5 * width, -.15 * height), (-.40 * width, .55 * height), (-.18 * width, height), (0, .55 * height), (.18 * width, .9 * height), (.40 * width, .5 * height), (.5 * width, -.15 * height), (0, -.3 * height)]
    return loft(path, [[(a * k, b * k) for a, b in sec] for k in w])


def rib(radius, arc, thick, side=1, steps=14):
    """Curves from the spine at the origin down and round. side: 1 left, -1 right."""
    pts = [(side * math.sin(math.radians(arc) * i / (steps - 1)) * radius, 0, -(1 - math.cos(math.radians(arc) * i / (steps - 1))) * radius) for i in range(steps)]
    w = [thick * (1.0 - .55 * i / (steps - 1)) for i in range(steps)]
    return taper(pts, w, circle(8, .6), up=(0, 1, 0), tip=False)


def vertebra(size):
    s = size
    body = turned(lathe([(0, -.3 * s), (.36 * s, -.3 * s), (.28 * s, 0), (.36 * s, .3 * s), (0, .3 * s)], 9), rot(90))
    out = [body, horn([(0, 0, .2 * s), (0, .12 * s, .62 * s), (0, .34 * s, .92 * s)], .16 * s, .04 * s, 7, 8, .55, up=(0, 1, 0))]
    for sx in (1, -1):
        out.append(horn([(sx * .2 * s, 0, 0), (sx * .55 * s, .04 * s, .06 * s), (sx * .82 * s, .16 * s, -.04 * s)], .13 * s, .03 * s, 7, 8, .6))
    return join(*out)


def shell_segment(width, length, arc=140, thick=0.14, ridge=0.06, steps=12):
    """An arched band of shell over the y axis, its front lip raised to overlap the next."""
    r = width / (2 * math.sin(math.radians(arc) / 2))
    ys = (-length / 2, -length / 2 + .1, 0, length / 2)
    lifts = (thick * .4, thick + ridge, thick * .6, 0)
    verts, faces, n = [], [], steps
    for y, lift in zip(ys, lifts):
        for rr in (r + lift, r - thick + lift * .3):
            for i in range(n):
                a = math.radians(-arc / 2 + arc * i / (n - 1))
                verts.append((math.sin(a) * rr, y, math.cos(a) * rr - r))
    ring = lambda k: [k * 2 * n + i for i in range(n)] + [k * 2 * n + n + i for i in reversed(range(n))]
    for k in range(3):
        a, b = ring(k), ring(k + 1)
        for i in range(len(a)):
            j = (i + 1) % len(a)
            faces.append((a[i], b[i], b[j], a[j]))
    faces.append(tuple(ring(0)))
    faces.append(tuple(reversed(ring(3))))
    return verts, faces


def pieces():
    """name -> one of each, for the preview."""
    return {
        "horn": horn([(0, 0, 0), (.5, 0, .8), (.6, -.6, 1.6), (.2, -1.2, 1.9)], .34, 0, ridges=9),
        "tusk": tusk((0, .7, 0), 1.6, .22),
        "claw": claw((0, .6, .8), 1.3, .5),
        "hoof": hoof(1.4, 1.5, .9),
        "eye": eye(.6),
        "ear": ear((0, 0, 0), (.6, .2, 1.8), 1.0),
        "plate_slab small": plate_slab("small", 1),
        "plate_slab mid": plate_slab("mid", 2),
        "plate_slab big": plate_slab("big", 3),
        "armour_lame": armour_lame(1.8, .7),
        "rivet_strip": rivet_strip([(-1, 0, 0), (0, -.3, .2), (1, 0, 0)], .14),
        "pauldron round": pauldron(.8),
        "pauldron ridge": pauldron(.8, 2, "ridge"),
        "pauldron point": pauldron(.8, 3, "point"),
        "greave": greave(1.9, .5, "ridge"),
        "gauntlet": gauntlet(1.6, "point"),
        "strap": join(strap([(-1, 0, 0), (0, -.5, .3), (1, 0, .6)], .4), turned(buckle(.6), at(0, -.62, .3))),
        "cloth_strip": cloth_strip([(0, 0, 1.6), (.2, -.3, .6), (.1, 0, -.6)], 1.0, seed=4),
        "rope": rope([(-1, 0, 0), (0, -.3, .6), (1, 0, 0)], .18),
        "twisted_root": twisted_root([(-1.3, 0, 0), (-.3, -.3, .6), (.6, 0, .2), (1.4, 0, .8)], .4, .1),
        "growth_fold": growth_fold([(-1.2, 0, 0), (0, -.2, .4), (1.2, 0, 0)], .8, .4),
        "sac": turned(sac(.9, 1.9), at(0, 0, 1.4)),
        "rib": rib(1.4, 130, .2),
        "vertebra": vertebra(1.2),
        "fur_clump": fur_clump([(0, 0, 1.6), (0, -.4, .7), (.2, -.3, -.3)], .8),
        "feather_clump": feather_clump((0, 0, 1.4), 2.0, .45, (0, -.3, -1), 5, up=(0, -1, 0)),
        "shell_segment": shell_segment(2.2, 1.2),
        "plank": plank(2.6, .6, .2),
        "iron_band": join(iron_band([(-.9, 0, 0), (0, -.7, 0), (.9, 0, 0)], .35), rivet_strip([(-.7, -.42, 0), (0, -.75, 0), (.7, -.42, 0)], .09, 3)),
    }


def inside(_):
    import bpy

    import stage
    bpy.ops.wm.read_factory_settings(use_empty=True)
    stage.kit_sheet(pieces())


if __name__ == "__main__":
    inside(sys.argv[sys.argv.index("--") + 1:])
