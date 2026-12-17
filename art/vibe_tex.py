import bpy, os, math, random
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "tex")
N = 512

def save(name, a):
    img = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True)
    img.pixels = a[::-1].astype(np.float32).ravel()
    img.filepath_raw = os.path.join(OUT, name + ".png")
    img.file_format = "PNG"
    img.save()

yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)

def leaf(c, x, y, ang, length, width, col):
    dx, dy = xx - x, yy - y
    u = dx * math.cos(ang) + dy * math.sin(ang)
    v = -dx * math.sin(ang) + dy * math.cos(ang)
    t = u / length
    half = width * np.sin(np.clip(t, 0, 1) * math.pi) ** 0.8
    m = (t > 0) & (t < 1) & (np.abs(v) < half)
    shade = 0.78 + 0.3 * t + np.where(v > 0, 0.1, -0.06)
    shade = np.where(np.abs(v) < 1.3, shade + 0.22, shade)
    for i in range(3):
        c[..., i][m] = np.clip(col[i] * shade[m], 0, 1)
    c[..., 3][m] = 1

def blank(col):
    c = np.zeros((N, N, 4), np.float32)
    c[..., :3] = col
    return c

GREENS = [(0.10, 0.26, 0.07), (0.17, 0.36, 0.09), (0.25, 0.45, 0.11), (0.36, 0.53, 0.14)]

def cluster(name, seed, count, size, pal=GREENS):
    r = random.Random(seed)
    c = blank(pal[1])
    for i in range(count):
        a, d = r.uniform(0, 6.28), r.random() ** 0.6 * N * 0.38
        x, y = N / 2 + math.cos(a) * d, N / 2 + math.sin(a) * d
        col = pal[min(3, int(i / count * 3 + r.random() * 1.3))]
        leaf(c, x, y, a + r.uniform(-1, 1), size * r.uniform(0.7, 1.2), size * 0.3, col)
    save(name, c)

def vine(name, seed):
    r = random.Random(seed)
    c = blank(GREENS[1])
    for k in range(9):
        x = 40 + k * 54 + r.uniform(-18, 18)
        length = r.uniform(0.45, 0.98) * N
        y = 0.0
        while y < length:
            x += r.uniform(-7, 7)
            m = (np.abs(xx - x) < 2.2) & (yy >= y) & (yy < y + 22)
            c[..., 0][m], c[..., 1][m], c[..., 2][m], c[..., 3][m] = 0.16, 0.2, 0.07, 1
            for side in (-1, 1):
                col = GREENS[r.randrange(1, 4)]
                leaf(c, x, y + r.uniform(0, 18), math.pi / 2 - side * r.uniform(0.5, 1.3),
                     r.uniform(24, 40) * (1 - 0.35 * y / N), 10, col)
            y += 21
    save(name, c)

def flowers(name, seed, petal):
    r = random.Random(seed)
    c = blank(GREENS[1])
    for i in range(150):
        a, d = r.uniform(0, 6.28), r.random() ** 0.6 * N * 0.4
        leaf(c, N / 2 + math.cos(a) * d, N / 2 + math.sin(a) * d, a + r.uniform(-1, 1), r.uniform(40, 62), 16, GREENS[r.randrange(3)])
    for i in range(26):
        a, d = r.uniform(0, 6.28), r.random() ** 0.5 * N * 0.34
        x, y = N / 2 + math.cos(a) * d, N / 2 + math.sin(a) * d
        s, turn = r.uniform(19, 33), r.uniform(0, 6.28)
        col = petal[r.randrange(len(petal))]
        for p in range(5):
            leaf(c, x, y, turn + p * 1.2566, s, s * 0.45, col)
        m = (xx - x) ** 2 + (yy - y) ** 2 < (s * 0.22) ** 2
        c[..., 0][m], c[..., 1][m], c[..., 2][m], c[..., 3][m] = 0.98, 0.76, 0.2, 1
    save(name, c)

def falls(name, seed):
    rng = np.random.default_rng(seed)
    a = np.zeros((N, N), np.float32)
    for _ in range(520):
        x, y = rng.uniform(0, N), rng.uniform(0, N)
        w, h, k = rng.uniform(1.5, 7), rng.uniform(40, 200), rng.uniform(0.15, 0.55)
        dx = np.minimum(np.abs(xx - x), N - np.abs(xx - x))
        dy = np.minimum(np.abs(yy - y), N - np.abs(yy - y))
        a += k * np.exp(-(dx / w) ** 2) * np.clip(1 - dy / (h / 2), 0, 1)
    edge = np.clip(np.sin(xx / N * math.pi) * 2.2, 0, 1)
    c = np.zeros((N, N, 4), np.float32)
    c[..., 0] = np.clip(0.55 + a * 0.45, 0, 1)
    c[..., 1] = np.clip(0.8 + a * 0.2, 0, 1)
    c[..., 2] = 1
    c[..., 3] = np.clip(0.3 + a * 0.7, 0, 0.95) * edge
    save(name, c)

cluster("leaves", 4, 420, 62)
cluster("blossom", 5, 760, 36, [(0.72, 0.24, 0.45), (0.9, 0.4, 0.62), (0.96, 0.58, 0.74), (1.0, 0.76, 0.86)])
cluster("leaves_fine", 9, 700, 42)
vine("vine", 7)
flowers("flowers_pink", 3, [(0.93, 0.32, 0.55), (0.98, 0.55, 0.7)])
flowers("flowers_white", 11, [(0.97, 0.95, 0.9), (0.95, 0.88, 0.99)])
falls("falls", 2)

sheet = np.zeros((2 * 320, 6 * 320, 4), np.float32)
sheet[..., :3], sheet[..., 3] = 0.25, 1
names = ["stone_color.jpg", "cobble_color.jpg", "plank_color.jpg", "slate_color.jpg", "rock_color.jpg", "bark_color.jpg",
         "leaves.png", "leaves_fine.png", "vine.png", "flowers_pink.png", "flowers_white.png", "falls.png"]
for i, n in enumerate(names):
    img = bpy.data.images.load(os.path.join(OUT, n))
    img.scale(320, 320)
    a = np.array(img.pixels[:], np.float32).reshape(320, 320, 4)[::-1]
    y, x = (i // 6) * 320, (i % 6) * 320
    al = a[..., 3:4]
    sheet[y:y + 320, x:x + 320, :3] = a[..., :3] * al + 0.25 * (1 - al)
save("sheet", sheet)
