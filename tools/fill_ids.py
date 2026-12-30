"""Puts the ids of art/out/upload_ids.json (file name -> asset id) into the data files. Run after an upload; safe to run again."""
import json, re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
ids = json.loads((R / "art/out/upload_ids.json").read_text())
D = R / "src/shared/Data"

def maps(prefix, ind):
    if prefix in MAPS:
        return "{\n" + "".join(f"{ind}\t{k} = {v},\n" for k, v in MAPS[prefix].items()) + ind + "}"
    glow = f"{prefix}_glowmask" in ids
    out = f"{{\n{ind}\tcolor = {ids[prefix + ('_colorglow' if glow else '_color')]},\n"
    for k in ("normal", "roughness", "metalness"):
        out += f"{ind}\t{k} = {ids[f'{prefix}_{k}']},\n"
    if glow:
        out += f"{ind}\tglow = {ids[prefix + '_glowmask']},\n"
    return out + ind + "}"

KINDS = {
    "slagback": ("Slagback", 3.2, "slagback", None),
    "swallowed_bandit": ("Swallowed Bandit", 3.0, "swallowed_bandit", None),
    "silk_matron": ("Silk Matron", 5.0, "silk_matron", ("silk_matron_body", r"Body\d|Sac|Orchard|Anchor\d|(Mid|Hind)(Upper|Shin|Foot)[LR]")),
    "road_cutter": ("Road Cutter", 3.0, "bandits", None),
    "road_bowman": ("Road Bowman", 3.0, "bandits", None),
    "band_captain": ("Band Captain", 3.36, "bandits", None),
    "needle_drone": ("Needle Drone", 3.15, "hive", None),
    "silk_grub": ("Silk Grub", 1.12, "hive", None),
    # its own chest and jaw; the rest are the bristle boar's meshes, all on that one's maps
    "redroot_boar": ("Redroot Boar", 2.508, "redroot_boar", None),
    "assayer": ("The Assayer", 7.5, "assayer", ("assayer_throne", r"(?!(Hips|Torso|Head|Lap|FallC|FallR|FallL|Train|Skirt|Rubble\d|(Right|Left)(UpperArm|LowerArm|Hand|UpperLeg|LowerLeg|Foot))$).*")),
    "assayer_witness": ("Witness", 3.5, "assayer_witness", None),
    "assayer_witness_cracked": ("Cracked Witness", 3.5, "assayer_witness_cracked", None),
    "aurel": ("Aurel", 5.06, "aurel", None),
}
MAPS = {"redroot_boar": {"color": 78013932795165, "normal": 100692167501198, "roughness": 130477305648628, "metalness": 138735397427975}}
f = D / "Creatures.luau"
s = f.read_text()
for kind, (name, stand, pre, second) in KINDS.items():
    if pre not in ids:
        print("no ids yet:", kind); continue
    old = re.search(rf"\t{kind} = \{{\n.*?\n\t\}},\n", s, re.S)
    # what somebody typed in by hand stays
    was = re.search(r"\t\tname = [^\n]*\n(\t\tepithet = [^\n]*\n)?", old[0]) if old else None
    said = was[0] if was else f"\t\tname = \"{name}\",\n"
    e = f"\t{kind} = {{\n{said}\t\tstand = {stand},\n\t\tmodel = {ids[pre]},\n\t\tmaps = {maps(pre, chr(9)*2)},\n"
    if second:
        rig = (D / f"MobRigs/{kind}.luau").read_text()
        parts = re.findall(r'\{\s*name = "(\w+)",\s*mesh', rig)
        parts = [p for p in parts if re.fullmatch(second[1], p)]
        e += "\t\tsecond = {\n\t\t\tparts = { " + ", ".join(f'"{p}"' for p in parts) + " },\n\t\t\tmaps = " + maps(second[0], "\t" * 3) + ",\n\t\t},\n"
    e += "\t},\n"
    s = re.sub(rf"\t{kind} = \{{\n.*?\n\t\}},\n", "", s, flags=re.S)
    at = re.search(r"^\}\n", s[s.index("local Creatures"):], re.M).start() + s.index("local Creatures")
    s = s[:at] + e + s[at:]
f.write_text(s)

f = D / "WardenSample.luau"
s = f.read_text()
for m in ("floor", "stone", "gear"):
    def line(g):
        return re.sub(r"(\w+) = \d+", lambda k: f"{k[1]} = {ids.get(f'warden_{m}_{k[1]}', 0)}", g[0])
    s = re.sub(rf"^\t\t{m} = \{{[^}}]*\}}", line, s, flags=re.M)
s = re.sub(r"^\tmodel = \d+", f"\tmodel = {ids.get('WardenKit', 0)}", s, flags=re.M)
f.write_text(s)

f = D / "WardenSample.luau"
s = f.read_text()
for k, v in {"model": "WardenLeaves", "olive": "warden_leaf_olive", "gold": "warden_leaf_gold"}.items():
    if v in ids:
        s = re.sub(rf"(crowns = \{{[^{{]*?\b{k} = )\d+", rf"\g<1>{ids[v]}", s, flags=re.S)
f.write_text(s)

f = D / "BossFx.luau"
s = f.read_text()
a = s.index("BossFx.TEXTURES = {"); b = s.index("}", a)
block = s[a:b]
for k, v in ids.items():
    if k.startswith("fx_"):
        key = k[3:]
        if re.search(rf"\t{key} = \d+", block):
            block = re.sub(rf"\t{key} = \d+", f"\t{key} = {v}", block)
        else:
            block += f"\t{key} = {v},\n"
s = s[:a] + block + s[b:]
f.write_text(s)
print("done", len(ids))
