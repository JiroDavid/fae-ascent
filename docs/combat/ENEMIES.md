# Enemies: how they work and what a model needs

Kinds live in `src/shared/Data/Mobs.luau`. The server runs the fight (`Rules/Enemy.luau`, `Services/MobService.luau`),
every client builds and poses the bodies itself (`client/MobView.luau`). The server model holds only an invisible
`HumanoidRootPart` and a `Humanoid`, so bodies cost no network traffic.

An enemy without a model or without a clip still works: MobView draws a stand-in and moves it as a whole. Every clip
is optional and is picked up as soon as it is in the file. **Timing comes from `Mobs.luau`; the clip follows it.**

## 1. Files a model author writes (two per kind)

| File | Holds |
|---|---|
| `src/shared/Data/MobRigs/<kind>.luau` | parts and joints |
| `src/shared/Data/MobClips/<kind>.luau` | the clips, generated |

Meshes: add each to `src/shared/Data/CombatMeshes.luau` with `folder = "Mobs"`; they end up in
`ReplicatedStorage.Meshes.Mobs.<mesh name>`. Do not touch `MobRigIndex` or `MobClipIndex`.
No SurfaceAppearance on enemies (texture rate limit): one `TextureID` colour map, or plain colours.

### Rig

```lua
return {
	parts = {
		-- mesh is a name in Meshes.Mobs. Without one a plain block of this size and colour is drawn
		{ name = "LowerTorso", mesh = "oni_LowerTorso", size = { 2, 0.4, 1 }, color = { 120, 40, 44 } },
		-- turn: how the mesh sits in its part, degrees x y z, when the importer turned it
		{ name = "Head", mesh = "oni_Head", size = { 1.2, 1.2, 1.2 }, color = { 120, 40, 44 }, turn = { 0, 180, 0 } },
	},
	joints = {
		-- parents before children. The first one hangs on "HumanoidRootPart"
		{ name = "Root", part0 = "HumanoidRootPart", part1 = "LowerTorso", c0 = { 0, -1, 0 }, c1 = { 0, -0.2, 0 } },
		{ name = "Neck", part0 = "UpperTorso", part1 = "Head", c0 = { 0, 0.8, 0 }, c1 = { 0, -0.586, 0 } },
	},
	-- times everything above, so an R15 rig can be drawn at the size of an oni
	scale = 1.45,
	-- joints that bend when a blow lands, nearest the hips first
	flinch = { "Waist", "Neck" },
}
```

- `part.CFrame = parent.CFrame * c0 * Transform * c1^-1`, as in Motor6D. `c0` and `c1` are positions, optionally followed by
  three angles in degrees (x, y, z). Best to leave the angles out, as the player rig does.
- Forward is -z, right is +x, up is +y. The floor is `stand` studs (from `Mobs.luau`) under the root's middle, after scale.
- Every part is anchored and moved by script. No welds, Motor6Ds or bones.

### Joint names

| Kind | Joints |
|---|---|
| `oni`, `wendigo` | the 15 of R15: Root, Waist, Neck, Right/Left + Shoulder, Elbow, Wrist, Hip, Knee, Ankle. Weapon: `RightGrip`. Wendigo may add `Jaw` |
| `boar`, `wolf` | Root (hips), Spine, Neck, Head, Jaw, `FrontRight/FrontLeft/BackRight/BackLeft` + `Upper`, `Lower`, `Foot`; `Tail` (wolf also `Tail2`) |
| `slime` | Root (whole body, squash through `scale`), Top (upper half, leans and lags), Core (nucleus), RightEye, LeftEye |
| `spitter` | Root (bulb or roots), Stem1, Stem2, Head, `Petal1` to `Petal4`, `RightVine1/2`, `LeftVine1/2` |

Extra joints are fine. A joint a clip does not name stays at rest.

### Clips

The format of `Data/Clips/<race>.luau` (written by `art/combat/clip.py`, `C.text`), with any joint name:

```lua
return {
	attack_swing = {
		length = 1.6, fps = 60,
		marks = { release = 0.62, hit1 = 0.72, recover = 0.95 },
		joints = { Waist = "...", RightShoulder = "..." },	-- text, or flat { frame, qx, qy, qz, qw, ... } x 10000
		root = "...",						-- text, or flat { frame, x, y, z, ... } studs x 1000, before scale
		scale = { 0, 1000, 1000, 1000, 9, 1200, 700, 1200 },	-- optional, flat { frame, x, y, z, ... } x 1000: squash of all parts
	},
}
```

- **An attack clip has `length = duration` and `hit1`, `hit2` exactly on `hits` of `Mobs.luau`, `release` on `release`.**
  `tests/enemies.spec.luau` fails when they differ by more than one frame at 60. Ask before changing a time in `Mobs.luau`.
- **Do not draw travel into `root`** for attacks with `travel` or for reactions: the server moves the body. Keep the hips
  within 2 studs of standing (a leap may rise, that is only drawn).
- A charge (`sweep`) has no hit mark: it needs `release`, and `recover` at `sweep.to`. Loop the gallop inside the clip.
- `idle`, `walk` and `run` loop: the last key equals the first. `walk` and `run` need `stride` in marks: how many studs
  the body covers in one loop, so feet do not slide.

