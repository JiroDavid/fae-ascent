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
Clips too long for one script go on in `<kind>_2.luau`, `<kind>_3.luau`, which the first file joins (`art/mobs/skeleton.py`).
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
- Marks that set something off (`client/MobBeats.luau`), only for a kind whose `walk` has `step1`: `step1` left foot and
  `step2` right foot in `walk` and `run` (footfall, dust, a very small shake within 40 studs). `stroke1`, `stroke2` ... a
  bell, a tone higher each time, and a brighter `Heart`. `grab` tears the stone out, it lies in `RightHand` until the shot
  leaves at `hit1`. Dust under the fists needs no mark: it comes when `LeftHand` or `RightHand` goes into the ground.
- `phase3` holds every joint that `phase2` holds, because only the latest one is worn.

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
| `death` | 0.9 s | falls and stays. The body then fades over 0.6 s into light. `soft` kinds (slime) play it at double speed and are gone after 0.4 s |
| `roar` | bosses: `roar` of `Bosses.luau` | changes its phase. Nothing hurts it meanwhile, so it has to look like that |
| `roar2`, `roar3` | bosses: as long as `roar` | optional, the roar into that phase in place of `roar` |
| `sleep`, `wake` | bosses: loop; `wake` of `Bosses.luau` | lies there until its fight begins, then wakes up |
| `phase2`, `phase3` | bosses: loop | only the joints that look different from this phase on. They take the place of the same joints in every clip without the mark `own`, finishers included |
| `death_full` | bosses: `fall` of `Bosses.luau` | the whole death. The pay comes at the blow. `client/MobEnd.luau` takes the body over in the middle of it: the golem breaks into the pieces of his rig with the last stroke (1.36 s), the witch turns to dead wood and goes with the wind (1.75 s). With effects or motion turned down the golem only drops and the witch lies down and fades. How a piece falls is `Rules/Tumble.luau` |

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
| wolf | `attack_bite` | melee | 0.583 | 0.683 | 1.3 | crouch, snap |
| wolf | `attack_lunge` | leap | 0.60 | 0.95 | 1.7 | sinks low, jumps at the throat |
| wendigo | `attack_claw` | melee | 0.55 | 0.65, 1.05 | 1.9 | right claw, left claw |
| wendigo | `attack_lunge` | leap | 0.80 | 1.25 | 2.3 | drops to all fours, leaps |
| spitter | `attack_spit` | ranged | 0.75 | 0.85 | 1.7 | swells, spits. The shot leaves from `Head` at 0.85 |
| spitter | `attack_lash` | melee | 0.60 | 0.72 | 1.7 | vines sweep all round |
| slime | `attack_quake` | melee | 1.35 | 1.45 | 2.3 | holds squashed, bursts all round, 6.5 studs: walk out |
| boar | `attack_thrash` | melee | 0.75 | 0.85, 1.60 | 2.3 | tusks one way and back: guard both or get behind |
| wolf | `attack_feint` | melee | 1.25 | 1.35 | 2.1 | crouches and waits, then snaps: answer the snap |
| wendigo | `attack_quake` | melee | 1.40 | 1.50 | 2.5 | rears up and comes down, 10 studs all round: get out |
| spitter | `attack_volley` | ranged | 1.15 | 1.25, 1.85 | 2.8 | long swell, two seeds: guard twice or keep strafing |

The slime's quake, the wolf's feint and the wendigo's quake have clips of their own. The other two have none yet:
`clip = { of, knots }` in `Mobs.luau` plays another attack's clip at other speeds (`MobClip.warp`, going back in it winds
up again). A clip with the attack's own name takes over as soon as it is in the file.

**Bodies of a player's size** (`Enemy.small`: no boss, 6 studs tall at most, so slime, spitter, wolf, boar, bandit): a
heavy blow always slides them the whole way, and the last blow of a combo throws them down (`launched`, `downed`,
`rise`), even out of a stagger, once in `Enemy.FLOORED` seconds. Not while an armoured attack winds up or runs.

### Bosses

