"""The Drowned Toll (docs/combat/CREATURES.md 2.10): the hour bell of the Low Tide Chapel on the Moonmere causeway.
The keeper rang it through the flood until its beam snapped. It came down on the altar step, split from the lip to the
shoulder, and sank with him. It still wears the snapped beam, the chapel's crescent and waves, his bell rope and what is
left of his robe; the two hands wear the keeper's stone cuffs.

    python3 art/mobs/pbr.py drowned_toll                model, maps, FBX, rig
    python3 art/mobs/stage.py drowned_toll --only sheet,close
    python3 art/mobs/toll_stage.py                      the posed frames

Blender space: x the creature's left, -y its front, z up, the floor at 0."""
import math
import sys

import numpy as np
from mathutils import Euler, Matrix, Vector

import parts_kit as K
import pbr
from pbr import Creature, rgb
from shapes import Soft, at, curve, join, lathe, sheet, turned

# run as a script, pbr.py is __main__ and `import pbr` is a second copy: both need the new surface
for _module in (pbr, sys.modules.get("__main__")):
    if hasattr(_module, "SURFACES"):
        _module.SURFACES.setdefault("bronze", dict(rough=.40, metal=1, locks=(5, .30, .10, .010, .05, .0, 1), speck=.05))

BRONZE, PATINA, PATINA_PALE, RUB = rgb(88, 68, 44), rgb(48, 92, 82), rgb(112, 148, 132), rgb(178, 138, 76)
GILT, NAVY, TEAL, SILT = rgb(185, 138, 62), rgb(44, 74, 134), rgb(42, 125, 133), rgb(84, 80, 66)
BONE, BONE_DARK, SKINNED = rgb(204, 198, 176), rgb(96, 100, 88), rgb(142, 150, 134)
TIMBER, IRON, ROPE, STONE = rgb(82, 58, 40), rgb(60, 56, 54), rgb(128, 114, 86), rgb(108, 114, 122)
GLOW = np.array((.22, .88, .66))
SWING = math.radians(28)                  # the headstock sits askew on the crown, its long end raked back

# ---------------------------------------------------------------- the bell's profile and its break

LIP, TOP = 4.60, 9.72
OUTER = ((4.60, 2.90), (4.70, 3.05), (4.92, 3.08), (5.18, 2.92), (5.50, 2.66), (5.90, 2.45), (6.50, 2.28), (7.30, 2.14),
         (8.00, 2.06), (8.60, 1.98), (8.95, 1.88), (9.25, 1.66), (9.50, 1.28), (9.66, .72), (9.72, 0.0))
THICK = ((4.60, .16), (4.75, .46), (5.05, .56), (5.50, .38), (6.20, .26), (9.00, .25), (9.72, .30))
WIRES = ((5.46, .075), (5.66, .055), (7.14, .065), (8.14, .065), (8.30, .045), (8.98, .060))
CRACK_AT, APEX = math.radians(-68), 8.20
BEAM_Z = 10.20


def radius(z):
    return float(np.interp(z, [p[0] for p in OUTER], [p[1] for p in OUTER]))


def wired(z):
    """The outer radius with the raised mouldings on it."""
    return radius(z) + sum(h * max(0, 1 - abs(z - w) / .085) for w, h in WIRES)


def surf(theta, z, lift=0.0):
    r = wired(z) + lift
    return Vector((r * math.cos(theta), r * math.sin(theta), z))


def jag(z, seed, amp):
    """A fracture's zigzag: straight runs between random corners."""
    rnd = np.random.default_rng(seed)
    zs = np.linspace(LIP, APEX, 13)
    a = rnd.uniform(-amp, amp, len(zs))
    a[-1] = 0
    return float(np.interp(z, zs, a))


def crack(z):
    """Angles of the two faces of the break at height z: the bell's edge and the leaf's edge."""
    if z >= APEX:
        return CRACK_AT, CRACK_AT
    u = (APEX - z) / (APEX - LIP)
    r = radius(z)
    mid = CRACK_AT + jag(z, 4, .34) / r
    gap = 2 * (.05 * min(1, u * 6) + .62 * u ** 1.25 + .70 * max(0, (5.45 - z) / .85) ** 1.2) / r
    return mid - gap / 2, mid + gap / 2


def leaf_far(z):
    """The leaf's other edge: a second fracture that has not opened."""
    u = max(0, (APEX - z) / (APEX - LIP))
    return crack(z)[1] + (2.75 * u ** .72 + jag(z, 9, .16) * min(1, u * 3)) / radius(z)


def heights():
    zs = [p[0] for p in OUTER] + [APEX]
    for w, _ in WIRES:
        zs += [w - .085, w, w + .085]
    zs = sorted(set(round(z, 3) for z in zs))
    out = [zs[0]]
    for z in zs[1:]:
        if z - out[-1] > .045:
            out.append(z)
    return out


def shell(zs, arc, cols):
    """A thick shell between two angles that change with height. arc(z) -> (from, to). Returns a closed mesh."""
    verts, seen, faces = [], {}, []

    def v(p):
        key = tuple(round(c, 4) for c in p)
        if key not in seen:
            seen[key] = len(verts)
            verts.append(key)
        return seen[key]

    def face(*ids):
        clean = [i for k, i in enumerate(ids) if i != ids[k - 1]]
        if len(set(clean)) == len(clean) and len(clean) > 2:
            faces.append(tuple(clean))

    def ring(z, inner):
        a, b = arc(z)
        r = wired(z) if not inner else max(radius(z) - np.interp(z, [p[0] for p in THICK], [p[1] for p in THICK]), 0)
        if z >= TOP - 1e-3:
            r, z2 = 0, z - (.30 if inner else 0)
        else:
            z2 = z - (.22 * max(0, (z - 9.2) / .5) if inner else 0)
        return [v((r * math.cos(a + (b - a) * i / cols), r * math.sin(a + (b - a) * i / cols), z2)) for i in range(cols + 1)]
    outer = [ring(z, False) for z in zs]
    inner = [ring(z, True) for z in zs]
    for k in range(len(zs) - 1):
        for i in range(cols):
            face(outer[k][i], outer[k][i + 1], outer[k + 1][i + 1], outer[k + 1][i])
            face(inner[k][i + 1], inner[k][i], inner[k + 1][i], inner[k + 1][i + 1])
        a, b = arc(zs[k])
        c, d = arc(zs[k + 1])
        if b - a < math.tau - 1e-6 or d - c < math.tau - 1e-6:
            face(inner[k][0], outer[k][0], outer[k + 1][0], inner[k + 1][0])
            face(outer[k][cols], inner[k][cols], inner[k + 1][cols], outer[k + 1][cols])
    for i in range(cols):
        face(outer[0][i + 1], outer[0][i], inner[0][i], inner[0][i + 1])
        if radius(zs[-1]) > .05:
            face(outer[-1][i], outer[-1][i + 1], inner[-1][i + 1], inner[-1][i])
    return verts, faces


