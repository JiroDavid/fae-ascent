"""Measures a fighter in a piece of film. Runs with /mnt/e/tools/motion-py (RTMW3D-x and YOLOX through onnxruntime, CPU)."""
import os
import shutil
import subprocess
import tempfile

os.environ.setdefault("XDG_CACHE_HOME", "/mnt/e/tools/motion-py/models")

import cv2
import numpy as np
from PIL import Image

import common as C

SHOULDERS, ELBOWS, WRISTS, HIPS, KNEES, ANKLES = (5, 6), (7, 8), (9, 10), (11, 12), (13, 14), (15, 16)   # left, right
BONES = ((5, 7, .30), (7, 9, .26), (6, 8, .30), (8, 10, .26), (11, 13, .43), (13, 15, .42), (12, 14, .43), (14, 16, .42),
         (5, 11, .50), (6, 12, .50))
LINKS = ((5, 6), (11, 12), (5, 11), (6, 12), (5, 7), (7, 9), (6, 8), (8, 10), (11, 13), (13, 15), (12, 14), (14, 16))
MIN_SCORE = 0.3             # RTMW3D joint score under which a joint counts as not seen (scores run about 0..0.9)
FULL_SCORE = 0.7
THREADS = 6                 # several helpers share this machine


def cut_frames(video, start, end, fps, width, folder):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(start), "-t", str(end - start), "-i", video, "-an",
                    "-vf", f"fps={fps},scale='min({width},iw)':-2", "-q:v", "2", os.path.join(folder, "%05d.jpg")], check=True)
    return sorted(os.path.join(folder, f) for f in os.listdir(folder))


def lift_gamma(video_gray_medians):
    """A dark film is lifted before anything looks at it: one gamma for the whole piece, so nothing flickers."""
    mid = float(np.median(video_gray_medians)) / 255
    if mid >= 0.3 or mid <= 0:
        return None
    gamma = max(0.4, np.log(0.36) / np.log(max(mid, 0.02)))
    return (((np.arange(256) / 255) ** gamma) * 255).astype(np.uint8)


def median_time(v, r=2):
    """Each joint's place as the middle value of five frames: takes out one frame jumps. Gaps stay gaps."""
    out = np.full(v.shape, np.nan)
    for i in range(len(v)):
        if np.isfinite(v[i]).all():
            w = v[max(0, i - r):i + r + 1]
            w = w[np.isfinite(w).all(1)]
            out[i] = np.median(w, axis=0)
    return out


def camera(prev, now, box):
    """How the background moved from one frame to the next, the fighter left out: a 2x3 matrix, or None."""
    a, b = (cv2.resize(g, None, fx=0.5, fy=0.5) for g in (prev, now))
    mask = np.full(a.shape, 255, np.uint8)
    if box is not None:
        x0, y0, x1, y1 = (box * 0.5).astype(int)
        mask[max(0, y0 - 10):y1 + 10, max(0, x0 - 10):x1 + 10] = 0
    pts = cv2.goodFeaturesToTrack(a, 300, 0.005, 8, mask=mask)
    if pts is None or len(pts) < 12:
        return None
    to, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, pts, None, winSize=(21, 21), maxLevel=3)
    ok = ok.ravel() == 1
    if ok.sum() < 12:
        return None
    m, _ = cv2.estimateAffinePartial2D(pts[ok], to[ok], ransacReprojThreshold=2)
    if m is None:
        return None
    m[:, 2] *= 2
    return m


def is_cut(prev, now):
    a, b = (cv2.calcHist([cv2.resize(g, (160, 90))], [0], None, [32], [0, 256]) for g in (prev, now))
    diff = np.abs(cv2.resize(prev, (64, 36)).astype(float) - cv2.resize(now, (64, 36))).mean()
    return diff > 28 and cv2.compareHist(a, b, cv2.HISTCMP_CORREL) < 0.8


def iou(a, b):
    w = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    both = w * h
    return both / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - both + 1e-6)


