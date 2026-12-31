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
- Weight decides: greatsword and hammer slow and huge, daggers and claws snappy. The jump attack of the greatsword SPINS (Jiro
  2026-12-31, this replaces the older "no somersaults"), see below. No weapon turning round its own length.
- Make it that race's character: read the kit's combo and abilities so it does not repeat one of them.

## The spinning jump attack
Why it was lost: until 2026-12-30 (commits 7fba9d1 and 55f76fc) a jump attack was the old swing `<weapon>_air1` of
`Data/ComboPoses.luau`, and several of those spun: greatsword one somersault forwards (keys 0.26 to 0.78 s, `fx = "wheel"`), claws
two somersaults, daggers two turns round, staff one turn. The kit moves that replaced them draw block clips. Those of umbral and
felyn turn once by themselves, those of the greatsword and the staff (now umbrella) did not turn at all.

What the game does now: `Rules/AirAttack.spin` turns the whole torso (legs, arms and weapon go with it) on top of `air1`, in
`client/Body6` for the drawing and the ribbon. cindren and light_greatsword: one somersault forwards, 0.1 s to 0.1 s after `hit1`
(never under 0.32 s). undra and spear: one turn to the right, 0.04 s to `hit1` (never under 0.26 s). `tests/airattack.spec.luau`
holds that, and fails when a jump attack is drawn with a clip of the ground combo.

It is a stopgap: a stiff pose rolled over. For a clip that is drawn spinning (`r6/races6/<race>_air.py`):
- Tuck: both legs drawn up hard while he is upside down (about a quarter to three quarters of the turn), then one leg shoots out
  behind as the blow lands. The body should look small in the roll and long at `hit1`.
- The blade stays out in the plane of the turn (ahead and behind, not sideways), arm and blade one line, so the ribbon draws a wheel.
- The turn starts out of a short coil, is fastest just before `hit1` and is over 0.1 s after it, with a small overshoot and settle.
- Whole turns only, so that `air2` (`start_from`) and the landing begin upright.
- Root height stays with the code (no `y` above +0.5). In the clip the turn goes into `hips` (pitch for a somersault, `turns=1` on
  the closing guard for a yaw turn, as in `umbral_air.py`).
- Then delete that kit's line in `AirAttack.spins`, or he turns twice.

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
