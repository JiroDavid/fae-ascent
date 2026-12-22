# Luau performance and leak audit (agent Q2, 2026-12-22)

Audit only: no code was changed. Scope: `src/client`, `src/server` (Services and init; Map builders run in Edit, not at
runtime), `src/shared`. Read with `docs/PERF.md`: client Luau is 0.18 ms per frame in Aster and 0.49 ms in Elderwood
while streaming, so nothing here moves the frame rate much. Rendering is the bottleneck. These items matter for hitches
while streaming, garbage collection spikes, long-session memory and server safety.

## Measured (Edit, 2026-12-22, through execute_luau)

- `workspace:GetDescendants()`: 503,572 instances in 70 ms; an `IsA` + `Name` pass over them took another 178 ms.
- Instance counts per root: ElderVibe 224,533, MoonVibe 130,087, ForgeVibe 81,846, ElderHarbour 17,218, MoonHarbour 14,957.
- NightGlow tracks this many instances (Glow/Paper/window-type neon parts plus outdoor PointLights): ElderVibe 10,755, MoonVibe 10,530,
  ForgeVibe 5,747, MoonHarbour 893, ElderHarbour 460. That is about 28,400 before the Aster `_Glow` meshes.
- FloraCull's `placed` table holds one entry per top-level plant or tree model: 7,230 + 3,054 + 1,310 + 299 + 341 = 12,234 in total
  (ElderVibe.Flora alone has 5,262 Models). 46,237 of the place's 46,269 Models use the Default ModelStreamingMode.
- `LookBlend.compute` (DayCycle, every render step): 14-16 us per call and about 5 KB of garbage per call, so about
  300 KB/s at 60 fps. `LookBlend.write` 1.8 us. A `SetAttribute` call with an unchanged value costs 0.19 us.
- Tags: Ladder 0 (Kit.luau adds them when it builds), NightLight 4, Spin 6.
- Not measured: anything in Play. Another agent held a Play session during this audit, so per-script profiler numbers come from
  `docs/PERF.md`. `Workspace.PlayerCharacterDestroyBehavior` cannot be read from execute_luau.

## Ranked findings

