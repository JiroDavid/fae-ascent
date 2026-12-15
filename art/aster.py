"""The walled city's pieces, after refs/city_plan.png. Sets: cottages, walls, harbour, life."""
import math

ART = r"E:\Roblox Games\anime-fighter\art"
WANT = __name__ if __name__ in ("cottages", "walls", "harbour", "life") else "all"
LIB = True
exec(open(ART + r"\city.py").read(), globals())
SETS_ = {"cottages": ("aster_homes", "COTTAGES"), "walls": ("aster_walls", "WALLSET"),
         "harbour": ("aster_harbour", "HARBOUR"), "life": ("aster_life", "LIFE")}
ASSETS = []
for key, (file, listed) in SETS_.items():
    if WANT in (key, "all"):
        exec(open(ART + "\\" + file + ".py").read(), globals())
        ASSETS += globals()[listed]
SOLIDS = publish(ASSETS, 160)
