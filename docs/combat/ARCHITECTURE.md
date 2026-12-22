# Combat animation architecture (Fae Lab)

Written 2026-12-22 against branch `combat-anim`, commit `ceab0b2`. Baseline: `~/.rokit/bin/lune run tests/run.luau`
gives 221 passed, 0 failed. Read from source, plus one rig measured in the open `FaeLab.rbxl` (Edit). Nothing was
playtested. Parts marked **new** do not exist yet. `Combat.client` means `src/client/Combat.client.luau`.

## 1. Verdict

- Keep the server hit code, the locomotion solver, the held weapons, the FX primitives and the lab.
- Add a joint-space clip player beside the current pose solver. Do not convert Blender clips into the `Swings` format:
  it only stores hand and foot targets, so elbow and knee direction, shoulders, head and wrist acting are lost.
- Three things block "looks good" today, whatever the clips look like:
  1. **Other players see no attacks.** `OtherPlayers.client.luau:47-59` only plays walks, with `calm = true`, and no
     remote tells clients that a move began. `Transform`, client-set attributes and local trails do not replicate.
  2. **The new loadout is refused.** `SkillTree.canUseMove` (`SkillTree.luau:266`) rejects any mana move that is not
     in the tree, and the tree needs 10 attacks per race (`tests/skilltree.spec.luau:134`).
  3. **Ultimates have no cooldown.** `Rules/Combat.luau:178` skips it because the meter does that job. Remove the
     meter without changing this line and ultimates can be spammed for mana alone.

## 2. What exists

### Data (`src/shared/Data`)

| File | Holds |
|---|---|
| `Moves.luau` | Server and client truth for each move: hit, `again`, open, duration, shape, mana, cooldown, effects. Type at :40, filled at :465-466 |
| `ComboTimings.luau` | Later combo swings, air, charge and bolt rows; combo order at :100 |
| `Attacks.luau` | 10 attacks per race (:85), generated from weapon swings plus a `form` (:893). `made` rows (:897) are written by hand in `Moves` |
| `Swings.luau`, `ComboPoses.luau`, `ChargePoses.luau` | Key poses as body, chest, hand and foot targets in studs. `JOINTS` (15) at `Swings.luau:31`, guards at :73 |
| `Poses.luau` | Old Euler-angle clips (Crescent, Cinderfall and so on); the only user is `Combat.client:15` |
| `Gaits.luau` | Idle, walk and run per weapon; `Gaits.of` at :1098 |
| `WeaponTypes.luau`, `HeldWeapons.luau` | 10 weapon types (one signature each for 9 races, plus blade); 41 held meshes, hand at 0, tip to -z |
| `Skills.luau`, `Trees.luau` | Skill tree built from `Attacks.rows` (`Skills.luau:153-181`) |

### Client: how a pose reaches the body

1. `Combat.client:672` runs in `RunService.PreSimulation`, after the Animator has written `Transform`.
2. `Rig.new` (`Rig.luau:32`) finds the 15 joints; it accepts `Motor6D` and `AnimationConstraint`.
3. `Locomotion:update` gives a base `Pose` (:704), `Rig.sample` (`Rig.luau:257`) gives the swing pose (:900).
4. `Rig.solve` (`Rig.luau:378`) runs two-bone IK and returns joint name to `Transform`.
5. `wear` (:644) writes `joint.Transform` and caps limb speed at 2200 degrees a second (:640).

Old `Poses` clips use a second path (:596-637, :922-939) that looks each joint up by name every frame. Combo swings are
joined by `begin` / `linked` (:348, :381). `Movement.client.luau:511-528` stops writing joints while the character
attribute `Attacking` is true, so the new layer must keep setting it (:460, :945).

### Rig (measured in the lab place)

- R15 with `AnimationConstraint` joints. Every attachment has identity rotation, so a joint's `Transform` rotation is
  simply the child part's rotation relative to its parent. Roblox makes these joints mandatory on 2027-02-18.
- `Wardrobe.luau:27-31` forces every player to the classic blocky body at scale 1. One Blender rig fits everyone.
- Floor is 3 studs below the `HumanoidRootPart` centre (`Rig.luau:24`; the measured chain gives the same).

