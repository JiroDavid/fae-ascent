"""The weapon meshes of night 31 (art/weapons/night_blades.json, night_great.json, night_soft.json) and of 2027-01-01
(straight_2027.json, daggers_2027.json, which replace the ones of the same name) from files to game data. It uploads nothing. Steps and order: docs/combat/NIGHT_UPLOAD.md.

    python3 tools/night_weapons.py stage    # copies the files under art/out/night_weapons and lists them in upload order
    python3 tools/night_weapons.py apply    # ids.json + meshes.json -> HeldWeapons, SetWeapons, CombatMeshes
    python3 tools/night_weapons.py status   # which ids are still missing

art/held_weapons_data.py and art/weapons/warden_data.py read this file for their night rows.
"""
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "art", "out", "night_weapons")
IDS = os.path.join(OUT, "ids.json")
MESHES = os.path.join(OUT, "meshes.json")
COMBAT = os.path.join(ROOT, "src", "shared", "Data", "CombatMeshes.luau")
# the notes of each group, a later one replaces a mesh of the same name. The suffix gives a template
# a name of its own, so that the old mesh of the same weapon can stay in the place as its stand-in
GROUPS = {
    "blades": ("night_blades.json", "_n31"),
    "great": ("night_great.json", "_n31"),
    "soft": ("night_soft.json", "_n31"),
    "straight": ("straight_2027.json", "_s01"),
    "daggers": ("daggers_2027.json", "_d27"),
}
TIERS = ("wood", "iron", "fae")
# where the swing trail runs, studs from the hand. Great ones: looks_edge of night_great.json
EDGES = {
    "greatsword": (0.8, 7.0),
    "light_greatsword": (0.7, 6.1),
    "scythe": (3, 6.1),
    "katana": (0.7, 5.1),
    "dual_blades": (0.5, 2.55),
    "spear": (3.6, 5.5),
    "umbrella": (2, 5.6),
    "fan": (0.6, 3.2),
}
# the hammer of night 31 drawn bigger than it was made (owner, 2027-01-01): size and place by mesh
RESIZED = {
    "HW_hammer_wood": ((1.7, 3.6, 7.3), (0, 0, -2.159)),
    "HW_hammer_iron": ((1.6, 3.6, 7.4), (0, -0.13, -1.979)),
    "HW_hammer_fae": ((1.7, 3.65, 7.5), (0, -0.2, -2.32)),
    "HW_hammer_fae_Glow": ((0.32, 0.195, 0.152), (0, 0, 1.087)),
    "HW_hammer_warden": ((1.9, 3.6, 7.55), (0.033, -0.13, -1.98)),
}
NAME = re.compile(
    r"^HW_(katana_sheath|light_greatsword|dual_blades_off|dual_blades|greatsword|scythe|katana|spear|umbrella|fan)"
    r"_(wood|iron|fae|warden)(_open)?(_Glow)?$"
)


def meshes():
    """Every mesh of the three notes, main pieces before their glow and the shut shape before the open one."""
    found_meshes = {}
    for group, (note, suffix) in GROUPS.items():
        with open(os.path.join(ROOT, "art", "weapons", note)) as f:
            data = json.load(f)
        for name, m in data["meshes"].items():
            found = NAME.match(name)
            if not found:
                sys.exit(f"{note}: {name} is not a name this tool knows")
            part, tier, opened, glow = found.groups()
            kind = "dual_blades" if part == "dual_blades_off" else part
            form = None
            if kind in ("umbrella", "fan"):
                form = "open" if opened else "closed"
            found_meshes[name] = dict(
                name=name, model=name + suffix, group=group, kind=kind, tier=tier, glow=bool(glow), left=part == "dual_blades_off",
                form=form, size=m["size"], at=m["at"], fbx=m.get("export") or m["file"],
                maps={} if glow else m["maps"],
            )
    out = list(found_meshes.values())
    out.sort(key=lambda m: (m["kind"], m["tier"], m["left"], m["form"] == "open", m["glow"]))
    return out


