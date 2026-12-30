"""The tiling sources of the warden set that the project did not have yet: Poly Haven, CC0.
https://polyhaven.com/a/rusty_metal_02 and https://polyhaven.com/a/brown_leather

    python3 art/weapons/fetch_tex.py      into art/out/weapons/tex/ (bark comes from art/out/tex, bark_brown_02, CC0)
"""
import json
import os
import urllib.request

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "weapons", "tex")
SETS = {"metal": "rusty_metal_02", "leather": "brown_leather"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "asset-fetch/1.0"}), timeout=120).read()


os.makedirs(OUT, exist_ok=True)
for name, asset in SETS.items():
    files = None
    for key, short in (("Diffuse", "color"), ("nor_gl", "normal"), ("Rough", "rough")):
        dest = os.path.join(OUT, f"{name}_{short}.jpg")
        if not os.path.exists(dest):
            files = files or json.loads(get("https://api.polyhaven.com/files/" + asset))
            with open(dest, "wb") as f:
                f.write(get(files[key]["1k"]["jpg"]["url"]))
    print(name, asset)