| Joint | On parent (x, y) | On child (x, y) | Child size (x, y, z) |
|---|---|---|---|
| Root | 0, -1 | 0, -0.2 | LowerTorso 2, 0.4, 1 |
| Waist | 0, 0.2 | 0, -0.8 | UpperTorso 2, 1.6, 1 |
| Neck | 0, 0.8 | 0, -0.586 | Head 1.196, 1.203, 1.198 |
| Shoulder | ±1, 0.563 | ∓0.5, 0.394 | UpperArm 1, 1.169, 1 |
| Elbow | 0, -0.334 | 0, 0.259 | LowerArm 1, 1.052, 1 |
| Wrist | 0, -0.501 | 0, 0.125 | Hand 1, 0.3, 1 |
| Hip | ±0.5, -0.2 | 0, 0.421 | UpperLeg 1, 1.217, 1 |
| Knee | 0, -0.401 | 0, 0.379 | LowerLeg 1, 1.193, 1 |
| Ankle | 0, -0.547 | 0, 0.102 | Foot 1, 0.3, 1 |

Right is +x (upper sign). Do not reuse the numbers in `art/anims.py:15-38`: its arms are longer and its floor is -3.19.

### Server (`CombatService.luau`)

- `UseMove` (:150) receives only a move id. It checks profile, weapon, tree, combo membership (:169-176), mana (:191),
  ultimate meter (:195), then cooldown and busy time through `Combat.begin` (:199).
- It times hits itself (:429) and tests shapes around the replicated root (`Rules/Combat.luau:190`). It never trusts the
  client for hits or damage. Keep this.
- `HitFx` goes to all clients on each hit (:313). Client hit stop starts only when that arrives (`Combat.client:975-980`).
- **Stamina is client only**: `Movement.client.luau:101-125, 471-481`. The server cannot check it.
- **Dummies cannot react**: every part is anchored (:463-467), so joint `Transform` cannot move them, and
  `MobService.shove` skips them (`MobService.luau:390`).

### VFX

- `SkillFx.luau`: primitives (`neon`, `fade`, `sparks`, `mesh`, `flare`, `wisps`, `streaks`, `arc`, `ring`, `shock`,
  `hitStar`) and textures at :32. Blender meshes come through `FxMesh`; the lab rebuilds them from
  `CombatMeshes.luau`.
- `SkillForms.luau`: 13 forms for 9 elements, drawn from a `CFrame` only (`play` at :1128), so observers can use it.
  Its palette (:31) is local.
- Also `SwingFx` (combo hits), `Bolts` (projectile drawing), `ChargeFx` and `DamageNumbers`.
- `ShoulderCamera.luau`: `kick` and `setShake` (:13-19), random shake only. `Movement.client.luau:561` sets the field of
  view every frame, so a FOV punch written anywhere else is overwritten.
- Blade trails are made on the server (`CharacterService.luau:27`) and switched on locally (`Combat.client:320`).

### Tests

`tests/run.luau` runs each `tests/*.spec.luau`. Specs load shared modules by relative string path, so all new shared data
must be plain Luau: no `game`, `CFrame` or `Vector3` at load time. `weapon.spec.luau:44` already ties poses to move timing.

## 3. Proposed layout (all **new**)

```
art/combat/rig.py              shared Blender rig from the table above, with IK controls and weapon meshes
art/combat/export.py           bake, reduce keys, write the Luau clip file, print checks
art/combat/races/<race>.py     authors that race's clips                                   one per race
src/shared/Data/Clips/<race>.luau   generated joint data and marks, never hand-edited      one per race
src/shared/Data/Kits/<race>.luau    hand-written: combo, 4 skills, ultimate, timeline      one per race
src/client/KitFx/<race>.luau        that race's effect functions                           one per race
src/shared/Data/KitIndex.luau       static requires of the 9 kits; fill(Moves)             foundation, then frozen
src/shared/Data/ClipIndex.luau      static requires of the 9 clip files                    foundation, then frozen
src/shared/Rules/Clip.luau          pure decode, span lookup, mark lookup                  foundation
src/shared/Rules/Loadout.luau       which move is on which key, kit first, tree second     foundation
src/client/ClipPlayer.luau          samples, blends, masks, writes joints, fires events    foundation
src/client/Casts.luau               the one entry for "someone cast X", self or other      foundation
tests/clips.spec.luau, tests/kits.spec.luau                                                foundation
```

The foundation agent commits stubs for all 9 races in all three folders and both indexes first. After that a race agent
touches only its own four files. Do not name an index `Kits.luau` next to the folder `Kits`: Rojo would give both the
same instance name.

### Clip format (generated)

```lua
return {
	m1_1 = {
		length = 0.62, fps = 30,
		marks = { windup = 0.12, hit1 = 0.27, recover = 0.38 },
		-- flat { frame, qx, qy, qz, ... }, quaternion x 10000 with w >= 0 and worked out on load
		joints = { Waist = { 0, 120, -871, 0, 4, 310, -1420, 15 }, ... },
		-- flat { frame, x, y, z, ... }, studs x 1000, offset of the hips
		root = { 0, 0, -150, 0, 4, 0, -400, -300 },
	},
}
```