def pick(boxes, last, seed, shape):
    """The box that is the fighter: the one that carries on from the last, else the biggest near the seed point."""
    h, w = shape
    if len(boxes) == 0:
        return None
    if last is not None:
        scored = [(iou(b, last) - np.hypot(*((b[:2] + b[2:]) / 2 - (last[:2] + last[2:]) / 2)) / w, b) for b in boxes]
        best = max(scored, key=lambda s: s[0])[1]
        size = lambda b: b[3] - b[1]
        near = np.hypot(*((best[:2] + best[2:]) / 2 - (last[:2] + last[2:]) / 2)) < 1.2 * size(last)
        return best if near and 0.45 < size(best) / size(last) < 2.2 else None
    want = np.array([seed[0] * w, seed[1] * h])
    scored = [((b[3] - b[1]) / h - 1.5 * np.hypot(*((b[:2] + b[2:]) / 2 - want)) / w, b) for b in boxes]
    return max(scored, key=lambda s: s[0])[1]


def pose(model, image, box):
    """Joints in the picture (pixels) and in metres with z away from the camera, and their scores."""
    _, score, simcc, flat = model.pose_model(image, bboxes=[box])
    flat, score, raw = flat[0][:23], score[0][:23], simcc[0][:23]
    # rtmlib divides z by the input height (384), the model was trained with its depth bins (288): redone here
    z = (raw[:, 2] / 144 - 1) * 2.1744869
    guesses = []
    for a, b, length in BONES:
        dz = z[a] - z[b]
        if min(score[a], score[b]) > MIN_SCORE and abs(dz) < 0.75 * length:
            guesses.append(np.linalg.norm(flat[a] - flat[b]) / np.sqrt(length ** 2 - dz ** 2))
    if len(guesses) < 3:
        return flat, None, score, None
    scale = float(np.median(guesses))                       # pixels per metre
    solid = np.column_stack([flat / scale, z])
    return flat, solid, score, scale


