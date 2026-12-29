# Effects for the block body: the brief

The seven other races got new clips for the block body (`src/shared/Data/Clips6<Race>.luau` and `...Skills.luau`, drawn in
`art/combat/r6/races6/`). Their effects in `src/client/KitFx/<race>.luau` were placed for the old bent-arm clips. The owner says
of the old look: "the drawings of the skills like circles or spikes look very low quality". He loved the variation between races.

What was done for the first two races is the standard: `git show 32b0a0b a3bd17b -- src/client/KitFx/cindren.luau` and
`git show 2f54ed9 -- src/client/KitFx/forgekin.luau`, and those two files as they are now.

## Do, for your race
1. For every move go through the kit's timeline and the new clip (`moves6.py --race .. --part .. --sheet ..`, see BLOCK_BODY.md for the tool)
   and make every effect start where the weapon, fist, shield or foot really is on that frame, and point the way it really moves. Use `c.tip()` and
   `c.hand()` (they read the real body), not typed offsets that belonged to the old pose. You can compute where the weapon is on a
   frame with python from the clip.
2. The ribbon of the blade (BladeTrail) already follows the real weapon in the plain combo and abilities. A second drawn crescent that
   does not lie on that path is what looked wrong: draw it along the real blade the way `stroke()` in cindren.luau does, or drop it.
3. Replace flat cheap shapes (hard-edged discs, plain rings, cones used as spikes) by layered ones from what the repo has: soft brush
   textures, ground cracks, debris, dust, short lights, and shards with uneven size and tilt. Look at SkillFx / FxContext / the helpers and textures
   the two finished races use. No new uploads. Keep the race's own colours and character.
4. Impact: something at the exact hit frame that is bright for 2 to 4 frames and gone, then slower dust or residue. Light stays tight: no large bloom, no
   light that floods the screen, nothing that hides the character.
5. Every effect must also be right in the kit's shape: an area on the ground shows the area that hits.
6. No blood. Clean up everything you make (Debris or the helpers), no per-frame work that outlives the move, no more parts than before by much.

## Rules
Edit ONLY `src/client/KitFx/<race>.luau`, and in `src/shared/Data/Kits/<race>.luau` only `stop`, `shake` and the timeline entries (never
duration, hit, damage, shape numbers). No git writes, no Roblox Studio, no background processes, temporary files only in
`art/out/work/swarm/fx_<race>/`. Then: `export PATH=$PATH:~/.rokit/bin; stylua <files>; selene <files>; lune run tests/run.luau` must be clean for your
files (other helpers work on theirs at the same time). Strict Luau, short comments only where the why is not obvious, no em dashes.
Report in under 200 words: what changed per move, what you could not judge without seeing it live, which moments I should film.
