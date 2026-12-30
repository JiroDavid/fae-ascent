"""Puts the ids of the new ordinary creatures into Data/Creatures.luau, one row per kind, and leaves every other row
alone (fill_ids.py would undo colour maps typed in by hand). Run after an upload; safe to run again."""
import json, re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
ids = json.loads((R / "art/out/upload_ids.json").read_text())
KINDS = {
    "thorn_golem_new": ("Thorn Golem", 4.9),
    "bramble_witch_new": ("Bramble Witch", 4.2),
    "mire_slime": ("Mire Slime", 1.3),
    "mire_slime_v2": ("Mire Slime", 1.3),
    "ridge_wolf": ("Ridge Wolf", 2.3),
    "briar_lurker": ("Briar Spitter", 2.5),
    "cloister_oni": ("Cloister Oni", 3.6),
    "cloister_oni_v2": ("Cloister Oni", 3.45),
    "wendigo_new": ("Wild Wendigo", 3.0),
    "wendigo_v2": ("Wendigo", 3.4),
}
f = R / "src/shared/Data/Creatures.luau"
s = f.read_text()
for kind, (name, stand) in KINDS.items():
    if kind not in ids:
        print("no ids yet:", kind)
        continue
    glow = f"{kind}_glowmask" in ids
    row = f'\t{kind} = {{\n\t\tname = "{name}",\n\t\tstand = {stand},\n\t\tmodel = {ids[kind]},\n\t\tmaps = {{\n'
    row += f"\t\t\tcolor = {ids[kind + ('_colorglow' if glow else '_color')]},\n"
    for k in ("normal", "roughness", "metalness"):
        row += f"\t\t\t{k} = {ids[f'{kind}_{k}']},\n"
    if glow:
        row += f"\t\t\tglow = {ids[kind + '_glowmask']},\n"
    row += "\t\t},\n\t},\n"
    s = re.sub(rf"\t{kind} = \{{\n.*?\n\t\}},\n", "", s, flags=re.S)
    start = s.index("local Creatures")
    at = re.search(r"^\}", s[start:], re.M).start() + start
    s = s[:at] + row + s[at:]
    print("ok", kind)
f.write_text(s)