def measure(args):
    os.nice(10)
    import onnxruntime as ort
    plain = ort.InferenceSession

    def few(path_or_bytes, *a, **k):
        options = ort.SessionOptions()
        options.intra_op_num_threads = THREADS
        options.add_session_config_entry("session.intra_op.allow_spinning", "0")
        k["sess_options"] = options
        return plain(path_or_bytes, *a, **k)
    ort.InferenceSession = few
    cv2.setNumThreads(2)
    from rtmlib import Wholebody3d
    tmp = tempfile.mkdtemp(dir=args.folder)
    try:
        files = cut_frames(args.video, args.start, args.end, args.fps, args.width, tmp)
        if not files:
            raise SystemExit("no frames between those times")
        model = Wholebody3d(backend="onnxruntime", device="cpu")
        n = len(files)
        nan = lambda *s: np.full(s, np.nan)
        flats, solids, scores, scales = nan(n, 23, 2), nan(n, 23, 3), np.zeros((n, 23)), nan(n)
        boxes, cam, cuts, picture, held = nan(n, 4), [None] * n, [], nan(n), np.zeros(n, bool)
        last, gray_last, missing, size = None, None, 0, None
        lut = lift_gamma([np.median(cv2.imread(f, cv2.IMREAD_GRAYSCALE)) for f in files[::max(1, n // 12)]])
        for i, path in enumerate(files):
            image = cv2.imread(path)
            if args.roi:
                w, h, x, y = (int(v) for v in args.roi.split(":"))
                k = image.shape[1] / args.source_width
                image = image[int(y * k):int((y + h) * k), int(x * k):int((x + w) * k)]
            if lut is not None:
                image = cv2.LUT(image, lut)
            if args.roi or lut is not None:
                cv2.imwrite(path, image)
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            size = gray.shape
            if gray_last is not None:
                if is_cut(gray_last, gray):
                    cuts.append(i)
                    last = None
                else:
                    cam[i] = camera(gray_last, gray, last)
            found = pick(model.det_model(image), last, args.who, size)
            if found is None:
                missing += 1
                if last is not None and missing <= args.fps // 10:
                    found, held[i] = last, True
                elif missing > args.fps // 3:
                    last = None
            else:
                missing = 0
            if found is not None:
                last = boxes[i] = np.array(found, float)
                flat, solid, score, scale = pose(model, image, found)
                flats[i], scores[i] = flat, score
                if solid is not None:
                    solids[i], scales[i] = solid, scale
                if gray_last is not None:
                    x0, y0, x1, y1 = np.clip(found, 0, None).astype(int)
                    picture[i] = np.abs(gray[y0:y1, x0:x1].astype(float) - gray_last[y0:y1, x0:x1]).mean()
            gray_last = gray
            if i % 50 == 0:
                print(f"frame {i} of {n}", flush=True)
        finish(args, files, flats, solids, scores, scales, boxes, cam, cuts, picture, held, size, lut)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def finish(args, files, flats, solids, scores, scales, boxes, cam, cuts, picture, held, size, lift):
    n, fps = len(files), args.fps
    scores = scores.copy()
    # limbs longer than a body has, or a trunk far from the usual, mean the estimator is lost there
    length = lambda a, b: np.linalg.norm(solids[:, a] - solids[:, b], axis=1)
    for s_, e_, w_ in zip(SHOULDERS, ELBOWS, WRISTS):
        bad = (length(s_, e_) > 0.48) | (length(e_, w_) > 0.45)
        scores[bad, w_] = 0
    t = np.linalg.norm((solids[:, 5] + solids[:, 6] - solids[:, 11] - solids[:, 12]) / 2, axis=1)
    good = np.isfinite(t) & (scores[:, [5, 6, 11, 12]] > MIN_SCORE).all(1)
    if good.any():
        usual = np.median(t[good])
        scores[np.isfinite(t) & (np.abs(t - usual) > 0.35 * usual)] *= 0.4
    seen = lambda *j: (scores[:, list(j)] > MIN_SCORE).all(1) & np.isfinite(scales)
    for j in (*SHOULDERS, *WRISTS, *HIPS, *ANKLES):
        solids[:, j] = median_time(np.where(seen(j)[:, None], solids[:, j], np.nan))
    for j in (*HIPS, *ANKLES):
        flats[:, j] = np.where(np.isfinite(median_time(flats[:, j])), median_time(flats[:, j]), flats[:, j])
    where = lambda v, ok: np.where(ok[:, None] if v.ndim == 2 else ok, v, np.nan)
    mid = lambda a: (solids[:, a[0]] + solids[:, a[1]]) / 2
    trunk = np.linalg.norm(mid(SHOULDERS) - mid(HIPS), axis=1)
    ok_trunk = seen(*SHOULDERS, *HIPS)
    unit = float(np.median(trunk[ok_trunk])) if ok_trunk.any() else 0.5          # metres in a trunk length
    hip_flat = (flats[:, 11] + flats[:, 12]) / 2
    px = scales * unit                                                            # pixels in a trunk length

    series = {}
    for name, pair in (("hip_turn", HIPS), ("shoulder_turn", SHOULDERS)):
        v = solids[:, pair[0]] - solids[:, pair[1]]                               # right to left
        yaw = np.degrees(np.arctan2(v[:, 2], v[:, 0]))                           # 0 chest to camera, + to own left
        series[name + "_camera"] = np.where(seen(*pair), yaw, np.nan)
        series[name] = C.unwrap(series[name + "_camera"], fps=fps)

    joints, speeds = {}, []
    for name, j in (("left_wrist", 9), ("right_wrist", 10)):
        rel = (solids[:, j] - mid(HIPS)) / unit
        rel = rel * np.array([1, -1, 1])                                         # up is up
        rel = where(rel, seen(j, *HIPS))
        joints[name] = rel
        speeds.append(C.speed(rel, fps))
    series["left_wrist_speed"], series["right_wrist_speed"] = speeds
    series["wrist_speed"] = C.faster(*speeds)

    low = np.fmax(solids[:, 15, 1], solids[:, 16, 1])                            # y grows downwards
    series["hip_height"] = C.smooth(np.where(seen(*HIPS, *ANKLES), (low - mid(HIPS)[:, 1]) / unit, np.nan))

    # where the camera alone would have put a point of the last frame
    def carried(i, p):
        return cam[i][:, :2] @ p + cam[i][:, 2] if cam[i] is not None else None

    travel, depth = np.full(n, np.nan), np.full(n, np.nan)
    plants = {j: np.full(n, np.nan) for j in ANKLES}
    ok_hip = seen(*HIPS)
    x = z = 0.0
    for i in range(1, n):
        if i in cuts:
            x = z = 0.0
            continue
        if ok_hip[i] and ok_hip[i - 1] and cam[i] is not None:
            x += (hip_flat[i, 0] - carried(i, hip_flat[i - 1])[0]) / px[i]
            zoom = np.hypot(cam[i][0, 0], cam[i][1, 0])
            z += np.log(scales[i - 1] * zoom / scales[i]) * 0.5            # smaller than the zoom explains = further
            travel[i], depth[i] = x, z
        for j in ANKLES:
            a, b = max(1, i - 1), min(n - 1, i + 1)
            if seen(j)[i] and seen(j)[a] and seen(j)[b - 1] and cam[i] is not None:
                moved = np.linalg.norm(flats[i, j] - carried(i, flats[i - 1, j])) / px[i] * fps
                plants[j][i] = moved
    for j, key in ((16, "right_foot_plant"), (15, "left_foot_plant")):
        v = C.smooth(plants[j], 2)
        series[key] = np.where(np.isfinite(v), (v < args.plant).astype(float), np.nan)
    series["travel_x"], series["travel_depth"] = travel, depth
    body = [5, 6, 9, 10, 11, 12, 15, 16]
    series["confidence"] = np.where(np.isfinite(scales), np.clip(scores[:, body] / FULL_SCORE, 0, 1).mean(1), 0)
    series["picture_motion"] = picture

    events = C.strikes(series["wrist_speed"], fps, picture)
    repeats = float(np.mean(picture[np.isfinite(picture)] < 0.35)) if np.isfinite(picture).any() else 0
    meta = {"kind": "reference", "picture_peaks": C.picture_peaks(picture, fps), "source": args.video, "start": args.start, "end": args.end, "fps": fps, "frames": n, "cols": args.cols,
            "cuts": cuts, "brightened": lift is not None, "repeated_picture_share": round(repeats, 2), "trunk_metres": round(unit, 3),
            "measured_share": {k: round(float(np.isfinite(series[k]).mean()), 2)
                               for k in ("hip_turn", "shoulder_turn", "wrist_speed", "hip_height", "travel_x")}}
    C.save(args.folder, meta, series, events, joints)

    # one crop size for the whole piece, moved with the fighter, so that travel inside the strip is not invented
    have = np.isfinite(boxes[:, 0])
    if have.any():
        side = float(np.percentile(np.max(boxes[have, 2:] - boxes[have, :2], axis=1), 90)) * args.margin
        centre = (boxes[:, :2] + boxes[:, 2:]) / 2
        idx = np.arange(n)
        centre = np.column_stack([np.interp(idx, idx[have], centre[have, k]) for k in (0, 1)])
        r = fps // 4
        centre = np.array([centre[max(0, i - r):i + r + 1].mean(0) for i in range(n)])
    else:
        side, centre = float(min(size)), np.tile([size[1] / 2, size[0] / 2], (n, 1))
    clean, marked = [], []
    for i, path in enumerate(files):
        image = cv2.imread(path)
        over = image.copy()
        if np.isfinite(flats[i]).all():
            for a, b in LINKS:
                if min(scores[i, a], scores[i, b]) > MIN_SCORE:
                    # his left side blue, his right side red
                    left = a % 2 == 1 and b % 2 == 1
                    right = a % 2 == 0 and b % 2 == 0
                    colour = (255, 150, 40) if left else (60, 60, 255) if right else (90, 230, 90)
                    cv2.line(over, tuple(flats[i, a].astype(int)), tuple(flats[i, b].astype(int)), colour, max(2, int(side / 150)))
        k = args.tile / side
        m = np.array([[k, 0, args.tile / 2 - centre[i, 0] * k], [0, k, args.tile / 2 - centre[i, 1] * k]])
        for src, out in ((image, clean), (over, marked)):
            tile = cv2.warpAffine(src, m, (args.tile, args.tile), flags=cv2.INTER_LINEAR)
            out.append(Image.fromarray(cv2.cvtColor(tile, cv2.COLOR_BGR2RGB)))
        tag = f"c{series['confidence'][i]:.1f}" + (" NOBOX" if not have[i] else " held" if held[i] else "") + (" CUT" if i in cuts else "")
        from PIL import ImageDraw
        ImageDraw.Draw(marked[-1]).text((4, args.tile - 18), tag, font=C.font(14), fill=(255, 255, 120))
    for old in os.listdir(args.folder):
        if old.startswith(("strip_", "pose_")):
            os.remove(os.path.join(args.folder, old))
    C.strips(args.folder, "strip", clean, fps, events, args.cols)
    C.strips(args.folder, "pose", marked, fps, events, args.cols)
    name = os.path.basename(args.folder)
    C.graph(os.path.join(args.folder, "graph.png"), [(name, (90, 190, 255), C.load(args.folder), 0)],
            f"{name}: {os.path.basename(args.video)} {args.start}..{args.end} s, {fps} fps, time in s from the first frame")