| # | Issue | Where | Why it matters | Fix | Risk | Est. gain |
|---|---|---|---|---|---|---|
| 1 | Five client scripts each scan and watch the same homeland roots for every streamed instance. LightShadows listens to **all of workspace** (`workspace.DescendantAdded` plus a full `workspace:GetDescendants()`). NightGlow, EmitterCull, InteriorView and Ambience (and FloraCull below High) each do a `GetDescendants` on the roots and keep a `DescendantAdded` listener on them. | LightShadows.client.luau:66-94, NightGlow.client.luau:179-228, EmitterCull.client.luau:56-72, InteriorView.client.luau:63-98, Ambience.client.luau:143-151, FloraCull.client.luau:95-117 | Every streamed-in part runs 5-6 Lua callbacks. PERF.md measured LightShadows 6.3, EmitterCull 5.0 and NightGlow 4.7 ms/s during the Elderwood stream-in, about 16 ms/s together. That cost lands in streaming bursts, which is when hitches happen. | Tag the instances once at build time (CollectionService: `StreetLamp`, `RoomLamp`, `CullEmitter`, `NightGlass`, `RoomInterior`). The tags replicate and are streaming-aware, so each script uses `GetTagged` plus `GetInstanceAddedSignal` and never sees untagged parts. A smaller change is one shared client `WorldIndex` module that scans once and sends each instance to its subscribers by class and name. | Low for visuals. Tagging is a place edit across all areas, so it needs coordination. | Most of the 16 ms/s during stream-in; join-time scans drop from 5-6 passes to one or none. |
| 2 | NightGlow walks **every** entry (about 28k) every 0.25 s, with `want ~= entry.on` checks, to find the few that cross the threshold. | NightGlow.client.luau:231-258 | About 113k table iterations a second all day, which is NightGlow's 0.7 ms/s in Aster and part of its 4.7 ms/s in Elderwood. | Keep the entries in an array sorted by `thr`. Each tick, only walk the band between the last `level` and the new one (binary search). Handle the Low `glowReach` case with a separate distance pass over lamp entries (`entry.at`), at a slower rate. Same output. | Low. Same switch points, but the change is not trivial. | Nearly all of NightGlow's steady-state cost. |
| 3 | FloraCull `placed` keeps one Vector3 per plant model and is never cleared. It holds strong references, so models that stream out cannot be garbage-collected. `home`/`cell.parts` are cleaned, `placed` is not. | FloraCull.client.luau:38-50, 99-108 | Only active at Medium/Low. The table is bounded by about 12k models if model containers persist, and grows with every stream cycle if they are recreated (O1 saw it grow). It also keeps destroyed instances alive. | In `DescendantRemoving`, when `d.Parent == folder` set `placed[d] = nil`. Or make it `setmetatable({}, { __mode = "k" })`. | None | Stops session memory growth at Medium/Low. |
| 4 | DayCycle allocates about 5 KB per frame: `base()` builds a new 30-field table, `graded()` uses `table.clone` per zone plus `{ "Ambient", "OutdoorAmbient" }` literals and `key .. "K"` concatenation (8 per zone), `weights()` builds new lists and `Vector3.new(1,0,1)` per zone, and `write()` builds two array literals per call. It also calls `SetAttribute("W" .. name)` for each zone plus five more attributes every frame. | LookBlend.luau:38-58, 131-179, 182-201, 302-316, 336; DayCycle.client.luau:113-121 | About 300 KB/s of garbage feeds GC pauses. The attribute writes run 10+ bridge calls per frame. | Hoist the constant arrays to module level. Precompute the `"…K"` keys and the `"W" .. name` strings. Reuse output tables. Run `SetAttribute` only on change, using the same cache as `put`. Design option: compute the look at 20-30 Hz and keep lightning `flash` per frame. | None for the hoists. The rate cap needs a visual check. | GC pressure down by most of 300 KB/s; DayCycle 2.2 ms/s to roughly half. |
| 5 | Movement does avoidable per-frame work. `inCombatZone` calls `require(...)` and builds `{ "meadow", "cloister" }` each frame (:94-103). The wall run creates `RaycastParams.new()` and a filter table each airborne frame (:379-382). The pose loop does **11 recursive `char:FindFirstChild(name, true)` calls per frame** while airborne, gliding or dashing (:476). `Stamina` and `Rush` attributes are set every frame (:430, :502). `GetTagged("Ladder")` allocates every frame while moving (:541). | Movement.client.luau | Allocation and recursive searches on the busiest path, all the time while the player is moving or in the air. Every `SetAttribute` change fires listeners (Hud reads both). | Require MapLayout once at the top and make the zone list a constant. Create one RaycastParams and set its filter in `rig()`. Cache the joint table per character, cleared on DescendantAdded of joints as Explore does. Write the attributes only when the rounded value changes. Keep a ladder set from tag signals. | None | Small (tens of us per frame), mostly less garbage. |
| 6 | Movement `rig()` runs up to three times per character (CharacterAdded, CharacterAppearanceLoaded, Outfit change). Each run adds 8 Attachments and 4 Trails to the hands and feet and never removes the earlier set. | Movement.client.luau:74-91, 516-529 | Disabled duplicate trails pile up on the character with each outfit change, for the life of the character. | Before adding, destroy any existing children named `MoveTrail`/`MoveA0`/`MoveA1` on each limb (name them first), or skip a limb that already has them. | None | Small leak removed |
| 7 | The camera wall check (`clearDistance`) casts with `RespectCanCollide = false`, so every decor mesh that is not collidable but still queryable (33,362 of them, PERF.md) is hit, added to the ignore list and cast again (up to 6 casts). Each pass also reassigns `FilterDescendantsInstances`, which copies the array into the engine. | ShoulderCamera.luau:74-102 | Up to 6 raycasts plus 6 filter copies per frame in dense streets (Elderwood flora, MoonVibe decor). | Set `RespectCanCollide = true`. The loop already skips CanCollide-false hits, so the result is identical with fewer casts. Keep the Transparency >= 0.9 skip for invisible colliders. | None (same result) | Up to 5 raycasts per frame in dense areas |
| 8 | Server remotes without rate limits: `Ready` calls `PlayerData.changed`, which sends the full profile to the client on every fire (an amplification vector). `ChangeLook` runs `ApplyDescriptionAsync` on each request (`busy` only stops overlaps), and `busy[player]` is never cleared if the player leaves mid-dress. | PlayerDataService.luau:110, CharacterService.luau:166-176, :91 | Exploiters can flood outbound bandwidth or the avatar web calls. A small Player-keyed leak. | Use `RateLimit.allow` (as DrinkService and SkillService do): Ready at 2 per 10 s, ChangeLook at 3 per 5 s. Clear `busy[player]` on PlayerRemoving. | None | Security and robustness |
| 9 | Server start: SeatService and DrinkService each scan all 503,572 workspace descendants without yielding (about 250 ms each by the Edit measurement). Both also keep permanent `workspace.DescendantAdded`/`DescendantRemoving` listeners that fire for every character part and every rebuild. | SeatService.luau:21-25, DrinkService.luau:156-171 | About 0.5 s on the server main thread before the first player can load, plus a constant per-instance cost later. Low priority because it happens before players arrive. | Tag `Counter` and Seat parts in the builders and use `GetTagged`, or slice the scans with `task.wait()` every 5,000. | Low | ~0.5 s server start |
| 10 | Ambience `glade` scan of ElderVibe has no `task.wait`, so at join it is one unsliced pass over everything streamed in. Its `glades` map is "kept for good", but a streamed-in emitter is a new instance, so the comment's reason does not hold and old emitters stay referenced. Only 2 Motes emitters exist, so the leak is tiny. | Ambience.client.luau:134-151 | One-frame hitch at join in Elderwood. | Yield every 5,000 like the other scanners. Remove entries in ElderVibe `DescendantRemoving`. | None | Join hitch removed |
| 11 | Per-frame allocations in otherwise cheap loops: AsterLife builds new `parts`/`cfs` tables each frame for BulkMoveTo (doves, sky lanterns); Ambience does the same for Moonmere lanterns; OtherPlayers calls `Players:GetPlayers()` each frame; Explore builds a `mover:update` options table each frame; NpcMotion `stepNamed` builds a fallback `manner` table per frame for NPCs without one (:318). | AsterLife.client.luau:309-345, Ambience.client.luau:159-171, OtherPlayers.client.luau:71, Explore.client.luau:75, NpcMotion.client.luau:318 | AsterLife is the top Aster script (2.27 ms/s). | Reuse module-level arrays with `table.clear`, as CrucibleSway already does. Make the fallback manner a constant. | None | Small, less garbage |
| 12 | Hud writes UI properties every frame even when unchanged: the edge tint colour and transparency, cursor visibility, and with quests off every chevron arm's `Transparency = 1`. | Hud.client.luau:523-664 | Unneeded writes can invalidate GUI layout each frame. Hud is 1.6-2.8 ms/s. | Write only on change. Skip the chevron loop when `goal` is nil and the chevrons are already hidden. | None | Small |
| 13 | LightShadows `nearest()` reads two properties for each of the ~4,331 lights (`where()`) every 0.4 s and allocates a `{ d, light }` table for each light in reach before sorting. | LightShadows.client.luau:143-187 | About 10k property reads a second. Fine today, and it scales with the light count. | Cache each light's position at `track()` (holders are anchored). Reuse a scratch array. | None | Small |
| 14 | RenderStepped is still used (the engine guidance prefers PreRender). | Weather.client.luau:66, PropSpin.client.luau:33, CrucibleSway.client.luau:108, DevFly.client.luau:66 | Discouraged API. Same timing as PreRender. | Rename to `RunService.PreRender`. | None | None (hygiene) |