def upload_files():
    """(kind, source path) in the order to upload: models, then maps by tier, then the boss set's sheets."""
    all_meshes = meshes()
    models = list(dict.fromkeys(("Model", m["fbx"]) for m in sorted(all_meshes, key=lambda m: m["tier"] == "warden")))
    images = []
    for tier in TIERS:
        images += [("Image", m["maps"]["color"]) for m in all_meshes if m["tier"] == tier and not m["glow"]]
    for group in GROUPS:
        images += [("Image", p) for p in set_maps(group).values()]
    out = models + list(dict.fromkeys(images))
    names = [os.path.basename(p) for _, p in out]
    assert len(names) == len(set(names)), "two files of one name"
    return out


def tidy(path):
    """long rows broken up as the repo's formatter wants them"""
    tool = shutil.which("stylua") or os.path.expanduser("~/.rokit/bin/stylua")
    if os.path.exists(tool):
        subprocess.run([tool, os.path.relpath(path, ROOT)], cwd=ROOT, check=True)


def read(path):
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def key(path):
    """the name of a file in ids.json. The dagger sheets are called as those of night 31"""
    stem, ext = os.path.splitext(os.path.basename(path))
    return f"{stem}_d27{ext}" if "dagger_weapons" in path and stem.startswith("HW_") else stem + ext


def asset(ids, path):
    row = ids.get(key(path), 0)
    return int(row.get("assetId", 0) if isinstance(row, dict) else row)


def num(x):
    s = f"{x:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def nums(values):
    return "{ " + ", ".join(num(v) for v in values) + " }"


def mesh_id(found, m):
    return int(found.get(os.path.basename(m["fbx"]), {}).get(m["name"], {}).get("mesh", 0))


def held():
    """{(kind, tier): meshes} for the groups that have every id they need. A group with one missing is left out, and
    the game shows the stand-in."""
    ids, found = read(IDS), read(MESHES)
    groups = {}
    for m in meshes():
        if m["tier"] != "warden":
            groups.setdefault((m["kind"], m["tier"]), []).append(m)
    ready = {}
    for key, rows in groups.items():
        for m in rows:
            m["mesh"] = mesh_id(found, m)
            m["texture"] = 0 if m["glow"] else asset(ids, m["maps"]["color"])
        if all(m["mesh"] and (m["glow"] or m["texture"]) for m in rows):
            ready[key] = rows
    return ready


def lua_row(m, texture):
    parts = [f'mesh = "{m["model"]}"', f'size = {nums(m["size"])}', f'at = {nums(m["at"])}']
    if m["glow"]:
        parts.append("glow = true")
    elif texture:
        parts.append(f'texture = "rbxassetid://{texture}"')
    if m["left"]:
        parts.append("left = true")
    if m["form"]:
        parts.append(f'form = "{m["form"]}"')
    parts.append("full = true")
    return "{ " + ", ".join(parts) + " }"


def held_lines():
    """the night part of Data/HeldWeapons"""
    ready = held()
    out = ["-- the meshes of night 31 (tools/night_weapons.py). A type and tier is here once all its ids are; a model",
           "-- in the place wins over the rows above, which stay as the stand-in"]
    for kind, (start, stop) in EDGES.items():
        out.append(f"HeldWeapons.edges.{kind} = {{ {num(start)}, {num(stop)} }}")
    for kind in EDGES:
        tiers = [t for t in TIERS if (kind, t) in ready]
        if tiers:
            out += ["", f"HeldWeapons.night.{kind} = {{"]
            for tier in tiers:
                out.append(f"\t{tier} = {{")
                out += [f"\t\t{lua_row(m, m['texture'])}," for m in ready[(kind, tier)]]
                out.append("\t},")
            out.append("}")
    for tier in TIERS:
        rows = ready.get(("katana_sheath", tier))
        if rows:
            out += ["", f"HeldWeapons.sheaths.{tier} = {{"]
            out += [f"\t{lua_row(m, m['texture'])}," for m in rows]
            out.append("}")
    return out


