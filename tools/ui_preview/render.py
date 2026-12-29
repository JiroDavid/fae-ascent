"""Lays out and draws the gui tree written by stage.luau. Fonts come from the installed Roblox Studio.
python3 tools/ui_preview/render.py tree.json out.png [backdrop.jpg]"""
import base64, glob, html, io, json, math, os, re, subprocess, sys, tempfile
from PIL import Image, ImageFont

FONTS = sorted(glob.glob("/mnt/c/Users/*/AppData/Local/Roblox/Versions/*/content/fonts"), key=os.path.getmtime)[-1]
CHROME = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell")))[-1]
tree = json.load(open(sys.argv[1]))
out = sys.argv[2]
backdrop = sys.argv[3] if len(sys.argv) > 3 else None
dev = tree["device"]
W, H = dev["width"], dev["height"]
faces, warnings = {}, []


def face(props):
    f = props.get("FontFace")
    if f:
        family = re.sub(r".*/|\.json", "", f["family"])
        weight, italic = f["weight"], f["style"] == "Italic"
    else:
        legacy = props.get("Font") or "SourceSans"
        family = {"Garamond": "GaramondPremierPro"}.get(legacy, legacy)
        weight, italic = ("Bold" if "Bold" in legacy or "Black" in legacy else "Regular"), False
        family = re.sub(r"(Bold|Medium|Black|SemiBold)$", "", family)
        if family == "Gotham":
            family = "Montserrat"
            warnings.append("Gotham used")
    key = (family, weight, italic)
    if key not in faces:
        want = [f"{family}-{'Italic' if italic else weight}", f"{family}-Bold" if weight in ("SemiBold", "Heavy", "ExtraBold") else "", f"{family}-Regular", family]
        path = None
        for name in want:
            hits = name and [p for p in glob.glob(f"{FONTS}/*") if os.path.basename(p).lower().rsplit(".", 1)[0] == name.lower()]
            if hits:
                path = hits[0]
                break
        if not path:
            warnings.append(f"no font file for {key}")
            path = f"{FONTS}/BuilderSans-Regular.otf"
        a, d = ImageFont.truetype(path, 1000).getmetrics()
        faces[key] = {"id": f"f{len(faces)}", "path": path, "scale": 1000 / (a + d), "fake": weight not in os.path.basename(path) and weight in ("Bold", "SemiBold", "Heavy")}
    return faces[key]


def strip(t):
    return re.sub(r"<[^>]+>", "", t)


def measure(props, width=None):
    f = face(props)
    font = ImageFont.truetype(f["path"], 200)
    k = props["TextSize"] * f["scale"] / 200
    text = strip(props["Text"]) if props.get("RichText") else props["Text"]
    lines, widest = 0, 0
    for para in text.split("\n"):
        if width and props.get("TextWrapped"):
            line = ""
            for word in para.split(" "):
                trial = (line + " " + word).strip()
                if font.getlength(trial) * k > width and line:
                    lines, widest, line = lines + 1, max(widest, font.getlength(line) * k), word
                else:
                    line = trial
            para = line
        lines += 1
        widest = max(widest, font.getlength(para) * k)
    return widest, lines * props["TextSize"] * props.get("LineHeight", 1), lines


def rgb(c, a=1.0):
    return f"rgba({c[0]},{c[1]},{c[2]},{a:.3f})"


def at(seq, t):
    for i in range(len(seq) - 1):
        (t0, v0), (t1, v1) = seq[i], seq[i + 1]
        if t0 <= t <= t1:
            k = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return [a + (b - a) * k for a, b in zip(v0, v1)] if isinstance(v0, list) else v0 + (v1 - v0) * k
    return seq[-1][1]


def child(node, cls):
    return next((c for c in node["children"] if c["class"] == cls), None)


def udim(u, whole):
    return u[0] * whole + u[1]