- **Easing is baked.** Author with Blender curves, bake at 30 fps (60 for clips under 0.4 s), then drop every key that
  slerp rebuilds within 0.4 degrees (0.01 studs for the root). Runtime only slerps between keys. This keeps overshoot
  and hold frames exact; a named ease per key cannot.
- Marks are Blender pose markers. Required: `hit1..hitN` and `recover`. Anything else is free for effects.
- Size estimate: 22 s of clips for one race is about 100 KB of source. That is a calculation, not a measurement. The
  exporter should fail above 180 KB, because script source is limited to about 200,000 characters.

### Blender export rules

- Roblox (x, y, z) = Blender (x, z, -y); the character faces Blender +Y. With `C` as that basis change, each part's
  rotation is `R = C * (pose_bone.matrix * bone.matrix_local^-1).rotation * C^-1`, in armature space.
- Joint value = `R_parent^-1 * R_child`. Root value = the LowerTorso rotation, plus the position offset of its joint.
- Bake after constraints, so IK feet and a left hand on the handle become plain rotations.
- Hold the real `HW_*` mesh in the RightHand bone with the offsets in `HeldWeapons.luau` and the grip in
  `ItemModel.luau:10`.
- Keep the hips within about 2 studs of the start. Travel is done by the kit, because hits are measured from the
  real root, not from the drawn body.
- First deliverable: a round trip of a T-pose and one 90 degree turn per joint, compared in the lab.

### Kit format (hand-written)

```lua
return {
	weapon = "greatsword",
	combo = { "cindren_m1_1", "cindren_m1_2", "cindren_m1_3", "cindren_m1_4" },
	slots = { Q = "cindren_q", E = "cindren_e", R = "cindren_r", C = "cindren_c", X = "cindren_x" },
	moves = {
		-- same fields as Moves.Move, plus stamina, finisher, clip and timeline
		cindren_m1_1 = {
			name = "...", clip = "m1_1", hit = 0.27, open = 0.38, duration = 0.62, cooldown = 0.38,
			multiplier = 1.1, stamina = 4, range = 12, shape = { kind = "arc" }, legs = "walk",
			timeline = {
				{ at = "windup", sound = "whoosh_heavy", trail = true },
				{ at = "hit1", fx = "cleave", shake = 0.5, stop = 0.09, push = 14 },
				{ at = "recover", trail = false },
			},
		},
	},
}
```

`at` is a mark name or seconds. Verbs: `fx`, `sound`, `trail`, `shake`, `fov`, `stop`, `push`, `leap`, `dash`. The server
reads only the `Moves` fields. `kits.spec` requires `hit` / `again` / `open` / `duration` to match the clip marks within
one frame, so animation and damage cannot drift apart. A kit without a clip still loads and falls back to a generic
swing, so skill design and animation can go on in parallel.

### Runtime

- `ClipPlayer.play(rig, clip, opts)` returns a handle; `step(dt, base, moving)` writes all 15 joints.
- **Blend in from a snapshot** of the last written transforms over 0.06 to 0.10 s. Do not lerp from
  `joint.Transform`: the Animator rewrites it each frame, so the pose pops towards the idle.
- **Skip the `wear` speed cap.** 2200 degrees a second is 37 degrees a frame at 60 fps and would soften fast clips. Still
  update `worn`, so the next `Swings` move starts from the right place.
- **Legs.** `legs = "clip"` for planted moves, `"walk"` for light M1s. For `"walk"` take Root, hips, knees and ankles
  from `Rig.solve(rig, base)` and correct the waist, so the chest keeps the clip's facing:
  `Waist = (walkRoot^-1 * clipRoot).Rotation * clipWaist`. Blend by `planted` as `stepping` does now (:664).
- **Blend out** over the last 0.14 s into the solved locomotion pose, joint by joint.
- **Events** fire when playback time crosses `at`, each once, also when a slow frame jumps over several. `cancel` must run
  the trail-off and FX clean-up.
- **Hit stop**: predict it at the hit mark with the shared `Combat.hits`, instead of waiting for `HitFx` (a full round
  trip late). Hold the clip, then play up to 1.25x until it matches the server clock. Damage numbers stay on `HitFx`.
- `Casts.play(caster, moveId, startedAt, isLocal)` runs clip and effects for anyone. Shake, FOV, hit stop and movement
  verbs run only when `isLocal`.