def set_groups():
    return [m for m in meshes() if m["tier"] == "warden"]


def set_maps(group):
    """map name -> file of one night boss sheet; the colour that goes up is the one lifted to the glow"""
    first = next(m for m in set_groups() if m["group"] == group)
    maps = dict(first["maps"])
    if "glow" in maps and not maps["color"].endswith("colorglow.png"):
        maps["color"] = maps["color"].replace("color.png", "colorglow.png")
    return maps


def staged(path):
    return os.path.join(OUT, key(path))


def stage():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for kind, path in upload_files():
        shutil.copy2(os.path.join(ROOT, path), staged(path))
        rows.append(dict(kind=kind, path=os.path.relpath(staged(path), ROOT), name=key(path)))
    with open(os.path.join(OUT, "upload.json"), "w", newline="\n") as f:
        json.dump(rows, f, indent=1)
    for i, row in enumerate(rows, 1):
        print(f"{i:3} {row['kind']:5} {row['path']}")
    print(f"{len(rows)} files, list in art/out/night_weapons/upload.json. Put the ids into art/out/night_weapons/ids.json")


def missing():
    ids, found = read(IDS), read(MESHES)
    files = [key(p) for _, p in upload_files() if not asset(ids, p)]
    parts = [m["name"] for m in meshes() if m["tier"] != "warden" and not mesh_id(found, m)]
    return files, parts


def shapes():
    """an importer that turned the axes shows as sizes in another order"""
    found = read(MESHES)
    for m in meshes():
        size = found.get(os.path.basename(m["fbx"]), {}).get(m["name"], {}).get("size")
        if size:
            a, b = (sum(v * v for v in s) ** 0.5 for s in (size, m["size"]))
            if sum((x / a - y / b) ** 2 for x, y in zip(size, m["size"])) ** 0.5 > 0.03:
                print(f"!! {m['name']}: Studio has {size}, the note {m['size']}")


def combat_rows():
    lines = []
    for (kind, tier), rows in sorted(held().items()):
        for m in rows:
            texture = str(m["texture"]) if m["texture"] else "nil"
            color = "{ 90, 222, 226 }" if m["glow"] else "{ 255, 255, 255 }"
            material = "Neon" if m["glow"] else "SmoothPlastic"
            shadow = "false" if m["glow"] else "true"
            lines.append(
                f'\t{{ folder = "HeldWeapons", name = "{m["model"]}", mesh = {m["mesh"]}, texture = {texture}, '
                f'size = {nums(m["size"])}, color = {color}, material = "{material}", collision = "Box", '
                f"castShadow = {shadow}, anchored = false, massless = true }},\n"
            )
    return lines


def write_combat():
    with open(COMBAT) as f:
        text = [line for line in f.readlines() if not any(f'{suffix}", mesh = ' in line for _, suffix in GROUPS.values())]
    start = next(i for i, line in enumerate(text) if line.startswith("local list"))
    end = next(i for i in range(start + 1, len(text)) if text[i].startswith("}"))
    text[end:end] = combat_rows()
    with open(COMBAT, "w", newline="\n") as f:
        f.write("".join(text))


def apply():
    for script in ("art/held_weapons_data.py", "art/weapons/warden_data.py"):
        subprocess.run([sys.executable, "-B", os.path.join(ROOT, script)], check=True)
    write_combat()
    shapes()
    ready = held()
    print(f"{len(ready)} of {len({(m['kind'], m['tier']) for m in meshes() if m['tier'] != 'warden'})} type and tier "
          "groups are in the data; the rest show their stand-in")
    status()


def status():
    files, parts = missing()
    print(f"ids missing: {len(files)} files {files[:8]}{' ...' if len(files) > 8 else ''}")
    print(f"mesh ids missing: {len(parts)} {parts[:8]}{' ...' if len(parts) > 8 else ''}")


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step not in ("stage", "apply", "status"):
        sys.exit(__doc__)
    {"stage": stage, "apply": apply, "status": status}[step]()