def bell_shell():
    def arc(z):
        low, high = crack(z)
        if z >= APEX:
            return CRACK_AT, CRACK_AT + math.tau
        return leaf_far(z) + .012 / radius(z), low + math.tau
    return shell(heights(), arc, 23)


def leaf_shell():
    zs = [z for z in heights() if z <= APEX + 1e-3]

    def arc(z):
        a = crack(z)[1]
        return a, max(leaf_far(z), a + 1e-4)
    return shell(zs, arc, 8)


# ---------------------------------------------------------------- pieces of the bell

def torus(centre, major, minor, turn, seg=12, side=6):
    path = [(math.cos(math.tau * i / seg) * major, math.sin(math.tau * i / seg) * major, 0) for i in range(seg)]
    verts, faces = [], []
    for i, p in enumerate(path):
        out = Vector(p).normalized()
        for j in range(side):
            a = math.tau * j / side
            verts.append(tuple(Vector(p) + out * math.cos(a) * minor + Vector((0, 0, math.sin(a) * minor))))
    for i in range(seg):
        for j in range(side):
            a, b = i * side + j, i * side + (j + 1) % side
            c, d = (i + 1) % seg * side + (j + 1) % side, (i + 1) % seg * side + j
            faces.append((a, d, c, b))
    return turned((verts, faces), at(*centre, turn))


def square_loop(x, half, thick):
    """A forged iron strap round the beam at x."""
    pts = [(x, -half, BEAM_Z - half), (x, half, BEAM_Z - half), (x, half, BEAM_Z + half), (x, -half, BEAM_Z + half), (x, -half, BEAM_Z - half)]
    return join(*[K.loft([pts[i], pts[i + 1]], [K.rect(thick, .26, .03)] * 2, up=(1, 0, 0)) for i in range(4)])


def crest():
    """The chapel's mark, cast on the front: a low crescent over three waves."""
    centre, z0 = math.radians(-104), 6.55
    out = []

    def on(dx, dz, lift=.035):
        return surf(centre + dx / radius(z0 + dz), z0 + dz, lift)
    moon = [on(math.sin(a) * .34, .30 - math.cos(a) * .34) for a in np.linspace(-2.1, 2.1, 9)]
    widths = [.02, .08, .12, .15, .16, .15, .12, .08, .02]
    out.append(K.taper(moon, widths, K.circle(6, .55), up=(0, -1, 0), tip=False))
    for k, dz in enumerate((-.24, -.42)):
        pts = [on(x, dz + .055 * math.sin(x * 13)) for x in np.linspace(-.52 + k * .08, .52 - k * .08, 13)]
        out.append(K.taper(pts, [.03] + [.058] * 11 + [.03], K.circle(5, .7), up=(0, -1, 0), tip=False))
    return join(*out)


def beam():
    """The headstock of the chapel's frame, snapped off at both ends."""
    xs = (-2.05, -1.80, -.9, .2, 1.7, 3.25, 3.55)
    secs = [K.rect(.60, .60, .08) for _ in xs]
    secs[0] = [(a * .72, b * .80) for a, b in secs[0]]
    secs[-1] = [(a * .80, b * .66) for a, b in secs[-1]]
    out = [K.loft([(x, 0, BEAM_Z + .02 * math.sin(x * 3)) for x in xs], secs)]
    rnd = np.random.default_rng(6)
    for end, way, n in ((-1.98, -1, 5), (3.48, 1, 5)):
        for i in range(n):
            y, z, long = rnd.uniform(-.19, .19), rnd.uniform(-.19, .19), rnd.uniform(.14, .42) * (1.9 if i == 0 else 1)
            w = rnd.uniform(.12, .2)
            out.append(K.loft([(end, y, BEAM_Z + z), (end + way * long * .6, y * 1.05, BEAM_Z + z * 1.05), (end + way * long, y * 1.1, BEAM_Z + z * 1.2)],
                              [K.rect(w, w, w * .25), K.rect(w * .7, w * .55, w * .15), K.rect(w * .28, w * .1, w * .03)]))
    return join(*out)


def hangers():
    out = [square_loop(x, .345, .09) for x in (-.62, .62)]
    for sx in (1, -1):
        for sy in (1, -1):
            pts = [(sx * .62, sy * .36, BEAM_Z - .05), (sx * .74, sy * .60, 9.78), (sx * .95, sy * .86, 9.45), (sx * 1.18, sy * 1.10, 9.16)]
            out.append(K.iron_band(pts, .24, .09, 6))
            out.append(turned(lathe([(.09, 0), (.06, .06), (0, .08)], 6), at(sx * 1.17, sy * 1.11, 9.19, Euler((-sy * .7, sx * .7, 0)).to_matrix().to_4x4())))
    # the strap that gave way hangs bent from the broken end
    out.append(K.iron_band([(-1.55, -.33, BEAM_Z - .1), (-1.72, -.60, 9.6), (-1.95, -.75, 9.15), (-2.02, -.62, 8.75)], .2, .07, 8))
    return join(*out)


def trail_root():
    return (3.20 * math.cos(SWING), 3.20 * math.sin(SWING), BEAM_Z - .12)