def size_of(node, w, h, k):
    p = node["props"]
    s = p["Size"]
    if p.get("SizeConstraint") == "RelativeYY":
        w = h
    elif p.get("SizeConstraint") == "RelativeXX":
        h = w
    sw, sh = s[0] * w + s[1] * k, s[2] * h + s[3] * k
    auto = p.get("AutomaticSize", "None")
    inner = k * scale_of(node)
    if auto != "None":
        cw = ch = 0
        pad = child(node, "UIPadding")
        pl = pr = pt = pb = 0
        if pad:
            q = pad["props"]
            pl, pr, pt, pb = (q[n][1] * inner for n in ("PaddingLeft", "PaddingRight", "PaddingTop", "PaddingBottom"))
        if "Text" in p and p["Text"]:
            tw, th, _ = measure(p, None if "X" in auto else (sw - pl - pr) / inner)
            cw, ch = tw * inner, th * inner
        layout = child(node, "UIListLayout")
        kids = [c for c in node["children"] if "Size" in c["props"] and c["props"]["Visible"]]
        boxes = [size_of(c, max(sw - pl - pr, 0), max(sh - pt - pb, 0), inner) for c in kids]
        if layout and boxes:
            gap = layout["props"]["Padding"][1] * inner
            if layout["props"]["FillDirection"] == "Vertical":
                cw, ch = max(cw, max(b[0] for b in boxes)), max(ch, sum(b[1] for b in boxes) + gap * (len(boxes) - 1))
            else:
                cw, ch = max(cw, sum(b[0] for b in boxes) + gap * (len(boxes) - 1)), max(ch, max(b[1] for b in boxes))
        else:
            for c, b in zip(kids, boxes):
                q = c["props"]["Position"]
                cw, ch = max(cw, q[1] * inner + b[0]), max(ch, q[3] * inner + b[1])
        if "X" in auto:
            sw = max(sw, cw + pl + pr)
        if "Y" in auto:
            sh = max(sh, ch + pt + pb)
    lim = child(node, "UISizeConstraint")
    if lim:
        q = lim["props"]
        sw = min(max(sw, q["MinSize"][0] * k), q["MaxSize"][0] * k)
        sh = min(max(sh, q["MinSize"][1] * k), q["MaxSize"][1] * k)
    own = scale_of(node)
    return sw * own, sh * own


def scale_of(node):
    s = child(node, "UIScale")
    return s["props"]["Scale"] if s else 1


def text_html(p, k, w, h, name):
    if not p.get("Text"):
        return ""
    f = face(p)
    size = p["TextSize"]
    if p.get("TextScaled"):
        size = 100
        while size > 6 and (measure({**p, "TextSize": size, "TextWrapped": True}, w / k)[1] > h / k or measure({**p, "TextSize": size})[0] > w / k):
            size -= 1
    tw, th, lines = measure({**p, "TextSize": size}, w / k)
    clip = p.get("TextTruncate") == "AtEnd"
    if p["TextTransparency"] < 0.95 and not clip and p.get("AutomaticSize", "None") == "None" and (tw > w / k + 1.5 or th > h / k + 3):
        warnings.append(f"text does not fit: {strip(p['Text'])[:40]!r} {tw:.0f}x{th:.0f} in {w/k:.0f}x{h/k:.0f} ({name})")
    if size * k < 11.9 and p["TextTransparency"] < 0.95:
        warnings.append(f"small text {size*k:.1f}px: {strip(p['Text'])[:30]!r}")
    body = html.escape(p["Text"]) if not p.get("RichText") else re.sub(r'<font color="([^"]+)">', r'<span style="color:\1">', p["Text"]).replace("</font>", "</span>")
    body = body.replace("\n", "<br>")
    jx = {"Left": "flex-start", "Center": "center", "Right": "flex-end"}[p["TextXAlignment"]]
    jy = {"Top": "flex-start", "Center": "center", "Bottom": "flex-end"}[p["TextYAlignment"]]
    st = f"font-family:{f['id']};font-size:{size*f['scale']*k:.2f}px;line-height:{size*k*p.get('LineHeight',1):.2f}px;color:{rgb(p['TextColor3'], 1-p['TextTransparency'])};text-align:{p['TextXAlignment'].lower()};"
    if f["fake"]:
        st += "font-weight:bold;"
    st += "white-space:pre-wrap;" if p.get("TextWrapped") else "white-space:pre;"
    if clip:
        st += "overflow:hidden;text-overflow:ellipsis;max-width:100%;"
    if p["TextStrokeTransparency"] < 0.95:
        st += f"-webkit-text-stroke:{2*k:.1f}px {rgb(p['TextStrokeColor3'], 1-p['TextStrokeTransparency'])};paint-order:stroke fill;"
    return f'<div style="position:absolute;inset:0;display:flex;justify-content:{jx};align-items:{jy}"><div style="{st}%STROKE%">{body}</div></div>'


# the pieces of the hud by their names, and where they were really drawn
PIECES = {"Minimap", "Place", "Sword", "Runes", "Combo", "Boss", "Objective", "Line", "Step", "MenuRow", "Fold", "Gains"}
boxes_drawn = {}
clips = []


# a finger needs 44 px, and nothing of ours may lie under Roblox's stick and jump button
fingers = []