| Clip | Length | What |
|---|---|---|
| `idle`, `walk`, `run` | loops, 2-4 s, 0.8-1.2 s, 0.5-0.7 s | |
| `attack_<id>` | `duration` of the attack | wind up readable from behind the player, fast part 2-6 frames, clear settle |
| `hit_light_front`, `_back`, `_left`, `_right` | 0.35 s | **front = the blow came from the front**, the body snaps backwards. Contact pose by frame 2 |
| `hit_heavy_front`, `_back`, `_left`, `_right` | 0.8 s | staggers a step, on the spot: the server slides it |
| `stagger` | 0.8 s | used when a direction is missing and for a stun without a blow; the last frame can be held |
| `kneel` | 0.3 s, then held | dazed on one knee (animals: front legs folded). Opens a finisher |
| `launched` | 0.62 s | thrown up and over, lands on its back at the end. Draw the height in `root` (about 5 studs) |
| `slammed` | 0.14 s | driven into the ground, face down |
| `downed` | loop or one frame | lying, fits the end of `launched` |
| `rise` | 0.6 s | from `downed` back to `idle` |
| `pinned` | loop, 1 s | held on a blade during a finisher, until paired clips replace it |
| `death` | 0.9 s | falls and stays. The body then fades over 0.6 s into light |

### Attacks per kind (times in seconds)

| Kind | Attack | Style | Release | Hits | Length | Reads as |
|---|---|---|---|---|---|---|
| slime | `attack_bump` | melee | 0.58 | 0.70 | 1.5 | leans back, slaps forward |
| slime | `attack_pounce` | leap | 0.80 | 1.25 | 2.1 | squashes flat, jumps, lands on the target |
| oni | `attack_swing` | melee | 0.62 | 0.72 | 1.6 | wide club swing |
| oni | `attack_slam` | melee | 0.98 | 1.10 | 2.3 | overhead, both hands, the ground takes it |
| oni | `attack_charge` | charge | 0.90 | runs 0.90-1.75 | 2.6 | lowers the horns, runs, skids to a stop |
| boar | `attack_gore` | melee | 0.55 | 0.65 | 1.4 | hooks the tusks up |
| boar | `attack_charge` | charge | 1.00 | runs 1.00-1.90 | 3.0 | scrapes the ground, runs, turns round panting |
| wolf | `attack_bite` | melee | 0.42 | 0.52 | 1.1 | crouch, snap |
| wolf | `attack_lunge` | leap | 0.60 | 0.95 | 1.7 | sinks low, jumps at the throat |
| wendigo | `attack_claw` | melee | 0.55 | 0.65, 1.05 | 1.9 | right claw, left claw |
| wendigo | `attack_lunge` | leap | 0.80 | 1.25 | 2.3 | drops to all fours, leaps |
| spitter | `attack_spit` | ranged | 0.75 | 0.85 | 1.7 | swells, spits. The shot leaves from `Head` at 0.85 |
| spitter | `attack_lash` | melee | 0.60 | 0.72 | 1.7 | vines sweep all round |

## 2. The fight on the server

`Rules/Enemy.luau` is a pure state machine: `idle, chase, telegraph, strike, recover, stagger, kneel, launched, downed,
rise, pinned, leash, dead`. `MobService` is the only place that touches the engine: one Heartbeat runs everybody.

- **Damage frame.** Telegraph, strike and recover are one clip that began at `start` (server clock). The server hurts at
  `start + hit`; clients draw the clip at `serverNow - start`, so the drawn blow is on the same moment.
- **Turns** (`Rules/Turns.luau`): at most one light, one heavy and two ranged attacks are aimed at one player at a time,
  and their blows are at least 0.4 s apart. The others circle at `hold`.
- **Paths**: straight ahead while a body-wide cast to the goal is free, else `PathfindingService`, once a second at most.
- **Stance**: every blow adds impact. When `poise` is full the reaction of the blow plays, then `guard` seconds of rest in
  which nothing builds up. Below that the blow is only a flinch, drawn by the client. A stun never shortens the one
  that runs, and three seconds in all is what an enemy takes until it had 8 s without one. Bosses (`stun = 1`, `pull = 1`,
  `breaks = "kneel"`) take a stun as impact and go to one knee when the stance is gone.

- **A player who is hit** staggers 0.25 s (light) or 0.5 s (heavy), 1.0 s in all at most, then nothing staggers him for 1.5 s
  (`Rules/Hurt.luau`). The server only sends the number, the movement code decides what it stops.

## 3. What is sent

| Remote | To | Holds |
|---|---|---|
| `MobMove` (unreliable) | players within 170 studs, 10 times a second | buffer from `Rules/MobWire.luau`: id, place, facing, speed |
| `MobState` | the same | id, state, start, place, facing, blow direction, attack, travel |
| `MobShot` | the same | id, kind, attack, from, velocity, start |
| `Hurt` | the player who was hit | from, damage, light or heavy, seconds of stagger. `MobView` puts it in the attributes `HurtFrom`, `HurtBlow`, `HurtStagger` and last `HurtAt` (`os.clock()`) of the local player |

## 4. For other systems

- **Dodge roll:** `require(Services.PlayerGuard).provide(function(player, now) return true or false end)`. `now` is
  `workspace:GetServerTimeNow()`. Asked at the moment of each blow, before the shield. Without a provider nobody is protected.
- **Finishers:** `MobService.canFinish(model, player)`, `MobService.reserve(model, player, seconds)`,
  `MobService.release(model, player)`. A held enemy cannot act, slide or be finished by somebody else, and only
  the holder can kill it. It lets go by itself after `seconds`, or 0.5 s after the holder dies or leaves.
- **A new kind:** a row in `Mobs.luau`, stub files in both folders, a line in both indexes, and a place: a line in
  `MapLayout.hunts`, or a part `workspace.MobSpots.<kind>` (centre, half its width is the zone, attribute `Count` how many).