def trail():
    """A lashing that gave way at the long end, and the weed that took hold of it, all swept back as if through water."""
    o = Vector(trail_root())
    path = lambda pts: [o + Vector(p) for p in pts]
    ropes = [K.rope(path([(0, 0, .1), (.05, .9, -.35), (-.15, 1.9, -1.35), (.05, 2.55, -2.9), (-.10, 3.3, -4.1), (.05, 4.2, -4.6)]), .10, 3, 4, 13, 3),
             K.rope(path([(-.1, -.1, 0), (-.30, .45, -1.1), (-.15, .85, -2.5), (-.45, 1.45, -3.6)]), .08, 2, 4, 9, 3),
             torus(tuple(o), .34, .11, Matrix.Rotation(SWING, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y"), 10, 5)]
    weeds = []
    for k, (pts, wide) in enumerate((([(0, .1, -.05), (.1, 1.1, -.55), (-.05, 1.95, -1.55), (.15, 2.85, -2.35), (.0, 3.35, -3.6)], .85),
                                     ([(-.1, .5, -.3), (-.25, .95, -1.45), (-.05, 1.25, -2.7), (-.3, 1.75, -3.75)], .65),
                                     ([(.0, -.1, -.3), (.15, .2, -1.3), (-.05, .15, -2.3), (.05, .55, -3.0)], .50))):
        line = [Vector(q) for q in curve(path(pts), 10)]
        grid = []
        for i, p in enumerate(line):
            t = i / (len(line) - 1)
            d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
            across = d.cross(Vector((1, 0, 0))).normalized()
            across = Matrix.Rotation(.9 * math.sin(t * 3.6 + k * 2), 3, d) @ across
            w = wide * (1 - .55 * t * t) * (.55 + .45 * min(1, t * 4))
            left, right = (.5 + .24 * math.sin(i * 1.45 + k + side) for side in (0, 2.2))      # each edge ragged on its own
            grid.append([tuple(p + across * w * u + Vector((.10 * math.sin(t * 7 + u * 3 + k), 0, 0))) for u in (-left, .05, right)])
        weeds.append(sheet(grid, .05))
    return join(*ropes), join(*weeds)


def chain(start, links, size=.23):
    out = []
    z = start[2]
    for i in range(links):
        turn = Matrix.Rotation(math.pi / 2, 4, "X") if i % 2 else Matrix.Rotation(math.pi / 2, 4, "Y")
        stretch = Matrix.Diagonal((1.45, 1, 1, 1)) if i % 2 == 0 else Matrix.Diagonal((1, 1.45, 1, 1))
        out.append(torus((start[0] + .02 * math.sin(i * 2.1), start[1], z), size, .058, turn @ stretch, 8, 4))
        z -= size * 1.85
    return join(*out)


def rope_line(points, r, steps=26, strands=3, turns=4):
    return K.rope(points, r, strands, turns, steps, 3)


def clapper():
    rod = lathe([(0, 4.55), (.16, 4.62), (.13, 6.2), (.11, 8.6), (.24, 8.85), (.20, 9.05), (0, 9.15)], 8)
    ball = lathe([(0, 3.55), (.20, 3.62), (.30, 3.78), (.22, 3.92), (.46, 4.08), (.60, 4.36), (.50, 4.66), (.20, 4.90), (0, 4.95)], 10)
    return rod, ball


def keeper_rope():
    """His bell rope, still knotted under the clapper, with the woollen grip his hands wore thin."""
    line = rope_line([(0, 0, 3.66), (.06, -.05, 3.1), (-.05, .02, 2.5), (.08, .10, 1.95)], .13, 18, 3, 3.0)
    knot = torus((0, 0, 3.64), .19, .10, Matrix.Rotation(.25, 4, "X"), 10, 5)
    grip = lathe([(0, 2.28), (.17, 2.36), (.24, 2.62), (.23, 3.02), (.15, 3.14), (0, 3.18)], 8)
    ends = [K.taper([(.08, .10, 1.98), (.08 + dx, .10 + dy, 1.70), (.08 + dx * 2.1, .10 + dy * 2.1, 1.30 + dz)], [.07, .05, 0], K.circle(4), tip=True)
            for dx, dy, dz in ((.10, -.02, 0), (-.11, .06, .14), (.02, .12, -.08), (-.03, -.10, .10))]
    return join(line, knot, *ends), turned(grip, at(.0, .02, -.05))


RAGS = ((-146, 58, 2.15), (-38, 50, 2.55), (26, 66, 1.65), (93, 62, 1.35), (159, 62, 1.70))
RAG_TOP, RAG_R = 5.18, 2.50


def rag_point(mid, span, u, v, bottom):
    """u across the panel 0..1, v down it 0..1."""
    a = math.radians(mid + span * (u - .5) * (1 - .10 * v))
    fold = .28 * math.sin(u * math.tau * 2.0 + mid + v * .9) * min(1, .2 + v * 1.3) + .10 * math.sin(u * math.tau + v * 3.4 + mid * 2) * v
    r = RAG_R - 1.00 * math.sin(v * 2.1) ** 1.4 + .55 * max(0, v - .55) + fold
    return (r * math.cos(a) + .30 * v * math.sin(v * 4.2 + mid), r * math.sin(a) + .9 * v * v + .18 * v * math.sin(v * 5 + u * 3), RAG_TOP + (bottom - RAG_TOP) * v)


def rag(i):
    mid, span, low = RAGS[i]
    rnd = np.random.default_rng(20 + i)
    cols, rows = 12, 8
    u = np.linspace(0, 1, cols)
    ends = low + .25 + .30 * np.sin(u * rnd.uniform(3, 5) + rnd.uniform(0, 6))
    tear, tail = rnd.uniform(.25, .75), rnd.uniform(.1, .9)
    ends += .85 * np.exp(-((u - tear) / .13) ** 2) - .55 * np.exp(-((u - tail) / .16) ** 2)
    ends += rnd.uniform(-.07, .07, cols)
    grid = [[rag_point(mid, span, u[k], v / (rows - 1), ends[k]) for k in range(cols)] for v in range(rows)]
    return sheet(grid, .07)


def rag_pivot(i):
    a = math.radians(RAGS[i][0])
    return (RAG_R * math.cos(a), RAG_R * math.sin(a), 5.05)


# ---------------------------------------------------------------- the hands (left one; the right is its mirror)

WRIST = (5.05, -.45, 7.25)
HAND = Matrix.Translation(WRIST) @ Euler((math.radians(-10), 0, math.radians(28)), "XYZ").to_matrix().to_4x4()
# name: knuckle, direction, length, thickness. Local: fingers down, the palm faces +y, the thumb towards -x
FINGERS = (("Thumb", (-.52, .06, -.62), (-.55, .22, -.80), 1.30, .205),
           ("Index", (-.50, .02, -1.55), (-.14, .02, -1.0), 1.72, .165),
           ("Middle", (-.15, .00, -1.64), (-.02, .02, -1.0), 1.94, .175),
           ("Ring", (.20, .01, -1.58), (.09, .02, -1.0), 1.80, .165),
           ("Little", (.52, .04, -1.42), (.22, .02, -1.0), 1.40, .140))


class Placed(Soft):
    """A field moved into place."""

    def __init__(self, field, matrix):
        self.field, self.mirror = field, False
        self.back = np.array(matrix.inverted())
        box = [matrix @ Vector((x, y, z)) for x in (field.low[0], field.high[0]) for y in (field.low[1], field.high[1]) for z in (field.low[2], field.high[2])]
        self.low, self.high = np.array([min(p[i] for p in box) for i in range(3)]), np.array([max(p[i] for p in box) for i in range(3)])

    def value(self, P):
        return self.field.value(P @ self.back[:3, :3].T + self.back[:3, 3])


def palm_field():
    s = Soft()
    for dx, dz, r in ((-.24, -.12, .24), (.02, -.08, .26), (.27, -.13, .23), (-.10, -.34, .22), (.18, -.36, .21)):
        s.ball((dx, .0, dz), (r * .80, r * .62, r * .80), .05)
    s.limb((-.17, 0, .50), (-.21, 0, -.04), .13, .22, .05, .9)      # radius
    s.limb((.22, 0, .50), (.23, 0, -.04), .11, .17, .05, .9)
    s.limb((0, 0, .50), (0, 0, .05), .05, .09, .04, cut=True)      # the gap between the arm bones        # ulna
    for name, knuckle, _, _, r in FINGERS[1:]:
        k = Vector(knuckle)
        base = Vector((k.x * .50, 0, -.34))
        s.limb(base, k, r * .80, r * .72, .06, .9)
        s.ball(k, (r * 1.42, r * 1.30, r * 1.35), .08)
        s.limb(base + Vector((0, .13, -.05)), k + Vector((0, .14, .10)), .045, .06, .06)          # tendon on the back
    thumb = Vector(FINGERS[0][1])
    s.limb((-.24, .02, -.20), thumb, .25, .22, .14, .85)
    s.ball(thumb, .27, .08)
    s.limb((-.38, .05, -.62), (-.46, .02, -1.42), .10, .09, .18)    # the web of skin to the index finger
    for a, b in ((0, 1), (1, 2), (2, 3)):
        ka, kb = Vector(FINGERS[a + 1][1]), Vector(FINGERS[b + 1][1])
        low = (ka + kb) / 2
        for y in (-.14, .14):
            s.limb(Vector((low.x * .60, y, -.58)), Vector((low.x, y * .8, low.z + .06)), .06, .115, .05, cut=True)
    return s


def finger_path(knuckle, way, long):
    """The three bones of a finger, each bent a little further towards the palm."""
    p, d = Vector(knuckle), Vector(way).normalized()
    towards = Vector((0, 1, 0))
    towards = (towards - d * towards.dot(d)).normalized()
    out, bend = [], 0.0
    for share, more in ((.46, 6), (.31, 24), (.23, 26)):
        bend += math.radians(more)
        way_ = d * math.cos(bend) + towards * math.sin(bend)
        out.append((p.copy(), way_, long * share))
        p = p + way_ * long * share
    return out, p, way_


def finger(knuckle, way, long, r):
    bones, tip, last = finger_path(knuckle, way, long)
    pts, ws = [], []
    taper = 1.0
    for i, (p, d, ln) in enumerate(bones):
        for t, w in ((0.0, 1.06), (.14, 1.16), (.30, .76), (.56, .66), (.80, .84), (.93, 1.14)):
            if i and t == 0:
                continue
            pts.append(p + d * ln * t)
            ws.append(r * w * taper)
        taper *= .86
    pts.append(tip)
    ws.append(r * .50)
    body = K.taper(pts, ws, K.circle(6, .88), up=(1, 0, 0), tip=False)
    under = last.cross(Vector((1, 0, 0)))
    if under.y < 0:
        under = -under
    nail = K.claw(tip - last * .06, r * 2.6, r * .62, tuple(last), tuple(under), .45)
    return body, nail


def cuff():
    """A keeper's cuff of slate, one side chipped."""
    prof = ((.44, .22), (.62, .20), (.74, .30), (.76, .50), (.72, .54), (.72, .92), (.78, .97), (.78, 1.14), (.66, 1.22), (.46, 1.22), (.44, .22))
    n = 12
    verts, faces = [], []
    for k, (r, z) in enumerate(prof[:-1]):
        for i in range(n):
            a = math.tau * (i + .5) / n
            chip = 1 - (.24 if i == 9 and z > .9 else .12 if i == 8 and z > 1.0 else 0)
            verts.append((math.cos(a) * r, math.sin(a) * r * .86, z - (.26 if i == 9 and z > .9 else 0) * (z > .9) * 1.0 if chip < 1 else z))
    m = len(prof) - 1
    for k in range(m):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            c, d = (k + 1) % m * n + (i + 1) % n, (k + 1) % m * n + i
            faces.append((a, b, c, d))
    return verts, faces


def cuff_band(z, r=.775):
    return K.iron_band([(math.cos(a) * r, math.sin(a) * r * .86, z) for a in np.linspace(0, math.tau, 15)], .13, .07, 9)


def wrist_cord():
    ring = [(math.cos(a) * .47, math.sin(a) * .40, .10 + .05 * math.sin(a * 2)) for a in np.linspace(0, math.tau, 11)]
    loop = rope_line(ring, .085, 20, 2, 6)
    tail = rope_line([(.28, .33, .10), (.42, .50, -.35), (.36, .52, -.95)], .07, 12, 2, 3)
    knot = torus((.28, .36, .06), .09, .06, Matrix.Rotation(1.2, 4, "X"), 8, 4)
    return join(loop, tail, knot)


# ---------------------------------------------------------------- the creature

def creature():
    c = Creature("DrownedToll", "drowned_toll", (0, 0, 6.0), (0, -3.0, 7.0))
    c.dense = {"Bell": 1.15, "BellLeaf": 1.2, "HandL": 1.25, "Clapper": .9}
    c.dense.update({f"Rag{i}": .75 for i in range(1, 6)})
    c.dense.update({f"{n}L": 1.1 for n, *_ in FINGERS})
    c.flinch = ["Bell"]
    # it is a giant: the meshes are the same, the game draws them this much bigger
    c.scale = 5.6
    for name, surface, colour in (("bronze", "bronze", BRONZE), ("gilt", "gold", GILT), ("iron", "iron", IRON), ("timber", "wood", TIMBER),
                                  ("rope", "cloth", ROPE), ("grip", "cloth", rgb(120, 46, 50)), ("rag", "cloth", rgb(36, 50, 74)), ("bone", "bone", BONE),
                                  ("weed", "leather", rgb(34, 52, 40)), ("flesh", "leather", SKINNED), ("claw", "horn", BONE_DARK), ("stone", "stone", STONE)):
        c.material(name, surface, colour)

    c.mesh("Bell", "bronze", bell_shell(), 40)
    c.mesh("Bell", "bronze", torus((0, 0, BEAM_Z - .02), .66, .21, Matrix.Rotation(SWING, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y"), 11, 6), 60)
    c.mesh("Bell", "bronze", lathe([(.95, 9.55), (.90, 9.74), (.55, 9.82), (.40, 9.95), (0, 10.0)], 14), 40)
    c.mesh("Bell", "gilt", crest(), 50)
    swing = Matrix.Rotation(SWING, 4, "Z")
    along = np.array(swing.to_3x3() @ Vector((1.0, 0, 0)))
    c.mesh("Bell", "timber", turned(beam(), swing), 34, .0, flow=lambda P: np.tile(along, (len(P), 1)))
    c.mesh("Bell", "iron", turned(hangers(), swing), 34)
    c.mesh("Bell", "iron", turned(join(square_loop(2.95, .34, .09)), swing), 34)
    c.mesh("Bell", "iron", turned(chain((2.45, -.30, 9.80), 6, .25), swing), 50)
    c.mesh("Bell", "iron", turned(torus((2.45, -.30, BEAM_Z - .06), .36, .065, Matrix.Rotation(math.pi / 2, 4, "Y"), 9, 4), swing), 50)
    ropes, weeds = trail()
    c.mesh("Trail", "rope", ropes, 60)
    c.mesh("Trail", "weed", weeds, 80)
    # the lashing the rags are tied to, inside the mouth
    hoop = [(math.cos(a) * 2.50, math.sin(a) * 2.50, 5.08 + .05 * math.sin(a * 7)) for a in np.linspace(0, math.tau, 25)]
    c.mesh("Bell", "rope", K.iron_band(hoop, .20, .18, 15), 50)

    c.mesh("BellLeaf", "bronze", leaf_shell(), 40)

    rod, ball = clapper()
    c.mesh("Clapper", "iron", rod, 40)
    c.mesh("Clapper", "bronze", ball, 45)
    line, grip = keeper_rope()
    c.mesh("Clapper", "rope", line, 60)
    c.mesh("Clapper", "grip", grip, 45)

    for i in range(5):
        c.mesh(f"Rag{i + 1}", "rag", rag(i), 88)

    c.soft("HandL", "flesh", Placed(palm_field(), HAND), 372, .045)
    c.mesh("HandL", "stone", turned(cuff(), HAND), 34, .035)
    for z, r in ((.40, .765), (1.08, .79)):
        c.mesh("HandL", "gilt", turned(cuff_band(z, r), HAND), 34)
    c.mesh("HandL", "rope", turned(wrist_cord(), HAND), 60)
    for name, knuckle, way, long, r in FINGERS:
        part = name + "L"
        body, nail = finger(knuckle, way, long, r)
        c.mesh(part, "bone", turned(body, HAND), 50)
        c.mesh(part, "claw", turned(nail, HAND), 40)

    c.joint("Bell", "HumanoidRootPart", "Bell", (0, 0, BEAM_Z))
    c.joint("BellLeaf", "Bell", "BellLeaf", surf((crack(APEX - .01)[1]), APEX, -.12))
    c.joint("Clapper", "Bell", "Clapper", (0, 0, 9.0))
    c.joint("Trail", "Bell", "Trail", trail_root())
    for i in range(5):
        c.joint(f"Rag{i + 1}", "Bell", f"Rag{i + 1}", rag_pivot(i))
    mirror = lambda p: (-p[0], p[1], p[2])
    for side, flip in (("L", lambda p: tuple(p)), ("R", mirror)):
        c.joint("Hand" + side, "HumanoidRootPart", "Hand" + side, flip(WRIST))
        for name, knuckle, *_ in FINGERS:
            c.joint(name + side, "Hand" + side, name + side, flip(HAND @ Vector(knuckle)))
    for name in ["Hand"] + [n for n, *_ in FINGERS]:
        c.mirrors[name + "R"] = name + "L"

    c.flow = flow
    c.paint = paint
    return c


def flow(P, part, mat):
    d = (0, 0, -1.0)
    out = np.tile(np.array(d, float), (len(P), 1))
    if part.startswith("Hand") or part[-1] == "L" and part != "Clapper":
        out = np.tile(np.array(HAND.to_3x3() @ Vector((0, 0, -1))), (len(P), 1))
    return out


# ---------------------------------------------------------------- what is cut into the bronze

def glyphs():
    """One made-up script: every sign is a few strokes between nine points."""
    rnd = np.random.default_rng(12)
    spots = [(x, y) for x in (-.5, 0, .5) for y in (-.5, 0, .5)]
    out = []
    for _ in range(40):
        strokes = []
        here = spots[rnd.integers(9)]
        for _ in range(rnd.integers(3, 6)):
            near = [p for p in spots if p != here and abs(p[0] - here[0]) + abs(p[1] - here[1]) <= 1.0]
            nxt = near[rnd.integers(len(near))]
            strokes.append((here, nxt))
            here = nxt if rnd.random() < .65 else spots[rnd.integers(9)]
        out.append(strokes)
    return out


def segment(u, v, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    t = np.clip(((u - ax) * (bx - ax) + (v - ay) * (by - ay)) / max((bx - ax) ** 2 + (by - ay) ** 2, 1e-9), 0, 1)
    return np.hypot(u - ax - t * (bx - ax), v - ay - t * (by - ay))


SIGNS = glyphs()
HAIRS = (((.0, 8.2), (-.16, 8.55), (.02, 8.80), (-.10, 9.15)), ((.0, 8.2), (.22, 8.42), (.30, 8.72)), ((-.05, 7.1), (-.42, 7.35), (-.55, 7.72)),
         ((.05, 6.2), (.40, 6.28), (.70, 6.05)), ((-.10, 5.7), (-.45, 5.55), (-.62, 5.20), (-.95, 5.05)))


def relief(theta, z):
    """Height of what is cast or cracked into the outer face, at theta and z. Returns height, sign mask, crack mask."""
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    s = theta * 2.1
    cell = math.tau * 2.1 / 26
    i = np.floor(s / cell).astype(int) % 26
    u = (s / cell - np.floor(s / cell) - .5) * cell / .32
    v = (z - 7.64) / .56
    far = np.full(len(z), 9.0)
    band = (np.abs(z - 7.64) < .40)
    for k in range(26):
        m = band & (i == k)
        if m.any():
            for a, b in SIGNS[k]:
                far[m] = np.minimum(far[m], segment(u[m] * .32, v[m] * .56, (a[0] * .30, a[1] * .50), (b[0] * .30, b[1] * .50)))
    sign = ramp(-far, -.050, -.022)
    h = .045 * sign
    # four framed panels, the upright ribs a temple bell carries
    q = np.abs(((theta - math.radians(-104)) + math.pi / 4) % (math.pi / 2) - math.pi / 4) * radius(6.4)
    inside = ramp(-np.abs(z - 6.40), -.66, -.60)
    ribs = ramp(-np.abs(np.abs(math.pi / 4 * radius(6.4) - q) - .10), -.05, -.02) * inside
    h = h + .040 * ribs
    for zz in (5.90, 6.98, 7.34, 7.95):
        h = h + .030 * ramp(-np.abs(z - zz), -.035, -.012)
    # hairline cracks off the break
    mid = np.vectorize(lambda zz: CRACK_AT + jag(min(zz, APEX), 4, .24) / radius(min(zz, APEX)))(np.clip(z, LIP, APEX)) if len(z) < 4000 else \
        np.interp(np.clip(z, LIP, APEX), np.linspace(LIP, APEX, 200), [CRACK_AT + jag(zz, 4, .24) / radius(zz) for zz in np.linspace(LIP, APEX, 200)])
    dx = (np.angle(np.exp(1j * (theta - mid)))) * np.interp(z, [p[0] for p in OUTER], [p[1] for p in OUTER])
    hair = np.full(len(z), 9.0)
    for line in HAIRS:
        for a, b in zip(line, line[1:]):
            hair = np.minimum(hair, segment(dx, z, a, b))
    split = ramp(-hair, -.038, -.010)
    h = h - .05 * split
    return h, sign, split


def paint(c):
    P, N = c.P, c.N
    x, y, z = c.x, c.y, c.z
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    n1 = c.noise(P, 1.1, 31, 3)
    n2 = c.noise(P, 4.0, 5, 3)

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    bronze = c.mat("bronze")
    bell = c.on("Bell", "BellLeaf") & bronze
    r = np.hypot(x, y)
    out_dot = (N[:, 0] * x + N[:, 1] * y) / np.maximum(r, 1e-6)
    ro = np.interp(z, [p[0] for p in OUTER], [p[1] for p in OUTER])
    outer = bell & (r > ro - .09) & (out_dot > -.2)
    inner = bell & (r < ro - .12) & (out_dot < .2)
    theta = np.arctan2(y, x)

    sign = np.zeros(len(P))
    split = np.zeros(len(P))
    idx = np.nonzero(outer)[0]
    if len(idx):
        t, zz = theta[idx], z[idx]
        e = .018
        h, sg, sp = relief(t, zz)
        turn = e / np.maximum(ro[idx], .5)
        dh_s = (relief(t + turn, zz)[0] - relief(t - turn, zz)[0]) / (2 * e)
        dh_z = (relief(t, zz + e)[0] - relief(t, zz - e)[0]) / (2 * e)
        sign[idx], split[idx] = sg, sp
        tangent = np.stack([-np.sin(t), np.cos(t), np.zeros(len(t))], 1)
        up = np.array((0, 0, 1.0)) - N[idx] * N[idx][:, 2:3]
        # pbr.maps builds the normal map from this very array, so bending it here is how the casting gets relief
        bent = N[idx] - (tangent * dh_s[:, None] + up * dh_z[:, None]) * .75
        c.N[idx] = bent / np.linalg.norm(bent, axis=1, keepdims=True)

    # green has crept out of every hollow and run down from the mouldings
    streak = c.noise(P * np.array((3.2, 3.2, .42)), 1.0, 8, 3)
    under = np.zeros(len(P))
    for w, _ in WIRES:
        under = np.maximum(under, ramp(z, w - 1.1, w - .1) * (z < w - .05))
    crust = ramp(c.noise(P, .7, 31, 4) + (n2 - .5) * .22 + .30 * (1 - c.ao) + .09 * under + .05 * (7.2 - z), .50, .72)
    runs = ramp(streak, .52, .72) * ramp(under, .05, .8)
    lay(PATINA, crust * .85, bronze)
    lay(PATINA_PALE, ramp(n2 + n1 * .5, .90, 1.05) * .6, bronze & (crust > .3))
    lay(PATINA_PALE, runs * .60, outer)
    lay(rgb(36, 30, 20), ramp(streak, .40, .28) * ramp(under, .1, .9) * .5, outer)
    green = np.clip(crust + runs, 0, 1) * bronze
    c.metal[bronze] = (.92 - .85 * green)[bronze]
    c.rough[bronze] = (.34 + .45 * green + (n2 - .5) * .2)[bronze]
    # where the clapper beat it and where hands have touched it, the metal is bare and warm
    crest_w = np.zeros(len(P))
    for w, _ in WIRES:
        crest_w = np.maximum(crest_w, ramp(-np.abs(z - w), -.06, -.02))
    worn = np.clip(crest_w * ramp(n1, .30, .55) + sign * .9 + ramp(-np.abs(z - 4.93), -.20, -.07) * ramp(n2, .40, .60), 0, 1) * outer
    lay(RUB, worn * .8)
    c.metal[worn > .4] = .95
    c.rough[worn > .4] = .30
    gild = outer & (np.abs(z - 8.14) < .07)
    lay(GILT, ramp(n2, .35, .6) * .85, gild)
    lay(rgb(22, 18, 12), split * .9, outer)
    # the broken faces are fresh and dull, lighter than the skin of the casting
    broke = bell & ~outer & ~inner & (z < APEX + .05)
    lay(rgb(196, 170, 120), (.55 + n2 * .5) * ramp(-np.abs(c.noise(P, 2.0, 61, 2) - .5), -.35, .0), broke)
    c.rough[broke] = .55
    lay(rgb(6, 16, 18), .92, inner)
    c.metal[inner] = .2
    c.rough[inner] = .75

    # the waterline it lay at, silt and weed stain
    low = bell & (z < 5.9)
    lay(SILT, ramp(n1 + (5.5 - z) * .5, .62, .9) * .7, low)
    lay(rgb(30, 52, 44), ramp(-np.abs(z - (5.95 + (n1 - .5) * .5)), -.10, -.02) * .6, outer)
    c.wet[bell] = (ramp(-z, -5.7, -5.0) * .9)[bell]
    c.wet[bronze & (ramp(streak, .60, .72) > .5)] = .55
    # barnacle crust low on the side it lay on
    spots = c.noise(P, 9.0, 77, 2)
    barn = ramp(c.noise(P, 5.0, 77, 2), .66, .78) * ramp(-z, -6.1, -5.3) * ramp(x, .3, 1.6) * outer
    lay(rgb(178, 180, 160), barn * .9)
    c.metal[barn > .4] = 0
    c.rough[barn > .4] = .9

    # the spirit's light, deep inside and along the break
    glow = np.zeros(len(P))
    warp = P * np.array((1.3, 1.3, .9)) + 1.6 * np.stack([n2, n1, n2 * 2], 1)
    wisp = ramp(c.noise(warp, 1.0, 53, 3), .46, .66)
    low = ramp(-z, -7.6, -5.0)
    mist = .07 + wisp * (.30 + .65 * low) + .25 * low ** 3
    eyes = np.zeros(len(P))
    for at_, high, size in ((math.radians(73), 6.22, .15), (math.radians(94), 6.10, .12)):
        d = np.hypot(np.angle(np.exp(1j * (theta - at_))) * radius(high), (z - high) * 1.5)
        mist = mist * (1 - .93 * ramp(-d, -size * 4.2, -size * 1.3))        # dark round each, so that it reads as far off
        eyes = np.maximum(eyes, ramp(-d, -size, -size * .35))
    glow[inner] = np.maximum(mist, eyes * .9)[inner]
    glow[broke] = (ramp(-z, -APEX, -6.4) * .35 + .62)[broke]
    c.glow[:] = GLOW * np.clip(glow * (.85 + .3 * n2), 0, 1.15)[:, None]
    soft = (eyes * inner)[:, None] ** 2
    c.glow[:] = c.glow * (1 - soft) + np.array((.55, 1.0, .82)) * soft
    bright = inner | broke
    a_ = np.clip(glow * .65, 0, 1) * bright
    c.colour[:] = c.colour * (1 - a_[:, None]) + np.asarray(rgb(96, 205, 170)) * a_[:, None]

    gilt = c.mat("gilt")
    lay(rgb(104, 80, 44), ramp(-c.ao, -.85, -.55) * .8 + ramp(n2, .60, .75) * .4, gilt)
    lay(PATINA, ramp(n1, .58, .72) * .7, gilt)
    iron = c.mat("iron")
    rust = ramp(n1 + (n2 - .5) * .8, .52, .68)
    lay(rgb(112, 66, 40), rust * .85, iron)
    c.metal[iron] = (.9 - .8 * rust)[iron]
    c.rough[iron] = (.40 + .4 * rust)[iron]
    wood = c.mat("timber")
    grain = c.noise(P * np.array((.5, 7.0, 7.0)), 1.0, 44, 2)
    lay(rgb(42, 30, 22), ramp(grain, .50, .68) * .8, wood)
    lay(rgb(142, 116, 84), ramp(np.abs(x), 1.95, 2.35) * ramp(grain, .35, .6) * .9, wood)          # fresh splinters
    lay(rgb(60, 92, 70), ramp(n1, .56, .70) * ramp(N[:, 2], .2, .9) * .7, wood)
    c.wet[wood] = .35

    rags = c.mat("rag")
    down = ramp(-z, -4.6, -1.8)
    lay(rgb(34, 74, 78), down * .7 + ramp(n1, .5, .7) * .2, rags)
    lay(rgb(18, 26, 36), ramp(c.noise(P * np.array((2.5, 2.5, .35)), 1.0, 19, 3), .50, .68) * .7, rags)
    lay(rgb(150, 160, 148), ramp(-z, -2.9, -1.6) * ramp(n2, .42, .62) * .8, rags)      # bleached, frayed ends
    weave = c.noise(P * np.array((14.0, 14.0, 3.0)), 1.0, 3, 1)
    c.colour[rags] *= (.86 + .28 * weave)[rags][:, None]
    # one gold thread hem survives, broken
    lay(GILT, ramp(-np.abs(z - (4.05 + .12 * np.sin(theta * 9))), -.09, -.04) * ramp(n2, .55, .62) * .6, rags)
    c.wet[rags] = (down * .75)[rags]

    for i, (mid, span, _) in enumerate(RAGS):
        m = c.on(f"Rag{i + 1}") & rags
        if m.any():
            u = np.angle(np.exp(1j * (theta - math.radians(mid)))) / math.radians(span) + .5
            v = np.clip((RAG_TOP - z) / 3.2, 0, 1)
            ridge = np.sin(u * math.tau * 2.0 + mid + v * .9)
            c.colour[m] *= (1 + .34 * ridge * np.clip(.2 + v * 1.3, 0, 1))[m][:, None]

    weed = c.mat("weed")
    lay(rgb(70, 86, 46), ramp(n2, .45, .70) * .7, weed)
    lay(rgb(14, 24, 20), ramp(c.noise(P * np.array((6.0, 2.0, 2.0)), 1.0, 67, 2), .50, .70) * .7, weed)
    c.wet[weed] = .8

    cord = c.mat("rope")
    lay(rgb(70, 82, 62), ramp(n1, .48, .68) * .7, cord)
    c.wet[cord] = .3
    grip = c.mat("grip")
    lay(rgb(206, 190, 150), (np.sin(z * 17 + theta) > .55) * .8, grip)

    bone = c.mat("bone", "flesh", "claw")
    lay(BONE_DARK, ramp(.82 - c.ao, 0, .4) * .9, bone)
    lay(rgb(74, 108, 92), ramp(n1 + (n2 - .5) * .5, .50, .72) * .65, bone)
    lay(rgb(226, 222, 204), ramp(c.height, .002, .010) * .25, c.mat("bone"))
    lay(rgb(58, 62, 52), ramp(c.noise(P, 6.0, 91, 3), .60, .70) * .5, bone)
    lay(rgb(34, 36, 32), np.ones(len(P)) * .35, c.mat("claw"))
    c.wet[bone] = (ramp(n1, .42, .7) * .7)[bone]

    stone = c.mat("stone")
    lay(rgb(66, 72, 82), ramp(n1, .45, .65) * .7, stone)
    lay(rgb(150, 156, 156), ramp(n2, .62, .78) * .5, stone)
    lay(rgb(60, 92, 76), ramp(n1 + N[:, 2] * .2, .66, .82) * .7, stone)


# ---------------------------------------------------------------- poses, for toll_stage.py
# joint -> (turn x, y, z in degrees about its pivot, then moved x, y, z). Blender axes: x+ sends what hangs below to the back.
# hands: (wrist x, y, z), (turn x, y, z) from fingers down. "curl": degrees per finger, towards the palm.
CURL = dict(Thumb=1, Index=1, Middle=1, Ring=1, Little=1)


def curls(t, i, m, r, l):
    return dict(Thumb=t, Index=i, Middle=m, Ring=r, Little=l)


REST_L = (WRIST, (-10, 0, 28))
REST_R = ((-WRIST[0], WRIST[1], WRIST[2]), (-10, 0, -28))
POSES = {
    "standing": {},
    "swing of the bell": dict(Bell=(34, 6, 0, 0, .3, .2), Clapper=(-26, 0, 0), BellLeaf=(3, -3, 0),
                              HandL=((5.6, -1.2, 8.4), (-28, -24, 30)), HandR=((-5.6, -1.2, 8.4), (-28, 24, -30)),
                              curlL=curls(-8, -10, -6, -2, 4), curlR=curls(-8, -10, -6, -2, 4), Rags=30),
    "hand slam": dict(Bell=(-15, -9, 0, -.4, -.3, -.3), Clapper=(12, 8, 0), HandL=((3.1, -3.4, .72), (-90, 0, 8)),
                      HandR=((-5.6, .4, 10.2), (-48, 30, -22)), curlL=curls(-14, -14, -12, -12, -14), curlR=curls(30, 40, 44, 40, 34), Rags=-14),
    "hand grab": dict(Bell=(-10, 8, -14, .5, .2, 0), Clapper=(8, -6, 0), HandL=((5.6, .9, 8.0), (10, -18, 30)),
                      HandR=((-1.5, -4.9, 5.0), (-72, 0, -20)), curlL=curls(0, -6, -4, 0, 6), curlR=curls(40, 46, 58, 66, 70), Rags=-10),
    "ring": dict(Bell=(-30, -7, 0, 0, -.2, .35), Clapper=(36, 0, 0), BellLeaf=(5, -7, 0),
                 HandL=((5.9, -.5, 6.6), (-8, -62, 20)), HandR=((-5.9, -.5, 6.6), (-8, 62, -20)),
                 curlL=curls(-20, -20, -16, -14, -18), curlR=curls(-20, -20, -16, -14, -18), Rags=-34),
    "split open": dict(Bell=(12, -13, -10, -.2, 0, .6), Clapper=(-20, 16, 0), BellLeaf=("out", 68),
                       HandL=((6.4, -.6, 7.9), (-44, -46, 46)), HandR=((-5.7, -1.4, 8.9), (-40, 40, -46)),
                       curlL=curls(34, 28, 36, 44, 50), curlR=curls(34, 28, 36, 44, 50), Rags=18),
    "beaten": dict(Bell=(-17, 20, 0, .2, .4, -3.0), Clapper=(10, -20, 0), BellLeaf=("out", 12),
                   HandL=((4.9, -1.9, .80), (-90, 0, 34)), HandR=((-4.5, -1.2, 2.5), (-30, -8, -40)),
                   curlL=curls(14, 26, 34, 40, 44), curlR=curls(22, 30, 36, 40, 42), Rags="floor"),
    "dead": dict(Bell=(-97, 0, 66, .6, .6, "floor"), Clapper=(-8, 0, 0), BellLeaf=("lies", (-.6, -5.0, 0), (-88, 0, 64)),
                 HandL=((5.6, -1.6, .72), (-90, 8, 52)), HandR=((-4.6, -3.2, .80), (90, 0, -150)),
                 curlL=curls(4, 6, 20, 30, 12), curlR=curls(-8, -6, -22, -30, -34), Rags="floor", dim=True),
}

CLOSE = (("bell front", (0, 0, 7.6), 6, 6, 7.4), ("the break", (1.0, -2.0, 6.4), 34, 8, 5.2), ("beam and crown", (0, 0, 9.8), 28, 20, 5.8),
         ("left hand", (5.0, -.4, 6.0), 4, 8, 4.8), ("hand from the side", (5.0, -.4, 6.0), 74, 6, 4.8), ("rags and clapper", (0, -.5, 3.4), 16, 6, 6.4))

