"""Copies art/out/surf_<Set>.json into src/server/Map/AsterSurfaceData/<Set>.json (Rojo turns it into a ModuleScript)."""
import json
import sys

for s in sys.argv[1:]:
    r = json.load(open(rf"/mnt/e/Roblox Games/anime-fighter/art/out/surf_{s}.json"))
    out = {"recolour": r["recolour"], "split": r["split"]}
    for e in list(out["recolour"].values()):
        e.pop("kind", None)
    for rec in out["split"].values():
        for p in rec["pieces"]:
            p.pop("kind", None)
    json.dump(out, open(rf"/mnt/e/Roblox Games/anime-fighter/src/server/Map/AsterSurfaceData/{s}.json", "w"), separators=(",", ":"))
    print(s, "ok")