Both are built like any other kind: rig in `MobRigs/<kind>.luau`, clips in `MobClips/<kind>.luau` (empty stubs are there).
Besides the attacks they need `idle`, `walk`, `run`, `roar`, `kneel` (0.3 s, then held 4 to 5 s: the finisher starts here), `rise`,
`pinned` and `death`. No hit, stagger or launch clips: a boss only jerks (`flinch` joints) or goes to its knee. Both turn
slowly, so the back is seen a lot.

**`bramble_witch`**: 8.4 studs tall, radius 2, hips 4.2 above the ground (`stand`). R15 joints, `RightGrip` for the whip and a
chain `Whip1` to `Whip6` from it (straight at rest along -z of the hand, 30 studs long in all when it strikes); skirt or
roots as `Skirt1` to `Skirt4`. She fights from 15 studs away.

| Clip | Release | Hits | Length | Reads as |
|---|---|---|---|---|
| `attack_lash` | 0.75 | 0.85 | 1.7 | whip straight ahead, over the head, a lane 30 long and 4.4 wide |
| `attack_fan` | 1.05 | 1.20 | 2.3 | three lashes at once, 36 degrees apart: the whip splits. Phase 2 |
| `attack_coil` | 1.15 | 1.30 | 2.5 | whirls the whip round herself, safe closer than 7.5 studs |
| `attack_thorns` | 0.70 | 0.82 | 1.8 | thorns out of the ground round her feet, 9 studs |
| `attack_vault` | 0.95 | 1.45 | 2.6 | pulls herself through the air by the whip and lands. No travel in `root` |
| `attack_roots` | 1.10 | 1.20, 1.90, 2.60 | 3.4 | hand into the ground, one push for each burst |
| `attack_thicket` | 1.50 | 1.70 | 2.8 | both arms up, thorns grow all over the arena. Phase 2 opens with it |

**`thorn_golem`**: 17 studs tall, radius 5, hips 8.5 above the ground. R15 joints, long arms, and `ChestLeft`, `ChestRight` (two plates
that open to the sides) over a part `Heart` that hangs on `UpperTorso`. The heart is only seen while the chest is open.

| Clip | Release | Hits | Length | Reads as |
|---|---|---|---|---|
| `attack_sweep` | 0.85 | 1.00 | 2.2 | one arm from side to side, 150 degrees in front, 18 studs |
| `attack_pound` | 1.50 | 1.65 | 3.2 | both fists up at 0.6, **held there until 1.45**, then down 11 studs ahead |
| `attack_hammer` | 2.30 | 2.45 | 4.0 | begins as the pound, then one fist sinks and he waits before both fall: phase 3 |
| `attack_stomp` | 1.10 | 1.25 | 2.8 | one foot, the wave leaves on the blow |
| `attack_boulder` | 1.10 | 1.25 | 2.4 | tears a stone out of the ground, throws it. It leaves from `RightHand` |
| `attack_call` | 1.30 | 1.50 | 2.8 | shakes seeds off his back. Phase 2 opens with it |
| `attack_spines` | 1.25 | 1.40, 2.50 | 3.8 | both hands into the ground, six lanes, turns the wrists, six more |
| `attack_heart` | 5.00 | 5.20 | 7.0 | chest opens at 0.4 and glows brighter until 5.0, then it bursts. Phase 3 opens with it |

| `home_<act>` | loop, any length | what it does at home while nobody is near (`Data/HomeLife.luau`). Written in `art/mobs/home.py` |
| `up_<act>`, `up` | the `up` of its slot | from that pose to the ready stance the moment it notices somebody; `up` serves every act without its own |
| `leap` | 0.9 s | slime: over the edge of the spring and back. In the air from 0.3 to 0.78 s, the server moves it |

## 2. The fight on the server

`Rules/Enemy.luau` is a pure state machine: `idle, chase, telegraph, strike, recover, stagger, kneel, launched, downed,
rise, pinned, leash, dead`, and at home `busy, alert, leap`. `MobService` is the only place that touches the engine: one Heartbeat runs everybody.