### Checked and fine

- All per-frame connections are module-level in `StarterPlayerScripts.Client` (run once per session). No Heartbeat or
  RenderStep is connected inside CharacterAdded, so nothing stacks on respawn. `BindToRenderStep` is used for DayCycle and
  KairoCamera, which are meant to live for the session.
- The `char.DescendantAdded` hooks in Explore and OtherPlayers die with the character model. Confirm in Studio that
  `Workspace.PlayerCharacterDestroyBehavior` is Enabled (not readable from execute_luau). If it is not, old characters
  keep these connections.
- Named NPCs stream as Atomic models, so a re-streamed NPC is a new model that NpcMotion registers again. ChildRemoved
  clears the old one. Townsfolk are Persistent. NpcMotion casts about 200 rays a second for 32 walkers, which is fine.
- EmitterCull, NightGlow and LightShadows drop entries for instances that leave (DescendantRemoving or the `Parent` check).
  PropSpin uses tag signals.
- Tweens: every runtime `TweenService:Create` targets a part that Debris destroys, so no tween outlives its instance.
  Movement's wind lines create up to 60 parts and tweens a second while rushing. That is churn, not a leak (see design list).
- Server: PlayerDataService uses ProfileStore with `Cancel` and EndSession on leave, and per-player tables are cleared on
  PlayerRemoving. ForgeHazard runs a 0.5 s tick over players only. NpcRigService builds 53 rigs in batches of 8 with
  0.2 s gaps in a spawned thread and has no per-frame server loop. Combat, Mob and Status services are not required in the
  main place (`Features.Combat` false). In the lab, MobService uses one Heartbeat per mob, disconnected on Died, and its
  per-mob tables are cleared.
- Remotes in the main place: ProfileChanged, Ready, SetGraphics (rate-limited), ChooseRace (RateLimit 5/s), DrinkBuy
  (RateLimit 6/5 s, distance checked), ForgeKnock (server to client), ChangeLook. No remote is fired every frame.

## Safe quick fixes (no behaviour change)

