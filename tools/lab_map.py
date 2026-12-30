"""Before tools/lab_load.luau: writes lab/out/map.json (which file is which script) with the files changed since the last
run under "fresh", so that Studio fetches only those (it may ask 500 times a minute). At least the last ninety
minutes are taken, because a second run before the load would drop files. --all takes every file."""
import json, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "lab", "out", "map.json")
STAMP = os.path.join(ROOT, "lab", "out", "stamp")
rojo = os.path.join(os.path.dirname(ROOT), "tools", "rojo-7.7.1", "rojo.exe")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
since = 0 if "--all" in sys.argv or not os.path.exists(STAMP) else min(os.path.getmtime(STAMP), time.time() - 5400)
open(STAMP, "w").close()
subprocess.run(
    [rojo, "sourcemap", "lab/default.project.json", "--include-non-scripts", "-o", "lab/out/map.json"],
    cwd=ROOT, check=True, stdout=subprocess.DEVNULL,
)
tree = json.load(open(OUT))
fresh = {}


def walk(node):
    for path in node.get("filePaths", []):
        clean = path.replace("\\", "/")
        clean = clean[3:] if clean.startswith("../") else "lab/" + clean
        if clean.endswith((".lua", ".luau")) and os.path.getmtime(os.path.join(ROOT, clean)) > since - 5:
            fresh[clean] = True
    for child in node.get("children", []):
        walk(child)


walk(tree)
tree["fresh"] = fresh
json.dump(tree, open(OUT, "w"))
print(len(fresh), "files to load")
