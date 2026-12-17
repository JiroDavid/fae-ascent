"""Forge Mountains heightmap and terrain-rule preview (plan stage, nothing goes into Studio from here).

Run: python3 forge_heightmap.py   ->  forge/forge_preview.png and forge/*.png
Local frame: x, z world-aligned around the island centre. Inland axis A points away from Aster, B is sideways.
Sea level is 0. Heights in studs. Rules: see the vault note 'Anime Fighter - Forge Mountains Mood Board'.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
OUT = HERE / "forge"
OUT.mkdir(exist_ok=True)
BOLD = "/mnt/c/Windows/Fonts/segoeuib.ttf"
FONT = "/mnt/c/Windows/Fonts/segoeui.ttf"

CELL = 4
HALF = 1120
N = HALF * 2 // CELL
R = 760
CENTRE = (2060, -3900)
ASTER = (-190, 0)
ux, uz = ASTER[0] - CENTRE[0], ASTER[1] - CENTRE[1]
ul = math.hypot(ux, uz)
ux, uz = ux / ul, uz / ul
DOCK_ANGLE = math.atan2(uz, ux)

MOD = 2147483647


def lat(xi, zi):
    h = (xi * 73856093 + zi * 19349663 + 1013904223) % MOD
    for _ in range(3):
        h = (h * 48271) % MOD
    return h / MOD


def sm(a, b, v):
    t = min(1.0, max(0.0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def vnoise(x, z):
    xi, zi = math.floor(x), math.floor(z)
    fx, fz = x - xi, z - zi
    fx, fz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
    a, b, c, d = lat(xi, zi), lat(xi + 1, zi), lat(xi, zi + 1), lat(xi + 1, zi + 1)
    return (lerp(lerp(a, b, fx), lerp(c, d, fx), fz) - 0.5) * 2


def fbm(x, z, scale, seed, octaves=4):
    s, amp, f = 0.0, 1.0, 1 / scale
    for i in range(octaves):
        s += vnoise(x * f + seed * 17.3 + i * 31.7, z * f + seed * 9.1 - i * 12.9) * amp
        amp *= 0.5
        f *= 2.05
    return s


def ridged(x, z, scale, seed, octaves=4):
    s, amp, f = 0.0, 1.0, 1 / scale
    for i in range(octaves):
        s += (1 - abs(vnoise(x * f + seed * 17.3 + i * 31.7, z * f + seed * 9.1 - i * 12.9))) * amp
        amp *= 0.5
        f *= 2.05
    return s / 1.9


def seg(px, pz, pts):
    best, along, total, run = 1e9, 0.0, 0.0, 0.0
    for i in range(len(pts) - 1):
        total += math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
    for i in range(len(pts) - 1):
        ax, az = pts[i]
        bx, bz = pts[i + 1]
        vx, vz = bx - ax, bz - az
        ln = math.hypot(vx, vz)
        t = min(1.0, max(0.0, ((px - ax) * vx + (pz - az) * vz) / (ln * ln)))
        d = math.hypot(px - ax - vx * t, pz - az - vz * t)
        if d < best:
            best, along = d, (run + ln * t) / total
        run += ln
    return best, along


def to_xz(A, B):
    """island-local (A inland, B sideways), in units of R, to world-aligned local x, z."""
    a, b = A * R, B * R
    x = -ux * a + (-uz) * b
    z = -uz * a + ux * b
    return x, z


def from_xz(x, z):
    a = -(x * ux + z * uz)
    b = -x * uz + z * ux
    return a / R, b / R


def line(*pts):
    return [to_xz(A, B) for A, B in pts]


LAVA_FLOWS = [
    # thin spill out of the back of the mountain, down the far flank into the sea
    line((0.62, 0.30), (0.40, 0.66), (0.10, 0.90), (-0.25, 1.06), (-0.60, 1.20)),
    # thin spill from the second crater down the opposite flank
    line((0.62, -0.52), (0.34, -0.78), (0.02, -0.98), (-0.35, -1.12)),
]
CAVERN_POOL = (0.40, 0.10, 30)
ROAD = line((-0.46, 0.04), (-0.40, 0.30), (-0.30, -0.28), (-0.20, 0.30), (-0.10, -0.22), (-0.05, 0.0), (0.06, 0.0))
CRATERS = [(0.74, 0.34, 58), (0.62, -0.52, 50)]
CAVERN = (0.34, 0.0, 0.27, 0.25)

# sea stacks: ring outside the coast, leaving the docking channel open
STACKS = []
_r = random.Random(5)
for _ in range(70):
    ang = _r.random() * math.tau
    gap = abs(math.atan2(math.sin(ang - DOCK_ANGLE), math.cos(ang - DOCK_ANGLE)))
    if gap < 0.42:
        continue
    dist = R * _r.uniform(1.05, 1.34)
    STACKS.append((math.cos(ang) * dist, math.sin(ang) * dist, _r.uniform(12, 32), _r.uniform(24, 70)))


def sample(x, z):
    """returns ground height, roof bottom (None = no roof), material id, lava flag, dist info"""
    A, B = from_xz(x, z)
    r = math.hypot(x, z)
    ang = math.atan2(z, x)
    gap = abs(math.atan2(math.sin(ang - DOCK_ANGLE), math.cos(ang - DOCK_ANGLE)))
    edge = R * (1 + fbm(math.cos(ang) * 100, math.sin(ang) * 100, 62, 3) * 0.2) - 70 * math.exp(-(gap / 0.2) ** 2)
    inl = edge - r + fbm(x, z, 140, 9, 3) * 30

    top = 38 + fbm(x, z, 300, 2, 3) * 16
    if inl < 0:
        h = max(-70, -3 + inl * 0.22)
    else:
        h = lerp(-3, top + 10, sm(4, 56, inl))
        h += abs(fbm(x, z, 22, 5, 2)) * 10 * (1 - sm(15, 90, inl))

    # landing, forge quarter: terraced flats
    rl = math.hypot((A + 0.70) / 0.31, B / 0.50) / (1 + fbm(x, z, 70, 14, 3) * 0.55 + fbm(x, z, 190, 41, 2) * 0.3)
    w1 = (1 - sm(0.82, 1.0, rl)) * sm(10, 70, inl)
    steps = 6
    t1 = 8 + sm(-0.92, -0.46, A) * 26 + fbm(x, z, 40, 16, 2) * 2
    t1 = math.floor(t1 / steps) * steps + sm(0, 1, (t1 / steps) % 1) * steps
    h = lerp(h, t1, w1)
    # quay at the dock
    qn = math.hypot((A + 0.97) / 0.13, B / 0.15) / (1 + fbm(x, z, 30, 17, 2) * 0.25)
    q = (1 - sm(0.7, 1.0, qn)) * sm(0, 25, inl)
    h = lerp(h, 6.0, q)

    # climb: switchback terraces up to the cavern mouth
    w2 = sm(-0.52, -0.44, A) * (1 - sm(0.00, 0.08, A)) * (1 - sm(0.24, 0.50, abs(B)))
    t2 = lerp(34, 150, sm(-0.48, 0.02, A))
    h = lerp(h, t2, w2)
    rd, ralong = seg(x, z, ROAD)
    if rd < 26 and w2 > 0.05:
        road_h = lerp(34, 150, ralong)
        h = lerp(h, road_h, 1 - sm(14, 30, rd))
        road = 1 - sm(14, 20, rd)
    else:
        road = 0.0

    # mountain mass
    d = math.hypot(A - 0.34, B * 1.05)
    cone = 430 * max(0.0, 1 - d / 0.82) ** 1.1
    cone += ridged(x, z, 150, 6, 3) * 70 * sm(0.18, 0.5, d) * (1 - sm(0.6, 0.85, d))
    cone *= sm(-0.5, -0.05, A)
    ground = cone if (cone > 0 and cone > h) else h
    road_h = lerp(34, 150, min(1.0, ralong))
    if -0.17 < A < -0.02:
        val = (1 - sm(0.07, 0.16, abs(B))) * sm(-0.17, -0.11, A)
        ground = lerp(ground, lerp(130, 150, sm(-0.12, 0.06, A)), val)
    if A < -0.02 and rd < 44:
        ground = lerp(ground, road_h, 1 - sm(14, 44, rd))

    # cavern city: flat floor in the basin, rock roof above
    ca, cb, ra, rb = CAVERN
    wob = 1 + fbm(x, z, 38, 21, 3) * 0.16 + fbm(x, z, 120, 22, 2) * 0.10
    rn = math.hypot((A - ca) / ra, (B - cb) / rb) / wob
    roof = None
    mountain_top = ground
    if rn < 1.0:
        floor = 150 + sm(0.0, 1, rn) * 8
        floor = math.floor(floor / 10) * 10 + sm(0, 1, (floor / 10) % 1) * 10
        if rn < 1.0:
            ground = lerp(ground, floor, 1 - sm(0.93, 1.0, rn))
            ring = sm(0.55, 0.95, rn)
            tier = math.floor(ring * 5) / 5 * 46 + sm(0, 1, (ring * 5) % 1) * 9
            ground += tier * (1 - sm(0.94, 1.0, rn))
            rb_ = ground + 52 + 60 * math.sqrt(max(0.0, 1 - rn * rn))
        if mountain_top - rb_ >= 24 and rn > 0.52 + fbm(x, z, 60, 23, 2) * 0.07 + fbm(x, z, 26, 24, 2) * 0.06:
            roof = rb_

    if rn < 2.2:
        rbn = ground + 52 + 60 * math.sqrt(max(0.0, 1 - rn * rn)) if rn < 1.0 else ground + 52
        mountain_top = min(mountain_top, lerp(rbn + 30, mountain_top, sm(0.5, 2.2, rn)))
        if rn >= 1.0:
            ground = min(ground, mountain_top)

    tw = abs(B) / (1 + fbm(x, z, 16, 25, 3) * 0.3)
    if -0.02 < A < 0.10 and tw < 0.06:
        cut = 1 - sm(0.035, 0.06, tw)
        ground = lerp(ground, 150.0, cut)
        arch = 150 + 36 + 28 * math.sqrt(max(0.0, 1 - (tw / 0.06) ** 2)) + fbm(x, z, 14, 27, 3) * 12
        if mountain_top - arch >= 24 and cut > 0.5:
            roof = arch

    # lava channels
    lava = False
    for i, flow in enumerate(LAVA_FLOWS):
        dd, along = seg(x + fbm(x, z, 90, i + 1, 2) * 30, z + fbm(x, z, 90, i + 5, 2) * 30, flow)
        width = 5 + along * 9
        if dd < width * 2:
            ground -= (1 - sm(width * 0.4, width * 2, dd)) * 9
            if dd < width and ground > -1:
                lava = True

    pa, pb, pr = CAVERN_POOL
    px_, pz_ = to_xz(pa, pb)
    pd_ = math.hypot(x - px_, z - pz_)
    if pd_ < pr * 1.5 and rn < 0.75:
        ground -= (1 - sm(pr * 0.5, pr * 1.5, pd_)) * 8
        if pd_ < pr:
            lava = True

    # volcanic craters
    crater = 0.0
    for cA, cB, cr in CRATERS:
        cx, cz = to_xz(cA, cB)
        cd = math.hypot(x - cx, z - cz)
        if cd < cr * 1.6:
            rim = sm(cr * 1.6, cr * 1.0, cd)
            bowl = 1 - sm(cr * 0.2, cr * 1.0, cd)
            ground += rim * 6 - bowl * 38
            crater = max(crater, 1 - sm(cr * 0.7, cr * 1.2, cd))
            if cd < cr * 0.55:
                lava = True

    # sea stacks
    for sx, sz, sr, sh in STACKS:
        sd = math.hypot(x - sx, z - sz)
        if sd < sr * 2:
            wob = 1 + fbm(x, z, 18, 12, 2) * 0.25
            hh = sh * max(0.0, 1 - sd / (sr * wob)) ** 0.6 - 3
            if hh > ground:
                ground = hh

    return ground, roof, lava, crater, A, B, inl, road, mountain_top


def build():
    H = [[0.0] * N for _ in range(N)]
    ROOF = [[None] * N for _ in range(N)]
    LAVA = [[False] * N for _ in range(N)]
    CRAT = [[0.0] * N for _ in range(N)]
    AB = [[(0, 0)] * N for _ in range(N)]
    INL = [[0.0] * N for _ in range(N)]
    RD = [[0.0] * N for _ in range(N)]
    for j in range(N):
        z = -HALF + (j + 0.5) * CELL
        for i in range(N):
            x = -HALF + (i + 0.5) * CELL
            g, rf, lv, cr, A, B, inl, rd, _top = sample(x, z)
            H[j][i], ROOF[j][i], LAVA[j][i], CRAT[j][i], AB[j][i], INL[j][i], RD[j][i] = g, rf, lv, cr, (A, B), inl, rd
    return H, ROOF, LAVA, CRAT, AB, INL, RD


def material(h, slope, lava, crater, A, B, inl, roof, road=0.0):
    if h < 0.5 and inl < 0:
        return "water"
    if crater > 0.3 or (lava and h > -1):
        return "lava"
    if A < -0.82 and abs(B) < 0.16 and 3 < h < 10:
        return "quay"
    if road > 0.5 and slope < 0.7:
        return "cobble"
    landing = math.hypot((A + 0.70) / 0.34, B / 0.52) / (1 + fbm(A * 760, B * 760, 70, 14, 3) * 0.45 + fbm(A * 760, B * 760, 190, 41, 2) * 0.25) < 1.0
    if landing and slope < 0.6:
        return "cobble"
    if slope > 1.0:
        return "rock"
    if slope < 0.28 and (landing or roof is not None or (A > 0.0 and h > 140)):
        return "cobble" if landing else "slate"
    return "basalt"


COL = {
    "water": (18, 44, 82), "lava": (255, 108, 28), "quay": (36, 30, 34), "cobble": (112, 78, 64),
    "slate": (86, 80, 110), "rock": (92, 90, 86), "basalt": (48, 40, 44),
}


def render(H, ROOF, LAVA, CRAT, AB, INL, RD):
    slope = [[0.0] * N for _ in range(N)]
    for j in range(1, N - 1):
        for i in range(1, N - 1):
            gx = (H[j][i + 1] - H[j][i - 1]) / (2 * CELL)
            gz = (H[j + 1][i] - H[j - 1][i]) / (2 * CELL)
            slope[j][i] = math.hypot(gx, gz)
    img_relief = Image.new("RGB", (N, N))
    img_slope = Image.new("L", (N, N))
    img_height = Image.new("L", (N, N))
    img_roof = Image.new("L", (N, N))
    mats = [[None] * N for _ in range(N)]
    pr, ps, ph, pf = img_relief.load(), img_slope.load(), img_height.load(), img_roof.load()
    lx, lz = -0.55, -0.6
    for j in range(1, N - 1):
        for i in range(1, N - 1):
            m = material(H[j][i], slope[j][i], LAVA[j][i], CRAT[j][i], AB[j][i][0], AB[j][i][1], INL[j][i], ROOF[j][i], RD[j][i])
            mats[j][i] = m
            gx = (H[j][i + 1] - H[j][i - 1]) / (2 * CELL)
            gz = (H[j + 1][i] - H[j - 1][i]) / (2 * CELL)
            shade = max(0.25, min(1.45, 0.9 + (-gx * lx - gz * lz) * 0.9))
            base = COL[m]
            if m == "water":
                depth = max(0.0, min(1.0, -H[j][i] / 40))
                col = tuple(int(c * (1 - depth * 0.5)) for c in base)
            elif m == "lava":
                col = base
            else:
                col = tuple(min(255, int(c * shade)) for c in base)
            if ROOF[j][i] is not None and m != "water":
                col = tuple(int(c * 0.55 + (30, 20, 50)[k]) for k, c in enumerate(col))
            pr[i, j] = col
            ps[i, j] = int(min(1.0, slope[j][i] / 1.4) * 255)
            ph[i, j] = int(max(0, min(1.0, (H[j][i] + 10) / 440)) * 255)
            pf[i, j] = 0 if ROOF[j][i] is None else int(min(1.0, ROOF[j][i] / 340) * 255)
    return img_relief, img_slope, img_height, img_roof, mats


def label(d, xy, text, size=18, fill=(255, 235, 200)):
    f = ImageFont.truetype(BOLD, size)
    d.text((xy[0] + 1, xy[1] + 1), text, font=f, fill=(0, 0, 0))
    d.text(xy, text, font=f, fill=fill)


def px(x, z):
    return ((x + HALF) / CELL, (z + HALF) / CELL)


def export_luau():
    def pts(p):
        return "{ " + ", ".join(f"{{ {x:.3f}, {z:.3f} }}" for x, z in p) + " }"
    px_, pz_ = to_xz(CAVERN_POOL[0], CAVERN_POOL[1])
    cr = ", ".join(f"{{ {to_xz(a, b)[0]:.3f}, {to_xz(a, b)[1]:.3f}, {r} }}" for a, b, r in CRATERS)
    st = ", ".join(f"{{ {x:.3f}, {z:.3f}, {r:.3f}, {h:.3f} }}" for x, z, r, h in STACKS)
    src = f'''--!strict
-- generated by art/plan/forge_heightmap.py (export_luau): constants of the Forge Mountains plan. Do not edit by hand.
return {{
	UX = {ux:.12f},
	UZ = {uz:.12f},
	DockAngle = {DOCK_ANGLE:.12f},
	Road = {pts(ROAD)},
	LavaFlows = {{ {pts(LAVA_FLOWS[0])}, {pts(LAVA_FLOWS[1])} }},
	Pool = {{ {px_:.3f}, {pz_:.3f}, {CAVERN_POOL[2]} }},
	Craters = {{ {cr} }},
	Stacks = {{ {st} }},
}}
'''
    (HERE.parent.parent / "src" / "server" / "Map" / "ForgeData.luau").write_text(src, newline="\n") if False else open(HERE.parent.parent / "src" / "server" / "Map" / "ForgeData.luau", "w", newline="\n").write(src)


def main():
    export_luau()
    for tx, tz in ((0, 0), (500, -300), (-300, 200), (-250, 380), (330, 90), (-600, -50), (120, 410)):
        g, rf, lv, cr, A, B, inl, rd, tp = sample(tx, tz)
        print("TEST", tx, tz, round(g, 3), None if rf is None else round(rf, 3), lv, round(cr, 4), round(inl, 3), round(tp, 3))
    H, ROOF, LAVA, CRAT, AB, INL, RD = build()
    relief, slope, height, roof, mats = render(H, ROOF, LAVA, CRAT, AB, INL, RD)
    relief.save(OUT / "forge_relief.png")
    slope.save(OUT / "forge_slope_mask.png")
    height.save(OUT / "forge_height_mask.png")
    roof.save(OUT / "forge_roof_mask.png")

    big = relief.resize((N * 2, N * 2), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    zones = [
        ("1 APPROACH  (sea stacks, magma into the sea)", to_xz(-1.22, 0.0), (120, 200, 255)),
        ("2 LANDING  forge quarter", to_xz(-0.70, 0.0), (255, 220, 160)),
        ("3 CLIMB  terraces + bridges", to_xz(-0.22, 0.0), (255, 220, 160)),
        ("4 CAVERN CITY bowl (buildings on tiers)", to_xz(0.34, 0.14), (210, 170, 255)),
        ("cave mouth", to_xz(0.03, 0.0), (255, 255, 255)),
        ("crater", to_xz(0.74, 0.34), (255, 150, 120)),
        ("crater", to_xz(0.62, -0.52), (255, 150, 120)),
        ("quay / docks", to_xz(-1.02, 0.0), (255, 255, 255)),
        ("thin magma spill", to_xz(0.10, 0.90), (255, 180, 90)),
        ("thin magma spill", to_xz(0.02, -0.98), (255, 180, 90)),
        ("lava pool", to_xz(0.40, 0.10), (255, 180, 90)),
        ("open sky vent", to_xz(0.34, 0.0), (255, 255, 255)),
    ]
    for text, (x, z), colr in zones:
        p = px(x, z)
        d.ellipse((p[0] * 2 - 4, p[1] * 2 - 4, p[0] * 2 + 4, p[1] * 2 + 4), fill=colr)
        label(d, (p[0] * 2 + 8, p[1] * 2 - 10), text, 16, colr)
    ax, az = px(*(ux * -HALF * 0.9, uz * -HALF * 0.9))
    # arrow towards Aster
    p0 = px(ux * 820, uz * 820)
    p1 = px(ux * 1060, uz * 1060)
    d.line((p0[0] * 2, p0[1] * 2, p1[0] * 2, p1[1] * 2), fill=(255, 255, 255), width=3)
    label(d, (p1[0] * 2 - 60, p1[1] * 2 - 30), "to ASTER", 18, (255, 255, 255))
    label(d, (14, 10), "FORGE MOUNTAINS  heightmap plan  (island ~half of Aster)", 24)
    big.save(OUT / "forge_labeled.png")

    # profile along the inland axis
    prof = Image.new("RGB", (N * 2, 330), (20, 18, 24))
    pd = ImageDraw.Draw(prof)
    pts = []
    pts_roof = []
    for k in range(N * 2):
        A = -1.45 + (k / (N * 2)) * 2.75
        x, z = to_xz(A, 0.0)
        g, rf = sample(x, z)[:2]
        pts.append((k, 300 - max(-10, g) * 0.8))
        if rf is not None:
            pts_roof.append((k, 300 - rf * 0.8))
    pd.line(pts, fill=(255, 150, 70), width=3)
    pd.line(pts_roof, fill=(150, 150, 220), width=2)
    pd.line((0, 300, N * 2, 300), fill=(60, 120, 200), width=1)
    label(pd, (10, 8), "Cross-section from the dock (left, toward Aster) through the climb and into the mountain (right)", 18)
    label(pd, (10, 30), "orange = ground, lilac = cavern roof underside, blue line = sea level", 15, (200, 200, 210))
    prof.save(OUT / "forge_profile.png")

    sheet = Image.new("RGB", (N * 2, N * 2 + 330 + N // 2 + 20), (14, 12, 16))
    sheet.paste(big, (0, 0))
    sheet.paste(prof, (0, N * 2 + 10))
    s1 = Image.merge("RGB", [slope] * 3).resize((N // 2 * 1, N // 2))
    s2 = Image.merge("RGB", [height] * 3).resize((N // 2, N // 2))
    s3 = Image.merge("RGB", [roof] * 3).resize((N // 2, N // 2))
    sheet.paste(s1, (0, N * 2 + 340))
    sheet.paste(s2, (N // 2 + 10, N * 2 + 340))
    sheet.paste(s3, (N + 20, N * 2 + 340))
    sd = ImageDraw.Draw(sheet)
    label(sd, (6, N * 2 + 342), "slope mask", 14)
    label(sd, (N // 2 + 16, N * 2 + 342), "height mask", 14)
    label(sd, (N + 26, N * 2 + 342), "roof (cavern) mask", 14)
    sheet.save(OUT / "forge_preview.png")

    counts = {}
    for row in mats:
        for m in row:
            counts[m] = counts.get(m, 0) + 1
    land = N * N - counts.get("water", 0)
    print("island land area (studs^2):", land * CELL * CELL, "peak height:", round(max(max(r) for r in H)))
    print({k: round(v / N / N * 100, 1) for k, v in counts.items()})


if __name__ == "__main__":
    main()