## 4. Hook points

| Where | Change |
|---|---|
| `Data/Moves.luau:466` | After `Attacks.fill(Moves)` add `KitIndex.fill(Moves)`. Add `stamina`, `finisher`, `clip` to the type (:40) |
| `CombatService.luau:161, 169-176` | Ask `Loadout.canUse` and `Loadout.combo` first, then the tree and `Weapon.combo` |
| `CombatService.luau:191-202` | Check and spend stamina together with mana |
| `CombatService.luau:114-125, 195, 204, 415-418` | Delete the ultimate meter and its hit counter |
| `CombatService.luau:217` | **New** remote `Cast`: after `Combat.begin` succeeds, send player, id, stage and server time to clients within 140 studs, except the caster |
| `CombatService.luau:218` | `combo` finisher also true for a kit move with `finisher` |
| `CombatService.luau:457-479` | Dummies: anchor only the root, let limbs move, so hit reactions can play |
| `Rules/Combat.luau:178` | Drop `and not move.ultimate`, so ultimates cool down |
| `Combat.client:144-167` | Register kit moves in the client move book |
| `Combat.client:415-424, 436, 496, 544, 1170-1183` | Same `Loadout` calls; no meter; add the stamina check |
| `Combat.client:1146-1156` | X box shows a cooldown like the others |
| `Combat.client:841-920` | If `move.clip`, step the `ClipPlayer` and return before the old swing, `impact` and `Poses` branches; keep `elapsed`, `open`, `queued`, `Attacking`, `Burden` |
| `Combat.client:348-358` | `begin` returns early when either move has a clip; the snapshot blend replaces it |
| `OtherPlayers.client.luau:60-66` | If the player has an active cast, step it over the walk; set `calm = false` for 3.5 s after |
| `ShoulderCamera.luau:13` | Add directional `punch` and a `hold(cf, time)` for ultimates; respect the `Shake` attribute (:125) |
| `Movement.client.luau:561` | Add a `FovKick` attribute to the sum |
| `Movement.client.luau:118` | Let combat spend from the same local bar |
| `SkillForms.luau:31` | Export `ELEMENTS` for the race FX files |
| `lab/client/LabPanel.client.luau:151` | List kit moves; add clip scrub, 0.25x speed and "play on dummy" for the reviewers |

The meter is also in `SkillTree.client.luau:1239, 1316`, `Balance.luau:13, 42`, `Status.luau:13-14, 68-74`, `status.spec.luau:34`.

## 5. Reuse, replace, leave

- **Reuse:** `Rig.new`, `Rig.solve`, `Locomotion`, `Gaits`, `Swings.guards`, `Combat.*` rules, `StatusService`, `Bolts`,
  `SkillFx`, `SkillForms`, `DamageNumbers`, `HeldWeapons`, `CombatAssets`, input binding (`Combat.client:522-563`).
- **Replaced by kits:** the M1 combo and the skill moves, for a race holding its own weapon.
- **Leave for now:** air attacks, hold charge, shield block, and borrowed weapons stay on `Swings`. The tree and the 90
  attacks stay in place but are bypassed for races with a kit, so old saves and tests keep working.
- **Delete later, with Jiro's yes:** `Poses.luau` and its path (`Combat.client:596-637, 921-939`).

## 6. Decisions to confirm

1. **Stamina authority.** Suggested: the server keeps its own ledger for move costs only (100, refills 32 a second after
   0.6 s, the values in `Movement.client.luau:123, 476`). It stops spam but does not see sprinting. Full authority means
   moving sprint, glide and dash stamina to the server, which is a larger job.
2. **Ultimate price.** The current row has cooldown 32 s and 40 mana (`Attacks.luau:61, 81`), written for a 90 s meter
   (`Status.luau:13`). Suggested start: 60 s, 60 mana, 40 stamina.
3. **Kits and the skill tree.** Bypassing it is right for the lab. How kits unlock in the real game is still open.

## 7. Order of work

1. Foundation, one agent, nothing in parallel: rig, exporter, round-trip test, `Clip`, `ClipPlayer`, `Loadout`, `Casts`,
   stubs, specs, meter removal, lab panel.
2. One pilot race end to end (Cindren: heavy weapon, two hands, fire). Fix the format while it is cheap.
3. Freeze the shared files. Eight race agents in parallel, four files each.
4. Shared changes go through the foundation agent only. Blender is a single live instance, so race agents run
   `blender --background` scripts or take turns.
5. Per clip: specs pass, 4-angle contact sheet, lab video at 1x and 0.25x, and a two-client run for the observer view.
