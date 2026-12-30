# The two blows of a jump: the brief

Read BLOCK_BODY.md (tool, rules, standard) and BLOCK_FX.md (effects) first, both hold here. This adds two moves to every race:
`<race>_air1` and `<race>_air2` in `src/shared/Data/Kits/<race>.luau`. Until now a jump attack was an old bent-arm swing with striped
flat arcs, "looks weird" to the owner. One helper does clips AND effects of one race.

## What happens in the game
- He jumps, often out of a sprint, so the weapon comes off his BACK in the first 0.09 s and the first frames already carry it. He clicks: air1.
  The code holds him in the air while air1 lasts (he floats up slowly). He clicks again: air2. Until `dive` seconds he still hangs, from
  `dive` to `hit` the code drives him straight down, and at `hit` he stands on the ground (floor y = -3) and the blow lands there.
- The code moves the ROOT. The clip only poses the body round it: do not draw the fall or the height, no `y` above about +0.5.
- air1 is a clean, quick blow with the body stretched in the air: one leg tucked, one trailing, hips whipping round. With two hits (zephyrin,
  felyn, umbral) it is two blows. After it he may simply fall, so it ends in HOME with the legs relaxed, or flows into air2.
- air2: wind-up overhead or behind while he hangs (big silhouette, he hangs for a moment), then the whole body folds down after the weapon,
  legs come down first or with it, wide deep landing at the hit, weapon in the ground or at the ground, HOLD and sink, then up to HOME.
- Together they are one phrase: air2 starts from the end of air1's blow (`start_from`), about its `open` frame.
- Weight decides: greatsword and hammer slow and huge, daggers and claws snappy. No somersaults for the heavy weapons and the staff. Light ones
  (umbral, felyn) may turn once, tightly, arm and weapon in one line. No weapon turning round its own length.
- Make it that race's character: read the kit's combo and abilities so it does not repeat one of them.

## Files, only yours
- `art/combat/r6/races6/<race>_air.py`: `CLIPS = {"air1": f, "air2": f}`. Clip names inside: `<race>_air1` (cindren: only `air1`, `air2`).
  Marks: `hit1` (and `hit2`), 60 fps, from the kit. Import HOME from `<race>_home.py`; cindren uses SWORD in moves6 / HOME in skills6,
  forgekin uses hammer6 (see forgekin_skills.py).
- Tool: `moves6.py --race <race> --part air --check | --sheet <clip name> .. | --export` (writes `Clips6<Race>Air.luau`).
- `src/client/KitFx/<race>.luau`: fill in the two stubs at the end, `<race>.air1(c)` (runs once for EVERY hit, `c.index` says which) and
  `<race>.air2(c)`, runs at the landing. Change nothing else in that file except helpers you add right above them. The ribbon of the blade is
  drawn by BladeTrail along the real weapon, so air1 needs only what the blow does to the air or the target: small. air2 is a landing: ground cracks, debris,
  dust, one short bright moment in the race's own element, area = the kit's `range`. Smaller than the race's X. `c.floor` is the ground.
  In air1 the ground is far below: no ground effects there.
- In the kit file only the `name`, and inside `timeline` of these two moves: offsets of trail and whoosh, shake, stop, punch, extra fx events.
  Never times, damage, range, dive.
- races whose air1 has a `bolt` (undra, noxling, melodin): the thrown thing is made by the code at hit1, he swings it off the weapon's tip,
  so weapon and body point AHEAD at hit1.

## Rules
No git, no Roblox Studio, no background processes, touch no other file. Temporary files only in `art/out/work/swarm/air_<race>/` (never /tmp:
others would overwrite them). LOOK at sheets of side and game view after every change. When finished:
`export PATH=$PATH:~/.rokit/bin; stylua <your luau files>; selene <them>; lune run tests/run.luau` (others work at the same time, judge only yours).
Never run stylua on generated Clips6 files or on whole folders. Report under 150 words: what each blow does, what you could not judge without seeing it live.
