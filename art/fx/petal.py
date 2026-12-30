# a tumbling petal, 16 frames on one sheet, white to be tinted by the emitter (client/Weather)
import math
from PIL import Image, ImageFilter
import numpy as np
S, N = 256, 4
def frame(turn):
    k = 4; n = S * k
    y, x = np.mgrid[0:n, 0:n] / n * 2 - 1
    wide = math.cos(turn); face = abs(wide)
    lean = 0.35 * math.sin(turn)
    X = (x - lean * (y ** 2 - 0.3) * 0.6) / max(face, 0.13)
    Y = y / 0.82
    t = np.clip((Y + 1) / 2, 0, 1)                      # 0 at the tip, 1 at the stem
    half = 0.62 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.72) ** 0.8
    notch = 0.16 * np.exp(-(X / 0.13) ** 2)
    a = (np.abs(X) < half) & (np.abs(Y) < 1) & (t > notch)
    shade = 0.80 + 0.20 * (1 - t) - 0.10 * np.exp(-(X / 0.05) ** 2) * t
    vein = 0.04 * np.cos(X * 26) * t
    lit = shade + vein + 0.10 * X * np.sign(wide)
    if wide < 0: lit = lit * 0.86                        # the back of it
    g = np.clip(lit, 0, 1)
    rgba = np.dstack([g, g, g, a.astype(float)])
    im = Image.fromarray((rgba * 255).astype("uint8"), "RGBA")
    solid = Image.fromarray((np.clip(np.where(a, g, 0.88), 0, 1) * 255).astype("uint8"))
    im = Image.merge("RGBA", (solid, solid, solid, im.split()[3]))
    return im.resize((S, S), Image.LANCZOS)
sheet = Image.new("RGBA", (S * N, S * N), (224, 224, 224, 0))
for i in range(N * N):
    f = frame(2 * math.pi * i / (N * N) + 0.12)
    sheet.paste(f, (i % N * S, i // N * S))
sheet.save("art/out/fx/fx_petal_4x4.png")
bg = Image.new("RGBA", sheet.size, (70, 110, 150, 255)); tint = Image.new("RGBA", sheet.size, (255, 226, 222, 255))
from PIL import ImageChops
bg.alpha_composite(Image.merge("RGBA", (*ImageChops.multiply(sheet, tint).split()[:3], sheet.split()[3]))); bg.convert("RGB").resize((700, 700)).save("art/out/work/petal.jpg")
