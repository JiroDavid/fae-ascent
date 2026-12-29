# Clips for the block body: the brief

The player is six stiff blocks (R6 look) with the weapon on a joint of its own. The owner wants: snappy, impactful, clean,
weight and gravity in every swing, the whole body stretched for reach, no weapon that spins in the hand. He loved the
greatsword and hammer made this way. Read them first, they are the standard: `art/combat/r6/heavy6.py` (swings by plain
angles, `least_roll`), `clip6.py` (Six, fist, keys), `hammer6.py`, `skills6.py`, and `m1_1`..`m1_5` in `moves6.py`.

## Files
- `art/combat/r6/races6/<race>_home.py`: WEAPON and HOME (the stance) and how the edge lies in it. Owned by the combo helper, who
  writes it FIRST, in the first minutes, because the abilities helper imports it.
- `art/combat/r6/races6/<race>_combo.py`: `CLIPS = {"idle": f, "walk": f, "m1_1": f, ... "m1_5": f}`
- `art/combat/r6/races6/<race>_skills.py`: `CLIPS = {"q": f, "e": f, "r": f, "c": f, "x": f}`
- Clips are named `<race>_<name>` inside (`Heavy("noxling_q", "scythe", length, HOME)`).
- Edit ONLY your own files. Shared files (heavy6, clip6, body6, draw6, moves6, hammer6, skills6, anything in src) belong to the
  lead. If you need more than they give, subclass or write a helper in your own file and say so in the report.
- Do not run git, do not touch Roblox Studio, do not start background processes. Other helpers work next to you.

## Tools
    cd "/mnt/e/Roblox Games/anime-fighter/art/combat/r6"
    P=/tmp/claude-1000/s/005083353011/scratchpad/v/bin/python3
    $P -B moves6.py --race noxling --part combo --check            (part: combo or skills)
    $P -B moves6.py --race noxling --part skills --sheet noxling_q --frames 0,8,16,24,30,33,40,60 --views side,game --px 215 --fov 62 --out ../../out/work/swarm/noxling_q.jpg
    $P -B moves6.py --race noxling --part combo --export           (at the very end, writes src/shared/Data/Clips6Noxling.luau)
Views: game (over the shoulder, what the player sees), side, front, back, left, top, threeq. LOOK at your sheets with Read
after every change; the check does not see an ugly pose. Mocap films (360p): `/mnt/e/scythe mocap.mp4`, `/mnt/e/spear mocap.mp4`,
`/mnt/e/oriental sword mocap.mp4`, `/mnt/e/dark samurai mocap.mp4`, `/mnt/e/hammer mocap.mp4`; the style he wants:
`tsb animations.mp4`, `hand fight animation clean example.mp4`, `animation example 1.mp4` in the repo root. Make contact sheets
with ffmpeg (`-ss .. -t .. -vf fps=8,scale=240:-2,tile=8x5 -frames:v 1`) into `art/out/work/swarm/<race>/`.

## Rules
1. TIMES ARE FIXED. The kit (`src/shared/Data/Kits/<race>.luau`) sets length and hit frames; `--check` prints WRONG TIMES when a clip
   misses them. 60 frames a second. Put `c.mark("hit1", f)`, `hit2`... on those frames, and carry over every other mark the old clip
   had (`marks = {}` in `src/shared/Data/Clips/<race>.luau`, seconds x 60). The weapon must be ON the target on the hit frame.
2. Read the kit's `about`, `shape`, `form` and timeline, and the effect functions in `src/client/KitFx/<race>.luau`: the motion has to
   mean what the ability does (a slam hits the ground, a line goes straight ahead, a dash travels). Do not copy the old clip; it was
   drawn for bending arms and is why this looked bad.
3. Blows: hips lead, weapon drags behind and overtakes at the hit, 2 to 5 frames for the fast part, arm and weapon in one line at the hit,
   front foot steps through, then the pose HOLDS and sinks before he recovers. Slow creeping wind-up. Light weapons are quicker and
   smaller in wind-up but stretch just as far.
4. One clean path per blow. No turning round the weapon's own length: `roll in 0.1 s` in the check stays under 50. No showy spins of the
   body in abilities unless the ability is a whirl by name; at most one full turn, with arm and weapon in one line.
5. The weapon never passes through the head or torso, never floats out of the fist. LA/RA/LL/RL misses in the check under about 0.9,
   `low` (body under the floor, floor is -3) not under -3.5. Two-handed weapons keep both fists on the handle (`grip` 1, `grip_at` is where
   the left fist is) except where a hand is thrown off on purpose.
6. Every clip starts and ends in HOME (`guard`). Combo hits 2 to 5 start from the held end pose of the one before
   (`c.start_from(previous(), frame)`), so the combo flows.
7. Tool facts: yaw positive = to his left; blade 0 = straight ahead, 180 behind; tilt up positive, over 90 = over the head to behind;
   the weapon points along -Z of the fist, its edge along Y. `sweep` drives the right hand and the hips; for a left hand or two weapons
   write keys with `left=`/`right=` (`fist(side, way, aim, push)`), or a sweep of your own built on `least_roll`.
8. `idle` is a loop (`loop=True`) of 120 to 180 frames, breathing, alive. `walk` is a loop of about 32 frames made with `stride`
   (import it from moves6 inside the function, look at hammer_walk) or on its own; the weapon is held up in front or at the side in a
   natural carry, never trailing behind. NO sprint: while running the weapon is sheathed, the lead does that.
9. Comments short and only where the why is not obvious. No em dashes.

Done means: check clean, every clip looked at in side and game view, exported. Report in under 200 words: what each clip does, what is still
weak, any request to the lead.