1. FloraCull: clear `placed[top]` when a top-level model leaves, or make `placed` weak-keyed (#3). Status: applied 2026-12-22 (agent F1, 173d9e3): `placed[d] = nil` in DescendantRemoving when `d.Parent == folder`. Not weak-keyed: Instance userdata can be collected while the model lives, which would split a canopy from its trunk.
2. ShoulderCamera: `camParams.RespectCanCollide = true` (#7). Status: applied 2026-12-22 (173d9e3). Edit check over 2,000 random street rays in all homelands: 1,999 identical; the one difference was a ray where the old loop ran out of its 6 casts on decor and passed through a wall, now it stops at the wall.
3. LookBlend/DayCycle: hoist the constant arrays, precompute the `"…K"` and `"W" .. name` keys, call `SetAttribute` only on change (#4, first part). Status: applied 2026-12-22 (aee22ac). `tests/perf/lookblend_compare.luau <rev>` compares every write with an earlier commit: 222,256 looks (clock grid x zone spots x weather x High/Medium/Low/High) and 8.3M writes identical. `LookBlend.quality` gating untouched. Output tables are not reused (the rate cap and table reuse stay in the design list).
4. Movement: hoist the MapLayout require and the zone list, one RaycastParams, cache joints per character, write the Stamina/Rush attributes only on change, keep ladders from tag signals (#5). Status: applied 2026-12-22 (518eca4). Attributes compared exactly (no rounding, so Hud and the camera drift read the same values). Joint cache is cleared when any instance named like a joint joins or leaves the character.
5. Movement `rig()`: do not add a second set of trails to a character that already has them (#6). Status: applied 2026-12-22 (518eca4): trails and attachments are named MoveTrail/MoveA0/MoveA1 and a limb that has one is reused.
6. RateLimit on `Ready` and `ChangeLook`; clear `busy[player]` on leave (#8). Status: applied 2026-12-22 (85e6cba). Ready: asks before the save loads are free (no answer); after that 4 answers per 10 s, extra asks fold into one answer sent when the window frees, so no ask goes unanswered. ChangeLook: 1 per second. `busy` and the limit tables cleared on PlayerRemoving.
7. Ambience: yield in the ElderVibe scan and drop removed emitters (#10). Status: applied 2026-12-22 (1a1f793): yields every 5,000, skips emitters that left during the yield, and a leaving emitter gets its base Rate back before it is dropped. L1's Dark gating kept.
8. Reuse BulkMoveTo arrays in AsterLife and Ambience; constant fallback manner in NpcMotion (#11). Status: applied 2026-12-22 (1a1f793, 112afe8). NpcMotion also shares the talk gesture list. OtherPlayers and Explore not touched (not in this fix list).
9. Hud: write only on change, skip the chevron loop while hidden (#12). Status: applied 2026-12-22 (270ddf5): compare-then-write against the live property, so another writer can never be masked.
10. LightShadows: cache lamp positions, reuse a scratch array (#13). Status: partly applied 2026-12-22 (755906a): scratch list and pairs reused. Position cache skipped: holders are not guaranteed static (lights on script-moved props or on characters), so a cached position could change which lamps get shadows.
11. RenderStepped to PreRender in Weather, PropSpin, CrucibleSway, DevFly (#14). Status: applied 2026-12-22 (709b317).

Each one is local to one file. Verify with a Play smoke test (no errors, lamps switch at dusk, camera behaves near walls)
and one `shared.Perf.profile(10)` before and after in Elderwood.

## Needs a design decision

- **Tag-driven world scripts (#1).** Add CollectionService tags in the builders and/or Edit pass, then rewrite LightShadows,
  NightGlow, EmitterCull, InteriorView, FloraCull and Ambience to use tags. This is the biggest Luau gain (stream-in cost),
  but it touches every area's content and must be coordinated with the map agents.
- **NightGlow threshold bucketing (#2).** No visible change, but it rewrites the core loop. Worth doing together with #1.
- **DayCycle rate cap.** Compute the look at 20-30 Hz instead of every render step, keeping per-frame lightning. Needs a
  visual check at zone borders while flying fast.
- **Server-side tagging for SeatService and DrinkService (#9)**, the same tagging decision as #1.
- **Movement wind lines** (Movement.client.luau:507-512): up to 60 Part + Tween creations a second while rushing. A pooled
  set of 20 parts moved with BulkMoveTo would look the same. That is a rewrite of an effect, so it needs Jiro's eye.
- **Character Controller Library.** Movement drives `Humanoid.WalkSpeed` and `ChangeState(Climbing)`. Current engine guidance
  recommends the Character Controller Library for new games. That is a large post-release change, not a performance fix.
- **NPC pose culling** (PERF.md lever 11): skip `writePose` for rigs outside the camera frustum. It saves part of
  NpcMotion's 0.56-3.4 ms/s, but NPCs at the screen edge could visibly pop.
