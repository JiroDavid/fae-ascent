import glob
import json
import os
import subprocess
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
PREVIEW = os.path.join(ART, "out", "preview")
OUT = os.path.join(ART, "out")
TASKS = "/tmp/claude-1000/-home-jirod/2ca956d2-76f7-4517-9bb2-b6d96ad7e7e4/tasks"
cache = {"t": 0.0, "blender": False}


def blender_running():
    if time.time() - cache["t"] > 6:
        try:
            out = subprocess.run(["tasklist.exe"], capture_output=True, text=True, timeout=6).stdout.lower()
            cache["blender"] = out.count("blender.exe")
        except Exception:
            cache["blender"] = 0
        cache["t"] = time.time()
    return cache["blender"]


def ago(ts):
    s = int(time.time() - ts)
    return f"{s}s ago" if s < 90 else f"{s // 60} min ago" if s < 5400 else f"{s // 3600} h ago"


def estimate(sub):
    prefix = sub["prefix"]
    since = sub.get("since", 0)
    if sub.get("state") == "done":
        return 100
    src = [f for f in glob.glob(os.path.join(ART, prefix + "*.py")) if os.path.getmtime(f) >= since]
    size = sum(os.path.getsize(f) for f in src)
    pct = min(size / sub.get("expected_bytes", 80000), 1.0) * 45
    try:
        if f'"{prefix}"' in open(os.path.join(ART, "build.py")).read():
            pct += 5
    except OSError:
        pass
    fbx = os.path.join(OUT, prefix + ".fbx")
    if os.path.exists(fbx) and os.path.getmtime(fbx) >= since:
        pct += 25
    pics = [f for f in glob.glob(os.path.join(PREVIEW, prefix + "_*.png")) if os.path.getmtime(f) >= since]
    pct += min(len(pics), 8) * 2.5
    return int(min(pct, 95))


def status():
    now = time.time()
    pics = sorted(glob.glob(os.path.join(PREVIEW, "*.png")), key=os.path.getmtime, reverse=True)[:12]
    fbx = sorted(glob.glob(os.path.join(OUT, "*.fbx")), key=os.path.getmtime, reverse=True)[:5]
    live = [f for f in glob.glob(os.path.join(TASKS, "*.output")) if now - os.path.getmtime(f) < 90]
    steps = json.load(open(os.path.join(HERE, "progress.json")))
    for st in steps["steps"]:
        subs = st.get("sub") or []
        for sub in subs:
            if "prefix" in sub:
                sub["pct"] = estimate(sub)
        if subs and st["state"] == "doing":
            st["pct"] = int(sum(x["pct"] for x in subs) / len(subs))
    return {
        "now": time.strftime("%H:%M:%S"),
        "blender": blender_running(),
        "active_tasks": len(live),
        "pics": [{"name": os.path.basename(p), "ago": ago(os.path.getmtime(p)), "v": int(os.path.getmtime(p))} for p in pics],
        "fbx": [{"name": os.path.basename(p), "mb": round(os.path.getsize(p) / 1e6, 1), "ago": ago(os.path.getmtime(p))} for p in fbx],
        "progress": steps,
    }


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, ctype, body):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            return self.send(200, "text/html; charset=utf-8", open(os.path.join(HERE, "index.html"), "rb").read())
        if path == "/api":
            return self.send(200, "application/json", json.dumps(status()).encode())
        if path.startswith("/img/"):
            p = os.path.join(PREVIEW, os.path.basename(path))
            if os.path.exists(p):
                return self.send(200, "image/png", open(p, "rb").read())
        self.send(404, "text/plain", b"not found")


ThreadingHTTPServer(("127.0.0.1", 8765), H).serve_forever()
