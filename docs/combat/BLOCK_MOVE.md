# Movement for the block body: the brief

The owner sent `/mnt/e/MAX WIN ANIMATIONS.mp4` (6:50, 640x360, a movement system for a grey R6 body) with "use it to copy everything and make
my game look cooler". Sheets of one frame every 2 s: `art/out/work/maxwin/over_01..04.jpg`. It is a reference for what moves and how it feels. All
clips, code and sounds are our own; take no assets out of it. Study YOUR part of the film at 10 to 15 frames a second first:
`ffmpeg -ss START -t LEN -i "/mnt/e/MAX WIN ANIMATIONS.mp4" -vf "fps=12,scale=300:-2,tile=8x6" -frames:v 1 art/out/work/swarm/move_<you>/x.jpg`, then Read it.

    0:06 sprint, stamina bar in the world   0:14 tilt into the way he goes, 0:22 legs follow the velocity   0:30 a sound per ground, 0:40 dust per ground
    0:48 landing per ground   1:08 head follows the camera   1:18 smooth shoulder lock   1:32 crouch, 1:50 prone, 2:10 no room to stand
    2:36 prone on slopes   3:14 ladder   3:28 fall and land, camera shake   3:46 swimming   4:10 first person with a body   4:52 others too
    5:16 collision per stance   5:32 feet on stairs (IK)   5:56 others see it all   6:34 ragdoll on death

The owner's taste: snappy, weight and gravity, clean; "when a character runs, sheath the weapon" was loved. Fast game: nothing here may slow down input or
combat. Our R6-like body is the player's: `src/client/Body6.luau` (kind "r6", a real R6 character). Read its header, `finish`, `play`, `Layer`, `turn`, `leg`.

## Hooks that are ready
- **Clips**: `art/combat/r6/races6/move_<part>.py` with `CLIPS = {"land": f, ...}`, inside the name is `move_land` (`Six("move_land", None or "daggers", length, HOME)`).
  Tool: `moves6.py --race move --part <part> --check | --sheet move_land --frames .. | --export` writes `src/shared/Data/Clips6Move<Part>.luau`, which Body6 loads by itself.
  Whenever `MoveSampler.turns(rig, "land", t, weapon)` is asked for (own body and others), Body6 plays `move_land` at t instead of the converted old clip. SAME
  LENGTH and same marks as the old clip (`src/shared/Data/Clips/movement*.luau`, `MoveSet.luau`), because the code moves the root by the old clip's travel. Clips have
  no weapon: the tracks RW/LW are to be left out of the export (strip them in your own file, `pack` only writes the tracks in the frames) and Body6 puts the weapon in the fist or, for climbing, swimming, vaulting and so on, on his back.
  For something new call `Body6.play(rig, name, t)` every step while it lasts.
- **Layers**: `Body6.layer("BodyLean", function(at: Body6.Layer, pose) ... end)` changes the final pose of EVERY block body (own and others) on top of any clip.
  A layer module is `src/client/Body<Name>.luau`, required once from Movement.client. `Body6.turn(pose, torso, feet)` turns the torso properly.
- **A pose from outside**: `Body6.give(rig, pose)`.

## Rules
- You own the files named in your task. Hub files (`Movement.client`, `OtherPlayers.client`, `Body6`, `MoveSampler`, `Acts`, `Traversal`, `ShoulderCamera`, `MoveWire`, `Net`, server files)
  may be changed only where your feature hooks in, with few small Edit calls made right after reading that place again: eight others work in the same tree at the same time.
  Never rewrite, format or restore a hub file as a whole; no stylua on hub files (write in its style: tabs, 120 columns). At the end check with grep that your hooks are still there.
- Other players must see it too, unless it is only a camera thing. What the client says goes through the server with checks (MoveWire is the example), rate limited, never trusted.
- Physics that is felt (speed, jump, hitbox) stays as it is unless your task says so. The server's movement checks (grep MoveGuard) must not punish the new thing.
- No per-frame garbage or raycasts for bodies further than about 80 studs. Attribute `Effects` false on the player means no particles; `ShoulderCamera.steady()` means no camera movement.
- Rules that can be computed without Roblox go to `src/shared/Rules/<X>.luau` with a small `tests/<x>.spec.luau` (look at a small existing pair).
- No git, no Roblox Studio, no background processes, no uploads, no new models. Temporary files only in `art/out/work/swarm/move_<you>/`. Strict Luau, short comments only where the why is not obvious, no em dashes.
- Finish: `export PATH=$PATH:~/.rokit/bin; stylua <your own new files>; selene <changed files>; lune run tests/run.luau`. Others may break a test for a minute, judge yours.
- Keys Q E R C X 1 2 3 4 F G T V Z M J K and others are taken, see `src/shared/Data/Controls.luau`. F4 and F6 are never used.
Report under 200 words: what is there, which hub files and functions you touched, new Instances or remotes, what must be judged live and how to trigger it.