- **Guard** (`Rules/Guard.luau`): every weapon has one. Shield: 20% gets through, perfect for 0.3 s, held as long as
  the key. The others let 40 to 60% through, are perfect for 0.18 to 0.22 s and hold 0.55 to 1 s. The client sends when
  it pressed and let go on the server clock, believed up to 0.1 s back; a blow that is not already perfectly guarded
  waits those 0.1 s for a press that is on its way. A perfect block dazes or, on a boss, takes a quarter of its stance.
- **Damage frame.** Telegraph, strike and recover are one clip that began at `start` (server clock). The server hurts at
  `start + hit`; clients draw the clip at `serverNow - start`, so the drawn blow is on the same moment.
- **Turns** (`Rules/Turns.luau`): at most one light, one heavy and two ranged attacks are aimed at one player at a time,
  and their blows are at least 0.4 s apart. The others circle at `hold`.
- **Paths**: straight ahead while a body-wide cast to the goal is free, else `PathfindingService`, once a second at most.
- **Edges** (`Rules/Footing.luau`): a drop of more than 4 studs or a step of more than 2 (half the hip height for the big
  ones) stops everybody like the shore does, measured over a short way so that a steep cliff counts too; the limit is about 58
  degrees. Leaps, charges and shoves end there. Who cannot be reached is waited for 2.5 s, then it goes home and is well
  again; after the first half second his blows glance off. One that is not in a fight leaves people on rocks alone.
- **Stance**: every blow adds impact. When `poise` is full the reaction of the blow plays, then `guard` seconds of rest in
  which nothing builds up. Below that the blow is only a flinch, drawn by the client. A stun never shortens the one
  that runs, and three seconds in all is what an enemy takes until it had 8 s without one. Bosses (`stun = 1`, `pull = 1`,
  `breaks = "kneel"`) take a stun as impact and go to one knee when the stance is gone, and stand 35% firmer after each time.
- **A blow that does nothing** (it roars or runs home, or somebody strikes a boss from outside of the arena) takes no health,
  sets no fire and heals nobody. `Deflect` goes to everybody close by: a pale plate, sparks back at the striker, the sound
  `deflect`, no number. The same goes for a blow at anything but a boss from where it would never answer (`Enemy.unfair`):
  further away than `keep`, 30 studs above or below it, or 6 past its leash and out of reach of its own blows. A burn that is
  already lit goes on.
- **One thing at a time.** A roll or a finisher drops what the running swing has not dealt yet (`Combat.interrupt`); a blow due
  within 0.1 s still lands, because an uneven connection brings the roll closer. What has left the hand keeps falling. A shield
  that comes during a swing goes up at its cancel point if the key is still held. A move, a roll, a finisher or the shield ends
  aim mode. `DodgeService.onRoll` and `FinisherService.onStart` tell `CombatService`.
- **Aimed shots** (`Enemy.pierce`) bring an enemy to its knee for 2 s, the same one every 18 s at most. A boss loses a tenth of
  its stance instead.
- **Movement** (`Services/MoveGuard`, `Rules/MoveCheck`): a small purse of studs per player that fills as fast as he can run.
  Whoever moves a player on the server calls `MoveGuard.allow(player)` right after: for a second only the new place and what can
  be reached from it count, because packets from the old one still arrive. Whoever lets him go further than running calls
  `MoveGuard.grant(player, studs, seconds, why)`. `DodgeService` passes on dashes, hops, glides and wall runs; a new move of
  `Rules/MoveWire` that is faster than a sprint needs a line in `MoveCheck.MOVES`. Who owes for a quarter of a second goes back
  to where he was before it began, and `[MoveGuard]` writes one line: when, where, how fast, what was granted and why.
  `tests/movesim.luau` plays every race, weapon and skill over bad connections; a new way to move belongs in there.

### At home

`Data/HomeLife.luau` lists for each home of `Data/Arenas` places to rest and slots: an act, its place and facing, the way in,
how long, how far it sees meanwhile and how long it takes to get up. `Rules/Den.luau` runs it, `MobService` only calls it.

