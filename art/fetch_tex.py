import json, os, urllib.request
SETS = {"stone": "stone_brick_wall_001", "cobble": "cobblestone_floor_08", "plank": "weathered_brown_planks",
        "slate": "roof_slates_02", "rock": "rock_face_03", "bark": "bark_brown_02"}
UA = {"User-Agent": "asset-fetch/1.0"}
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "tex")
for name, asset in SETS.items():
    files = json.loads(get("https://api.polyhaven.com/files/" + asset))
    for key, short in (("Diffuse", "color"), ("nor_gl", "normal"), ("Rough", "rough")):
        dest = os.path.join(out, f"{name}_{short}.jpg")
        if not os.path.exists(dest):
            open(dest, "wb").write(get(files[key]["1k"]["jpg"]["url"]))
    print(name, asset)
