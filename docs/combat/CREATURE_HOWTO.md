# Building a creature

Pilot to copy: `art/mobs/antler_king.py`. Run from the repo root in WSL. Both commands start Blender 5.3 in the background (4 threads, low priority). One at a time.

## Commands

```bash
python3 art/mobs/parts_kit.py                               # picture of every kit piece
python3 art/mobs/pbr.py <kind> --fast                       # 512 px draft, no FBX, no rig file
python3 art/mobs/pbr.py <kind>                              # model, four maps, FBX, rig
python3 art/mobs/stage.py <kind> --round 1                  # sheet, close views, poses, kept as round 1
python3 art/mobs/stage.py <kind>                            # the final sheets
python3 art/mobs/stage.py <kind> --only shading             # flat against smooth, only if in doubt
```

Out: `art/out/creatures/<kind>/` (maps, `<kind>.fbx`, `.blend`), sheets in `art/out/review/creatures/`, `src/shared/Data/MobRigs/<kind>.luau`. `_emissive.png` appears only if something glows.

## The module `art/mobs/<kind>.py`

- `creature()` returns a `pbr.Creature(name, kind, root, face)`.
- `c.material(name, surface, colour)`: surface is a key of `pbr.SURFACES`.
- `c.soft(part, material, field, tris, step)`: organic mass as a `shapes.Soft` (`ball`, `limb`, `cut=True`). The normal map is read from the field, so fine form costs no triangles.
- `c.mesh(part, material, K.<piece>(...))`: kit pieces.
- `c.joint(name, parent, child, pivot)`, `c.mirrors[right] = left`, `c.blend = [(part, part, studs)]`, `c.flinch`, `c.dense = {part: uv scale}`.
- `c.flow` (direction of fur and grain), `c.paint(ctx)` (colour, rough, wet, glow by position).
- `POSES` (needs `standing`; `fallen` lies the body down) and `CLOSE` (close views). Poses use `fourleg.py`, so they are for four legs; another body needs its own solver in `stage.posed`.

Blender space: x the creature's left, -y its front, z up, floor 0, 1 unit 1 stud.

## Anatomy is only the base

Accurate anatomy is only the base: every boss needs a history that shows. The first Antler King was anatomically right and read as a beautiful ordinary deer. What made him a king nobody hunts twice: age (grey muzzle, clouded eyes, healed scars, split hooves), bulk and a low head, a mane that drags, and what people left on him (one antler broken off, a knight's sword and torn banners caught in the other, moss). Decide the story first, pick at most these few signature things, tie each one in (the sword sits in a fork, the banners wrap the beam, moss hangs from antler and mane) and check the black silhouette: asymmetry should be readable from 60 studs. No gore.

The face decides it. White eyeballs with pupils, separate eyelids, a ball nose or a chin beard read as a cartoon at once. Use a skull form, eyes black and far back in real sockets, slits for nostrils, dry weathered bone where the hide has gone.

## Order of work

1. Real animal references: side skeleton and photos. Joint heights first.
2. Fields and joints, `--fast`, judge the black silhouette at play size.
3. Overlap: give both neighbours the same ball at each pivot. `stage.py` warns under 0.08 studs.
4. Paint, then close views. At least three rounds, look at every sheet.
5. Poses: no `!!` lines, no holes.

## Traps

- Surface nets plus decimate leave holes and pinches. `pbr.soft_mesh` repairs them; any `!!` line left in the build is a real fault.
- Thin separate strands (moss, beard, hair) read as grass or ribbons and float off the body. Grow them from the body field and paint them.
- A limb that meets the torso looks glued on. Put a haunch or shoulder mass on the torso and keep the limb top smaller.
- A step at a torso joint: the two parts need identical ellipsoids there.
- Saturated green moss turns teal under the night light. Keep it grey olive.
- Mirrored legs share atlas space. Check their normal map in Studio first: mirrored tangents are not yet proven there.
- Great beast budget is 24k triangles; the antlers, head and neck eat half. Hanging moss costs about 18 triangles a thread.
- Thin threads work as moss only when very thin, many, straight down and pale. Cloth made of separate strips reads as dripping red: model a banner as one sheet with a torn hem.
- Things wound round a limb as separate solids look like stuck plates. Put ridges (bark, scars) into the field and paint them.
- To carry a head differently, move the drawn head, antlers and their paint coordinates with one matrix (`Placed` and `back` in `antler_king.py`).
- The review light is EEVEE, not Roblox. Judge again in Studio.
- WSL Python has no numpy or mathutils: everything runs inside Blender.

## Time (RTX 3060, measured on the pilot)

Full build 1.5 to 2 minutes (mesh 1, AO most of the rest). Sheet, close, shading and poses together about half a minute after Blender starts. `--fast` is quicker. The time goes into authoring and looking: the pilot took eight rounds.

## After the model (not done by these scripts)

1. Upload `<kind>.fbx` (meshes `<kind>_<Part>`) and the maps.
2. Template meshes in Studio under `ReplicatedStorage.Meshes.Mobs`, each with a SurfaceAppearance (a script cannot set it in play).
3. `CombatMeshes.luau` entries with `folder = "Mobs"`, only once the ids exist.
4. `Mobs.luau` row (`stand` is in the rig file's header), clips, `MobRigIndex` and `MobClipIndex` lines.

## Glow and upload

Run `/mnt/e/tools/fae-py/bin/python3 art/mobs/glow.py <kind>` after the last build. The engine multiplies the glow by the colour map and takes it as a grey mask, so a glow painted over dark iron stays dark. The script writes `<set>_glowmask.png` and `<set>_colorglow.png`; upload these two instead of `_emissive` and `_color`. Then put the ids into `src/shared/Data/Creatures.luau` (a second texture set goes into `second`) and run `tools/creature_studio.luau` in Edit.