def note(p, x, y, w, h):
    if p["Name"] in PIECES and w > 1:
        boxes_drawn[p["Name"]] = (x, y, x + w, y + h)


def draw(node, px, py, w, h, k, clipbox, depth=0, gx=0, gy=0):
    """px, py: top left inside the parent; w, h: final size; k: px per offset inside this node"""
    p = node["props"]
    gx, gy = gx + px, gy + py
    note(p, gx, gy, w, h)
    if node["class"] in ("TextButton", "ImageButton") and w > 1 and p.get("Active", True):
        fingers.append((p["Name"], gx, gy, w, h, "ScrollingFrame" in clips))
    if node["class"] == "ScrollingFrame":
        clips.append("ScrollingFrame")
    st = f"position:absolute;left:{px:.2f}px;top:{py:.2f}px;width:{w:.2f}px;height:{h:.2f}px;"
    if p["Rotation"]:
        st += f"transform:rotate({p['Rotation']}deg);"
    corner = child(node, "UICorner")
    r = 0
    if corner:
        c = corner["props"]["CornerRadius"]
        r = min(c[0] * min(w, h) + c[1] * k, min(w, h) / 2)
    bg = ""
    grad = child(node, "UIGradient")
    alpha = 1 - p["BackgroundTransparency"]
    if grad and not grad["props"]["Enabled"]:
        grad = None
    if alpha > 0.004 and node["class"] != "stage":
        if grad:
            q = grad["props"]
            stops = []
            for i in range(25):
                t = i / 24
                col, tr = at(q["Color"], t), at(q["Transparency"], t)
                stops.append(rgb([a * b / 255 for a, b in zip(p["BackgroundColor3"], col)], alpha * (1 - tr)) + f" {t*100:.1f}%")
            bg = f"background:linear-gradient({q['Rotation']+90}deg,{','.join(stops)});"
        else:
            bg = f"background:{rgb(p['BackgroundColor3'], alpha)};"
    if p["BorderSizePixel"] and alpha > 0.004:
        warnings.append(f"default border on {p['Name']}")
    shadow, textstroke = "", ""
    for c in node["children"]:
        if c["class"] == "UIStroke" and c["props"]["Enabled"]:
            q = c["props"]
            if "Text" in p and q["ApplyStrokeMode"] == "Contextual":
                textstroke = f"-webkit-text-stroke:{q['Thickness']*2*k:.1f}px {rgb(q['Color'],1-q['Transparency'])};paint-order:stroke fill;"
            else:
                shadow += f",0 0 0 {q['Thickness']*k:.2f}px {rgb(q['Color'],1-q['Transparency'])}"
    if shadow:
        bg += f"box-shadow:{shadow[1:]};"
    if r:
        bg += f"border-radius:{r:.2f}px;"
    if node["class"] == "CanvasGroup":
        st += f"opacity:{1-p['GroupTransparency']:.3f};overflow:hidden;" + (f"border-radius:{r:.2f}px;" if r else "")
    inner = ""
    if node["class"] in ("ImageLabel", "ImageButton") and p["ImageTransparency"] < 0.99:
        content = p.get("ImageContent")
        if content:
            im = Image.frombytes("RGBA", (content["width"], content["height"]), open(content["file"], "rb").read())
            b = io.BytesIO()
            im.save(b, "PNG")
            inner += f'<img style="position:absolute;inset:0;width:100%;height:100%;opacity:{1-p["ImageTransparency"]}" src="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}">'
        elif os.path.exists(painted := f'art/out/maps/{str(p["Image"]).rsplit("/", 1)[-1]}.png'):
            inner += f'<img style="position:absolute;inset:0;width:100%;height:100%" src="data:image/png;base64,{base64.b64encode(open(painted, "rb").read()).decode()}">'
        elif str(p["Image"]).startswith("gamepad:"):
            inner += f'<div style="position:absolute;inset:0;border-radius:50%;background:#20262e;color:#fff;font:bold {h*.5:.0f}px sans-serif;display:flex;align-items:center;justify-content:center">{p["Image"].replace("gamepad:Button","").replace("gamepad:DPad","+")}</div>'
        elif "sparkles_main" in p["Image"]:
            inner += f'<div style="position:absolute;inset:0;background:radial-gradient({rgb(p["ImageColor3"],1-p["ImageTransparency"])},transparent 70%)"></div>'
        elif "rbxthumb" in p["Image"]:
            inner += '<div style="position:absolute;inset:0;border-radius:50%;background:#8a7a68"></div>'
    if node["class"] == "ViewportFrame":
        inner += '<div style="position:absolute;inset:22%;border:1px dashed rgba(120,105,90,.6);transform:rotate(45deg)"></div>'
    if "Text" in p:
        inner += text_html(p, k * 1, w, h, p["Name"]).replace("%STROKE%", textstroke)

    # children
    pad = child(node, "UIPadding")
    pl = pr = pt = pb = 0
    if pad:
        q = pad["props"]
        pl, pr = (q[n][0] * w + q[n][1] * k for n in ("PaddingLeft", "PaddingRight"))
        pt, pb = (q[n][0] * h + q[n][1] * k for n in ("PaddingTop", "PaddingBottom"))
    cw, ch = w - pl - pr, h - pt - pb
    ox = oy = 0
    if node["class"] == "ScrollingFrame":
        ox, oy = p["CanvasPosition"]
        q = p["CanvasSize"]
        if p["AutomaticCanvasSize"] == "None":
            ch = max(ch, q[2] * h + q[3] * k - pt - pb)
    kids = [c for c in node["children"] if "Size" in c["props"] and c["props"].get("Visible", True)]
    lay = child(node, "UIListLayout") or child(node, "UIGridLayout")
    placed = []
    if lay:
        q = lay["props"]
        kids.sort(key=lambda c: c["props"]["LayoutOrder"] if q["SortOrder"] == "LayoutOrder" else c["props"]["Name"])
        if lay["class"] == "UIListLayout":
            vert = q["FillDirection"] == "Vertical"
            gap = udim(q["Padding"], ch if vert else cw) if q["Padding"][0] else q["Padding"][1] * k
            boxes = [size_of(c, cw, ch, k) for c in kids]
            total = sum(b[1 if vert else 0] for b in boxes) + gap * max(len(boxes) - 1, 0)
            ax = {"Left": 0, "Center": .5, "Right": 1}[q["HorizontalAlignment"]]
            ay = {"Top": 0, "Center": .5, "Bottom": 1}[q["VerticalAlignment"]]
            run = (ch - total) * ay if vert else (cw - total) * ax
            for c, b in zip(kids, boxes):
                x, y = ((cw - b[0]) * ax, run) if vert else (run, (ch - b[1]) * ay)
                placed.append((c, x, y, b))
                run += b[1 if vert else 0] + gap
        else:
            s, g = q["CellSize"], q["CellPadding"]
            bw, bh = s[0] * cw + s[1] * k, s[2] * ch + s[3] * k
            gx, gy = g[0] * cw + g[1] * k, g[2] * ch + g[3] * k
            cols = max(1, int((cw + gx + .01) // (bw + gx)))
            shift = {"Left": 0, "Center": .5, "Right": 1}[q["HorizontalAlignment"]] * (cw - min(cols, max(len(kids), 1)) * (bw + gx) + gx)
            for i, c in enumerate(kids):
                placed.append((c, shift + i % cols * (bw + gx), i // cols * (bh + gy), (bw, bh)))
    else:
        for c in kids:
            b = size_of(c, cw, ch, k)
            q, a = c["props"]["Position"], c["props"]["AnchorPoint"]
            placed.append((c, q[0] * cw + q[1] * k - a[0] * b[0], q[2] * ch + q[3] * k - a[1] * b[1], b))
    placed.sort(key=lambda e: e[0]["props"]["ZIndex"])
    for c, x, y, b in placed:
        inner += draw(c, x + pl - ox, y + pt - oy, b[0], b[1], k * scale_of(c), None, depth + 1, gx, gy)
    if p.get("ClipsDescendants"):
        inner = f'<div style="position:absolute;inset:0;overflow:hidden;border-radius:{r:.2f}px">{inner}</div>'
    if node["class"] == "ScrollingFrame":
        clips.pop()
    return f'<div style="{st}{bg}">{inner}</div>'


body = ""
side, top, bottom = dev["side"], dev["top"], dev["bottom"]
AREAS = {
    "CoreUISafeInsets": (side, top, W - side * 2, H - top - bottom), "DeviceSafeInsets": (side, 0, W - side * 2, H - bottom),
    "TopbarSafeInsets": (side + 164, 0, W - side * 2 - 164, top), "None": (0, 0, W, H),
}
for g in sorted(tree["guis"], key=lambda g: g["props"]["DisplayOrder"]):
    p = g["props"]
    x, y, w, h = AREAS["None" if p["IgnoreGuiInset"] else p["ScreenInsets"]]
    node = {"class": "stage", "children": g["children"], "props": {"Rotation": 0, "BackgroundTransparency": 1, "BorderSizePixel": 0, "Name": p["Name"]}}
    body += draw(node, x, y, w, h, scale_of(g), None)
if dev["input"] == "Touch":
    s = 74 if min(W - 2 * side, H - top - bottom) <= 500 else 148
    cx, cy = (66, 56) if s == 74 else (132, 112)
    jump = (W - side - (95 if s == 74 else 170), H - bottom - (90 if s == 74 else 210), 70 if s == 74 else 120)
    for name, x, y, w, h, scrolls in fingers:
        if w >= W - 1 or name == "JumpButton":
            continue
        # the marks in the small trees of other races are helped by a catch-all button (SkillTree nearest)
        if (w < 43.5 or h < 43.5) and not (tree["scene"].startswith("skill") and w < 30):
            warnings.append(f"SMALL BUTTON {name} {w:.0f}x{h:.0f}")
        if not tree.get("window") and not scrolls:
            for what, (u, v, t) in {"stick": (side + cx - s / 2, H - bottom - cy - s / 2, s), "jump": jump}.items():
                if x < u + t - 1 and u < x + w - 1 and y < v + t - 1 and v < y + h - 1:
                    warnings.append(f"UNDER {what}: {name}")
if dev.get("tv"):
    for a, (x0, y0, x1, y1) in boxes_drawn.items():
        if x0 < W * .05 - 0.5 or y0 < H * .05 - 0.5 or x1 > W * .95 + 0.5 or y1 > H * .95 + 0.5:
            warnings.append(f"AT THE EDGE {a} {[round(v) for v in (x0, y0, x1, y1)]}")
if tree.get("apart"):
    boxes_drawn["RobloxButtons"] = (side, 0, side + 164, top - 4)
    if dev["input"] != "Touch":
        boxes_drawn["middle third"] = (W / 3, H / 3, W * 2 / 3, H * 2 / 3)
    names = sorted(boxes_drawn)
    for i, a in enumerate(names):
        x0, y0, x1, y1 = boxes_drawn[a]
        if x0 < -0.5 or y0 < -0.5 or x1 > W + 0.5 or y1 > H + 0.5:
            warnings.append(f"OUTSIDE {a} {[round(v) for v in boxes_drawn[a]]}")
        for b in names[i + 1:]:
            u0, v0, u1, v1 = boxes_drawn[b]
            if x0 < u1 - 0.5 and u0 < x1 - 0.5 and y0 < v1 - 0.5 and v0 < y1 - 0.5:
                warnings.append(f"OVERLAP {a} and {b}")
    print("   ", len(names), "pieces checked:", ", ".join(names))
if out == "-":
    for w in sorted(set(warnings)):
        print("  ", w)
    sys.exit()
# Roblox's own buttons, so nothing is put under them
bar = "".join(f'<div style="position:absolute;left:{side+12+i*52}px;top:{top-52}px;width:44px;height:44px;border-radius:22px;background:rgba(18,18,21,.75)"></div>' for i in range(3))
if dev["input"] == "Touch":
    s = 74 if min(W - 2 * side, H - top - bottom) <= 500 else 148
    cx, cy = (66, 56) if s == 74 else (132, 112)
    bar += f'<div style="position:absolute;left:{side+cx-s/2}px;top:{H-bottom-cy-s/2}px;width:{s}px;height:{s}px;border-radius:50%;border:2px solid rgba(255,255,255,.45)"></div>'
css = "".join(f"@font-face{{font-family:{f['id']};src:url(data:font/ttf;base64,{base64.b64encode(open(f['path'],'rb').read()).decode()})}}" for f in faces.values())
back = "background:#5d7d8c;"
if backdrop:
    im = Image.open(backdrop).convert("RGB")
    k = max(W / im.width, H / im.height)
    im = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)))
    im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=90)
    back = f"background:url(data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()});"
page = f"<!doctype html><meta charset=utf-8><style>{css}*{{box-sizing:border-box}}body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;position:relative;{back}}}</style>{bar}{body}"
with tempfile.TemporaryDirectory() as d:
    src = os.path.join(d, "p.html")
    open(src, "w").write(page)
    zoom = 2 if W < 1000 else 1
    subprocess.run([CHROME, "--no-sandbox", "--hide-scrollbars", f"--force-device-scale-factor={zoom}", f"--window-size={W},{H}", f"--screenshot={os.path.abspath(out)}", f"file://{src}"], check=True, capture_output=True)
for w in sorted(set(warnings)):
    print("  ", w)