- As many enemies as there are places to rest live there, out of the count of the field. One slot holds one enemy.
- `busy` counts as calm like `idle`: who is far from every player is not stepped at all. The act travels as `react` in
  `MobState`, nothing else is sent.
- Noticing somebody ends it at once: `alert` for the `up` seconds of the slot, then `chase`. `sight` in the slot is the share of
  the usual sight while it is busy, half of that behind its back. A sleeping wolf hears nobody further away than a quarter of it.
- A blow throws it out of the act like any other blow. Who is up in the spring first jumps out over the edge.
- `night` slots (howling) are only taken in the dark. `beat` keeps two clips in step: the slimes jump in turn.
- `HomeLife.slope`: in these acts the drawn body leans with the ground. `client/MobHome.luau` adds the drum, sparks, dirt and
  the blade of the wendigo from the marks of the clip.
- Moving a prop of a home means looking at its slot again: `tests/den.spec.luau` walks every way in and out against the
  colliders, but it does not see limbs.
- Lab: `workspace` attribute `LabHome` = `wolf/howl` (also `slime/play`, two of them), `LabHomeDeaf` = true so that nobody
  disturbs it, `LabHome` = `` ends it. Plain blocks stand in for the props.

### A boss fight

`Data/Bosses.luau` holds phases and what each attack asks of a player, `Rules/Boss.luau` runs it, the arena is the area of the
map in `MapLayout.hunts` (in the lab the marker).

- Asleep until somebody comes close or strikes it from inside. Each phase allows its own attacks and begins with a roar.
- No phase is skipped: a blow ends at the share where the next one begins (`Boss.most`), and nothing hurts it until that has
  begun. It gets up from its knee for it; only a finisher is played to its end first.
- Each player after the first adds 70% health and stance, the share of health stays. Whoever falls or leaves counts for 20 s more.
- Nobody alive inside for 6 s: it walks home, is well again and the next fight starts at phase 1.
- Paid is whoever did enough damage, or was inside for half of the fight and did some. Helpers it calls pay nothing.
- **Health bar:** `client/BossFeed.luau`, `BossFeed.current()` and `BossFeed.changed`.

- **A player who is hit** staggers 0.25 s (light) or 0.5 s (heavy), 1.0 s in all at most, then nothing staggers him for 1.5 s
  (`Rules/Hurt.luau`). The server only sends the number, the movement code decides what it stops.

## 3. What is sent

| Remote | To | Holds |
|---|---|---|
| `MobMove` (unreliable) | players within 170 studs, 10 times a second | buffer from `Rules/MobWire.luau`: id, place, facing, speed |
| `MobState` | the same | id, state, start, place, facing, blow direction, attack, travel |
| `MobShot` | the same | id, kind, attack, from, velocity, start |
| `MobHazard` | the same | patches (`patch`, id, places, radius, from, burst, stay), waves (`wave`, id, at, start, speed, reach), `clear` |
| `Deflect` | the same | model, where the blow came from, user id of the striker |
| `Hurt` | the player who was hit | from, damage, light or heavy, seconds of stagger. `MobView` puts it in the attributes `HurtFrom`, `HurtBlow`, `HurtStagger` and last `HurtAt` (`os.clock()`) of the local player |

## 4. For other systems

- **Dodge roll:** `require(Services.PlayerGuard).provide(function(player, now) return true or false end)`. `now` is
  `workspace:GetServerTimeNow()`. Asked at the moment of each blow, before the shield. Without a provider nobody is protected.
- **Finishers:** `MobService.canFinish(model, player)`, `MobService.reserve(model, player, seconds)`,
  `MobService.release(model, player)`. A held enemy cannot act, slide or be finished by somebody else, and only
  the holder can kill it. It lets go by itself after `seconds`, or 0.5 s after the holder dies or leaves.
- **A new kind:** a row in `Mobs.luau`, stub files in both folders, a line in both indexes, and a place: a line in
  `MapLayout.hunts`, or a part `workspace.MobSpots.<kind>` (centre, half its width is the zone, attribute `Count` how many).
