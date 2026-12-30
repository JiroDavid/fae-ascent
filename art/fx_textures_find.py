"""The two pictures of a found weapon (src/client/FindReveal.luau): a soft column of light and a soft ring, white on
alpha. Upload them and put the ids into FindBeat.TEXTURES. Plain Python:  python3 art/fx_textures_find.py
A Beam runs a picture's width along its length, so fx_find_column_beam.png (foot at the left) is the one to upload;
fx_find_column.png is the same standing up, to look at."""
import math
import os
import struct
import zlib

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "fx", "find")


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def save(name, rows):
    height, width = len(rows), len(rows[0])
    raw = b"".join(b"\x00" + b"".join(b"\xff\xff\xff" + bytes([a]) for a in row) for row in rows)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    with open(os.path.join(OUT, name), "wb") as f:
        head = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def column(x, v):
    """x: -1..1 across, v: 0 at the foot, 1 at the head"""
    across = (0.75 * math.exp(-((x / 0.45) ** 2)) + 0.35 * math.exp(-((x / 0.1) ** 2))) * smooth(1.0, 0.75, abs(x))
    along = smooth(0.0, 0.08, v) * (1 - 0.6 * v) * smooth(1.0, 0.7, v)
    return round(255 * min(1.0, across * along * 1.15))


def ring(x, y):
    r = math.hypot(x, y)
    a = math.exp(-(((r - 0.8) / 0.05) ** 2)) + 0.4 * math.exp(-(((r - 0.76) / 0.16) ** 2))
    return round(255 * min(1.0, a) * smooth(1.0, 0.92, r))


os.makedirs(OUT, exist_ok=True)
W, H = 256, 1024
tall = [[column((i + 0.5) / W * 2 - 1, 1 - (j + 0.5) / H) for i in range(W)] for j in range(H)]
save("fx_find_column.png", tall)
save("fx_find_column_beam.png", [[tall[H - 1 - i][j] for i in range(H)] for j in range(W)])
N = 512
save("fx_find_ring.png", [[ring((i + 0.5) / N * 2 - 1, (j + 0.5) / N * 2 - 1) for i in range(N)] for j in range(N)])
print(OUT)
