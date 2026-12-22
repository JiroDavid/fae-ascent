# Performance: measuring, rules, baseline and plan

Written 2026-12-22 (agent P0) before any optimisation. Area agents follow this file.

## Hard rules for every optimisation change

1. No change may alter what the default (High, quality level 10) player sees beyond the noise floor of
   `tools/perf_diff.py` (gated metric under 1.5 percent at every affected spot, see "Visual regression").
2. Hitboxes stay accurate wherever a player can touch (memory `roblox-hitboxes-accurate`). Only change
   collision (`CanCollide`, `CollisionFidelity`, collider parts) on parts that already have `CanCollide = false`,
   or that no player can reach. Never touch the invisible `Collider` / `*Collider` parts (66,812 + 2,342 of them)
   except to leave them as they are.
3. Every change is reversible and idempotent: before writing a property, record the old value as an attribute
   on the part (`Perf_<Property>`, e.g. `Perf_CollisionFidelity = "Default"`), skip parts that already carry the
   attribute, and keep a revert snippet in the commit message or in `tests/perf/`. Deletions go to
   `ServerStorage.HomelandOld.PerfRemoved` (or an `.rbxm` export) first, never straight to nil.
4. Graphics reductions that do change the picture belong only to the player Performance Mode toggle (lever P1),
   never to the default.
5. Edits are made in Edit through `execute_luau` in chunks of about 5,000 instances with `task.wait()` between.

## How to measure

Harness: `tests/perf/` (`spots.json`, `capture.luau`, `pick_spots.luau`).

1. Take the play lock: `mkdir "/mnt/e/Roblox Games/anime-fighter/art/out/.play.lock"` (atomic; if it fails wait 30 s
   and retry; a lock older than 20 minutes may be removed). Hold it at most 12 minutes.
2. The Studio window must not be minimised. A minimised Studio renders nothing into `screen_capture` (flat grey
   image with only the top bar) and its frame and triangle numbers are meaningless (10.6M triangles reported at
   aster_06 while minimised, 2.1M once restored). Check with PowerShell `IsIconic` before a run. Also check
   `workspace.CurrentCamera.ViewportSize`: the reference set was captured at two sizes (see the manifest below)
   and an after image must be taken at the same viewport size as its before image.
3. Start Play, paste `tests/perf/capture.luau` once through `execute_luau` (datamodel `Client`). It installs
   `shared.Perf` with `go`, `measure`, `step`, `profile`, `scripts`, `reset`. Do not call
   `player.CharacterAdded:Wait()` in an execute_luau chunk: the character already exists and the call hangs for
   the full 300 s timeout.
4. First teleport into a homeland: `shared.Perf.go({cam=..., look=..., clock=13})`, then wait about 50-60 s for
   streaming and texture loading. Later spots in the same homeland need 4-6 s (`shared.Perf.step(id, cam, look,
   clock, 4)` does go + wait + measure and returns one summary line).
5. `screen_capture` with `datamodel_type = Client`, then copy the saved jpg from the tool-results path to
   `art/out/perf/after/<spot>.jpg` (day) or `<spot>_night.jpg` (clock 22).
6. `shared.Perf.reset()` (clears ClockOverride and WeatherOverride on workspace and Lighting, camera back to
   Custom, unanchors the character, shows the UI again), confirm the returned line, stop Play, `rmdir` the lock.

Notes on the numbers:
- Studio caps the client at 60 fps, so `avgMs` sits at 16.66 ms whenever the frame fits; read `RenderCPUFrameTime`
  and `RenderGPUFrameTime` (ms) and the draw-call count instead. A spot is over budget when avgMs rises above
  16.7 (aster_02: 25.3 ms average, 37.0 ms p99).
- SceneAnalysisService `Shadows` is spiky: the sun shadow map is cached and only some frames redraw it, so one
  sample can read 0 or 6M shadow triangles at the same spot. Take three samples and use the largest for shadows.
- Studio memory (`Stats:GetTotalMemoryUsageMb`, about 15.6 GB) is the whole Studio process with server and
  client in one, so it is not a client number. Use it only to compare before and after in the same session.
- The camera pin runs at RenderPriority Camera+60, after the game camera (`KairoCamera`, Camera+1) and DayCycle
  (Camera+2). Studio's assistant also resets a Scriptable camera to Custom after each `execute_luau`; the pin
  sets it back every frame.
- Client script CPU: `ScriptProfilerService` (`shared.Perf.profile(seconds)` in the slim harness) samples at
  1 kHz and attributes time to each script's top-level connection.

## Visual regression

Reference set: `art/out/perf/before/` (git-ignored, local only). `<spot>.jpg` is day (ClockOverride 13, weather
pinned `sunny`, FieldOfView 70, all ScreenGuis hidden), `<spot>_night.jpg` is ClockOverride 22.

Compare: `python3 tools/perf_diff.py art/out/perf/before/forge_01.jpg art/out/perf/after/forge_01.jpg`, or
`--dir art/out/perf/before art/out/perf/after` for a folder.

It prints the full-resolution mean absolute difference, the percent of pixels whose largest channel difference
is over 12/255, and the gated metric (both images box-downscaled by 4, pixels over 24/255). PASS is gated under
1.5 percent.

Noise floor (same spot, nothing changed, captured 3.5 s apart, aster_06 day, 1914x764):
- mean absolute difference 1.03, full-resolution over 12/255: **2.57 percent**, gated: **0.61 percent**.
- The full-resolution differences sit in the swaying terrain grass (rows 384-672 of the image: 2.4-6.7 percent
  per band) and the drifting clouds (top band 1.5 percent), which is why the full-resolution 12/255 test cannot
  be the pass test: it fails an unchanged pair.
- So: gated under 1.5 percent is a pass (about 2.5x the noise floor). Anything that fails, look at the diff by eye
  before arguing about it.

## Status of the reference set (2026-12-22)

23 of the 56 reference images exist (20 day, 3 night); the other 33 are `pending` in `tests/perf/spots.json`
(field `before`). The play lock was shared with R1, R2 and S1, so each session gave about 8 captures.
- Captured, day: aster_01-06, forge_01-07, elder_01/02/03/07, moon_01/02/07. Night: forge_01, forge_07, moon_01.
- Pending, day: aster_07/08, forge_08, elder_04/05/06/08, moon_03/04/05/06/08, dock_aster/elder/forge/moon,
  over_aster/forge/moon/elder. Pending, night: aster_01/02/03/07, forge_02/03, moon_02/03/07, elder_01/02/03/07.
- Viewport: aster_01-06, forge_01 and forge_07 are 1914x764; everything after 12:39 is 954x764 because the
  Studio window was moved to a half-width window by someone else. An after image must match its before size.
- **Stale after L1**: agent L1 is retuning dusk/sunset keyframes, stars, fireflies and the Forge haze and
  clouds. Every Forge reference and any reference at ClockOverride 17-20 must be re-captured after L1 lands
  (the coordinator triggers that re-baseline). Day 13 and night 22 references outside the Forge should hold,
  but re-check the night ones if L1 changes star or firefly gating (fireflies are in the night noise).
- Night noise floor (moon_01_night, 954x764, unchanged pair): mean 1.04, full-res 1.40 percent, gated
  **0.89 percent** (floating lanterns and fireflies). Day noise floor 0.61 percent gated. Threshold stays 1.5.

## BASELINE (Edit-mode counts, place as of 2026-12-22 11:30, before any optimisation)

Workspace: 503,572 instances. ServerStorage: 871,087 (of which `HomelandOld` backups 866,145).
ReplicatedStorage 145, ServerScriptService 233, StarterPlayer 48.

### BaseParts by area

| Area | BaseParts | Part | MeshPart | Wedge/Corner | Seat | CanCollide | CanQuery | CanTouch | CastShadow | Transp. 1 |
|---|---|---|---|---|---|---|---|---|---|---|
| Aster* (44 models) | 29,295 | 9,415 | 19,478 | 377 | 25 | 13,327 | 16,415 | 1,936 | 13,148 | 5,383 |
| ForgeVibe | 69,946 | 41,221 | 22,806 | 4,611 | 1,308 | 21,673 | 29,539 | 1,208 | 42,157 | 9,995 |
| ForgeCity | 121 | 72 | 27 | 0 | 22 | 86 | 90 | 22 | 121 | 90 |
| MoonVibe | 105,125 | 27,898 | 76,025 | 995 | 207 | 16,439 | 21,024 | 2,217 | 70,409 | 10,004 |
| MoonHarbour | 9,349 | 894 | 8,455 | 0 | 0 | 3,853 | 4,096 | 0 | 6,245 | 894 |
| ElderVibe | 185,676 | 67,718 | 114,127 | 3,183 | 648 | 59,725 | 77,433 | 2,415 | 99,093 | 53,078 |
| ElderHarbour | 11,442 | 3,240 | 8,202 | 0 | 0 | 5,852 | 6,574 | 0 | 6,336 | 3,068 |
| docks (AsterDocks, ElderwoodDock, ForgeDock, ElderwoodDockRoute) | 1,402 | 1,044 | 358 | 0 | 0 | 358 | 547 | 9 | 1,217 | 69 |
| LandFalls | 36 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 36 |
| **Total** | **412,392** + Terrain + SpawnLocation | 151,538 | 249,478 | 9,166 | 2,210 | 121,313 | 155,718 | 7,807 | 238,726 | 82,617 |

- Unions: 0. Unanchored parts: 0.
- Transparency 1 parts are mostly collision proxies: `Collider` Part 66,812, `Collider` Wedge 1,811,
  `TrunkCollider` 193, `HedgeCollider` 136, `Sec#_C#_#` MeshPart 2,143, plus Lamp holders 2,025, Seats 2,188,
  FrontKeep 829, NpcSpot 718. Fully invisible, non-collidable, childless leaves: 3,701 (markers used by scripts).
- CollisionFidelity (MeshParts): Default 244,955 (all areas), PreciseConvexDecomposition 4,523 (Aster 4,513,
  docks 9, ForgeCity 1). Box/Hull: 0. **Non-collidable MeshParts still on Default: 223,990**, of which
  CanQuery false and CanTouch false: 190,621; CanQuery true: 33,362.
- RenderFidelity: Automatic on all 249,478 MeshParts. DoubleSided: 60,129 MeshParts.
- Unique MeshIds: 16,261. 14,574 are used once (Aster's baked per-building meshes: about 13,600 singletons).
  1,806 ids in 530 groups share a name pattern and an identical MeshSize: likely the same mesh uploaded twice.
- CastShadow on visible parts: 232,278. Under 1 stud: 9,796; under 2 studs: 26,264; under 4 studs: 47,990;
  inside `Interior` folders: 25,785; Neon: 1,418.
- Lights: 4,331 PointLights (Aster 51, ForgeVibe 1,162, ForgeCity 6, MoonVibe 828, MoonHarbour 105,
  ElderVibe 2,121, ElderHarbour 40, docks 15, LandFalls 3), 0 with Shadows in Edit (LightShadows.client turns
  shadows on for the nearest 6 outdoor and 4 room lamps at runtime). 903 have Range over 20.
- ParticleEmitters 815 (ForgeVibe 616), Beams 536, Trails 0, Sounds in workspace 0, Decals 0, Textures 84,
  ProximityPrompts 1,027, Scripts in workspace 0 (all client behaviour lives in StarterPlayerScripts).
- SurfaceAppearances 32,263 sharing only 3 texture sets (15,516 / 12,055 / 4,692): textures are already deduped
  by asset id, nothing to gain from texture dedupe.
- Streaming: StreamingEnabled true, StreamingTargetRadius 2048, StreamingMinRadius 64, IntegrityMode
  PauseOutsideLoadedArea, StreamOutBehavior Opportunistic, ModelStreamingMode Default everywhere,
  LevelOfDetail Automatic on Aster models, SLIM only on ElderwoodDock and ForgeDock (homeland content sits in
  Folders, which cannot take LevelOfDetail).
- Lighting: GlobalShadows on, ShadowSoftness 0.13, Technology not readable from execute_luau (capability
  error), SunRays on (0.18), Bloom on (0.35, size 21.7, threshold 1.75), DepthOfField off, ColorCorrection on,
  Atmosphere density 0.27 haze 1.02 glare 0.43. DayCycle/LookBlend rewrite these every render step.
- Terrain: Decoration (grass) on, water wave 0.08.
- Runtime: 53 NPC rigs (21 named `Npcs`, 32 `Townsfolk`) plus the player, all with Humanoids.

### Per spot (Play, quality 10, Studio on Jiro's PC, 60 fps cap)

`avg`/`p99` are frame ms over 120 frames; triangles/draws from SceneAnalysisService; cpu/gpu are
`Stats.RenderCPUFrameTime` / `RenderGPUFrameTime` in ms; parts = BaseParts streamed in on the client.

| Spot | clock | avg ms | p99 ms | triangles | draws | opaque tris / draws | terrain tris / draws | shadow tris / draws | cpu | gpu | parts |
|---|---|---|---|---|---|---|---|---|---|---|---|
| aster_06 | 13 | 16.66 | 18.5 | 2,133,748 | 2,143 | 1,190,768 / 926 | 787,612 / 1,146 | 18,484 / 20 | 12.0 | 11.0 | 34,819 |
| aster_01 | 13 | 16.65 | 18.2 | 2,264,081 | 1,961 | 1,255,785 / 936 | 723,160 / 977 | 0 / 0 | 8.0 | 5.0 | 34,819 |
| **aster_02** | 13 | **25.26** | **36.98** | 4,355,827 | 2,997 | 3,330,995 / 1,822 | 779,330 / 1,053 | 107,192 / 71 | **25.0** | 9.0 | 34,819 |
| aster_03 | 13 | 17.64 | 22.6 | 1,583,931 | 1,521 | 680,870 / 405 | 798,768 / 1,087 | 0 / 0 | 13.0 | 5.0 | 34,819 |
| aster_04 | 13 | 16.83 | 19.5 | 1,632,926 | 1,619 | 759,616 / 514 | 771,484 / 1,057 | 18,436 / 20 | 13.0 | 5.0 | 34,819 |
| aster_05 | 13 | 16.66 | 20.5 | 2,053,819 | 1,759 | 1,223,999 / 760 | 665,030 / 933 | 797 / 15 | 9.0 | 6.0 | 34,819 |
| forge_01 | 13 | 16.67 | 19.0 | 1,400,314 | 1,213 | 704,056 / 188 | 654,278 / 945 | 39,390 / 36 | 11.1 | 7.3 | 76,745 |
| forge_02 | 13 | 17.10 | 21.6 | 1,349,607 | 1,170 | 373,486 / 182 | 516,596 / 774 | 456,663 / 176 | 13.7 | 10.5 | 74,649 |
| forge_03 | 13 | 16.67 | 19.4 | 436,610 | 634 | 124,794 / 121 | 310,046 / 486 | 0 / 0 | 11.3 | 2.8 | 74,649 |
| forge_04 | 13 | 16.66 | 19.4 | 1,570,990 | 1,402 | 975,063 / 457 | 593,374 / 896 | 0 / 0 | 13.2 | 6.6 | 74,649 |
| forge_05 | 13 | 16.82 | 21.9 | 3,946,939 | 1,239 | 68,280 / 66 | 128,546 / 226 | **3,747,965 / 905** | 11.9 | 7.9 | 74,649 |
| forge_06 | 13 | 17.89 | 33.1 | 509,020 | 514 | 285,632 / 172 | 155,854 / 265 | 65,632 / 48 | 16.4 | 4.5 | 74,649 |
| forge_07 | 13 | 16.66 | 18.3 | 11,327,406 | 2,601 | 5,027,960 / 815 | 338,118 / 590 | **5,958,517 / 1,146** | 15.0 | 11.8 | 74,650 |
| elder_01 | 13 | 16.66 | 19.4 | 892,747 | 843 | 431,276 / 160 | 442,464 / 658 | 0 / 0 | 15.3 | 4.1 | 201,089 |
| elder_02 | 13 | 16.66 | 19.6 | 976,166 | 528 | 629,694 / 163 | 134,730 / 233 | 162,806 / 109 | 12.4 | 5.7 | 201,089 |
| **elder_03** | 13 | **27.10** | **33.68** | **14,547,753** | **3,985** | 14,109,868 / 3,539 | 174,932 / 324 | 149,053 / 57 | **27.0** | **18.6** | 201,089 |
| **elder_07** | 13 | **21.21** | 25.5 | 14,262,586 | 3,687 | 13,940,604 / 3,166 | 243,568 / 435 | 0 / 0 | 19.1 | 15.2 | 201,089 |
| moon_01 | 13 | 16.66 | 19.3 | 1,103,028 | 979 | 409,380 / 132 | 553,764 / 805 | 0 / 0 | 8.7 | 3.7 | 118,132 |
| moon_02 | 13 | 16.56 | 20.3 | 543,212 | 627 | 111,836 / 81 | 291,152 / 518 | 0 / 0 | 12.5 | 3.7 | 119,420 |
| **moon_07** | 13 | **18.58** | 31.4 | 12,427,302 | 2,272 | 11,551,912 / 1,083 | 625,946 / 1,009 | 0 / 0 | 17.3 | 10.0 | 119,420 |
| forge_01 | 22 | 16.67 | 19.2 | 5,274,797 | 1,606 | 591,262 / 184 | 542,094 / 789 | **4,138,803 / 585** | 9.8 | 5.6 | 74,649 |
| forge_07 | 22 | 16.66 | 19.7 | 3,862,303 | 1,175 | 3,619,214 / 712 | 240,478 / 423 | 0 / 0 | 11.8 | 4.2 | 74,649 |
| moon_01 | 22 | 16.68 | 18.2 | 6,356,563 | 1,839 | 409,428 / 143 | 487,630 / 719 | **5,319,253 / 934** | 11.8 | 8.8 | 119,420 |

Headlines: the worst views are the Elderwood forest views (elder_03 27.1 ms, 37 fps; 14.5M triangles; 3,985
draws) and the Aster wall/skyline view (aster_02 25.3 ms, 40 fps, CPU-bound at 25 ms with 1,822 opaque draws
of unique baked meshes). The shadow pass is the biggest single hidden cost: up to 6.0M triangles and 1,146
draws by day in the Forge (forge_05 renders 3.7M shadow triangles while its visible opaque pass is 68k) and
4-5M by night from the lamp cube shadows. Terrain is 30-55 percent of draw calls in most street views (up to
1,146). Shadow numbers are spiky (cached shadow maps), so single samples under-read.

Studio-process memory at aster_01 (server and client together): 15,585 MB total; BaseParts 4,804, Navigation
678, TerrainVoxels 790, Instances 617, Signals 332, LuaHeap 845, GraphicsTerrain 143, GraphicsTexture 103,
GraphicsParts 90, GraphicsMeshParts 69.

Indicative attribution at elder_03 (client-side removal of one ElderVibe folder at a time, opaque pass; later
removals in the same run read higher than base because occlusion culling shifted, so only the first two are
trustworthy): `ElderVibe.Trees` removed = -4.9M triangles, -49 draws; `ElderVibe.Flora` removed = -0.58M
triangles, **-2,600 draws**. Trees: 9,526 meshes on 22 MeshIds of 200-3,184 triangles each (12.2M triangles if
all drawn). Flora: 18,223 meshes on 58 MeshIds but 1,089 distinct mesh + material + colour + texture combos and
7,619 SurfaceAppearances, which is why it batches so badly.

### Client scripts (Play)

Luau heap, all client scripts: 11.36 MB. Top 20: MapLayout 3,064 KB, Hud 1,076, Swings 875, NpcMotion 375,
Gaits 300, Skills 286, Moves 250, NpcManners 237, FreecamScript 213, NightGlow 183, SkillTree 169, Combat 124,
ComboPoses 123, NpcTownsfolk 120, SkillForms 112, Attacks 107, Animate 97, Town 89, Poses 77, LookZones 77.

Per-frame CPU (ScriptProfilerService, 1 kHz, 10 s), ms of CPU per second of play:
- Aster (settled): AsterLife 2.27, DayCycle 2.16, Hud 1.57, EmitterCull 1.11, Waypoints 0.87, NightGlow 0.71,
  NpcMotion 0.56, LightShadows 0.41, CrucibleSway 0.35, InteriorView 0.20, Ambience 0.16, Weather 0.15. Game
  scripts together about 10.5 ms/s = **0.18 ms per frame**.
- Elderwood (while streaming in): LightShadows 6.30, EmitterCull 4.98, NightGlow 4.65, NpcMotion 3.39, Explore
  2.93, Hud 2.80, DayCycle 2.62, Waypoints 1.95. About 29.6 ms/s = **0.49 ms per frame**.

Every-frame client scripts: DayCycle (BindToRenderStep Camera+2: LookBlend lighting blend), Combat KairoCamera
(Camera+1: zoom, shoulder offset, wall raycasts; being moved out by R1, Explore now binds its own step),
AsterLife, Ambience, Hud, Waypoints, XpOrbs, StatusFx (PreRender), Movement (PreSimulation x2 + PreRender),
NpcMotion (PreSimulation: 53 rigs, full rate under 60 studs, half rate 60-110, town walkers every 10th tick past
400 studs), OtherPlayers (PreSimulation), EmitterCull (Heartbeat, 600 emitters per tick, reach 140/260 studs),
LightShadows (Heartbeat, nearest 6 outdoor + 4 room lamps shadowed), NightGlow (Heartbeat, 500 flips per tick),
InteriorView, NpcTalk, Drinks (Heartbeat), CrucibleSway, PropSpin, Weather, DevFly (RenderStepped).
Scripts are not the bottleneck: rendering is (render CPU 8-27 ms, GPU 3-19 ms against 0.2-0.5 ms of Luau).

## RANKED PLAN

Gain estimates come from the table above; "visual risk" is at the default High setting. Owners: A = Aster
agent, F = Forge, M = Moonmere (+MoonHarbour), E = Elderwood (+ElderHarbour), D = docks/LandFalls (any one of
them), C = one central agent, P = Performance Mode agent. Every write records the old value first:
`if part:GetAttribute("Perf_X") == nil then part:SetAttribute("Perf_X", oldValue) end` and reverts with the
matching snippet. Run a before/after capture of every reference spot in the area plus one interior per area
(interior spots are not in the set yet: add `<area>_int_01` to spots.json with a fresh before first).

1. **Sun and lamp shadow casters (A, F, M, E).** Evidence: shadow pass 3.7-6.0M triangles and 905-1,146 draws
   by day in the Forge, 4.1-5.3M by night (lamp cube shadows), while visible geometry at forge_05 is 68k.
   232,278 visible parts cast shadows. Safe subset, in this order, each followed by the area captures:
   (a) parts whose every face is covered by other geometry or buried in terrain/rock (find with 6-direction
   raycasts against a box grid like `pick_spots.luau`; CastShadow off); (b) parts under 1 stud (9,796; then
   under 2 studs, 26,264, only if (b) passes); (c) parts inside `Interior` folders (25,785): sun shadows there
   fall inside the roof's shadow, but room lamps cast them when LightShadows turns lamp shadows on, so capture
   one interior at night before and after. Never touch characters, NPCs, trees' trunks or anything larger
   than 4 studs. Estimated gain: 20-40 percent of the shadow pass (1-2M triangles, 200-450 draws at the worst
   Forge and night spots). Visual risk: low.
2. **Performance Mode toggle (P).** A Settings switch (default off, saved per player when saves exist) that
   only the client applies: GlobalShadows off (removes the whole shadow pass, up to 6M triangles), LightShadows
   NEAREST and ROOMS to 0, Bloom and SunRays off, EmitterCull reach 140/260 to 70/130, NightGlow lights only
   within 120 studs, `ElderVibe.Flora`/`LeafDensity` and other small decor hidden beyond about 80 studs
   (LocalTransparencyModifier or a client-side parent swap; Flora alone is 2,600 draws at elder_03), NpcMotion
   pose rate halved, Terrain.Decoration off if scriptable at runtime (verify first). DayCycle/LookBlend write
   Bloom, SunRays and Atmosphere every render step, so the toggle has to go through `LookBlend.write`, not set
   Lighting once. Estimated gain: elder_03 from 27.1 ms to about 16.7 ms (CPU-bound on draws: -2,600 Flora
   draws of 3,985, plus no shadows). Visual risk: it is meant to change the picture, so only when on.
3. **Flora batching (E, then M).** 18,223 Flora meshes use 58 MeshIds but 1,089 mesh + material + colour +
   texture combos and 7,619 SurfaceAppearances (only 3 distinct texture sets in the whole place). Experiment in
   a Play client first: for one Flora kind, make its instances share one property set and measure draws at
   elder_03. Then, in Edit, merge only combos that look the same (identical SurfaceAppearance maps, colours
   equal within 2/255, same DoubleSided). Estimated gain: up to 2,600 draws at Elderwood forest views (65
   percent of elder_03's opaque draws). Visual risk: low if limited to identical-looking combos.
4. **CollisionFidelity Box on non-collidable meshes (A, F, M, E, D).** 190,621 MeshParts have CanCollide,
   CanQuery and CanTouch all false yet keep Default (convex decomposition) collision data in memory (Roblox
   docs: "the collision geometry is still stored in memory"). Set `CollisionFidelity = Box` only where all
   three are false; record `Perf_CollisionFidelity`. No visual change, no hitbox change (nothing can touch
   them). Gain: physics memory and streaming/join time; measure `PhysicsParts`/`PhysicsCollision` memory tags
   and join time before and after in one session. Visual risk: none.
5. **Backups out of the place (C, needs Jiro's OK).** `ServerStorage.HomelandOld` is 866,145 instances, 63
   percent of the place's 1.37M. Export it to `art/backups/HomelandOld_2026-12-22.rbxm` (or a separate backups
   place), confirm the file opens, then remove it from the place. Gain: server memory, place size, Studio
   load/save and Play start time. Visual risk: none. Agents now park removals in HomelandOld, so agree a new
   backup location with Jiro first.
6. **Duplicate mesh uploads (C).** 1,806 MeshIds in 530 groups share a name pattern and an exact MeshSize.
   For each group, load the meshes with `AssetService:CreateEditableMeshAsync` and compare vertex counts and
   positions; where identical, point every MeshPart at one id (record `Perf_MeshId`). Identical geometry
   becomes instanced (fewer draws) and loads once. Visual risk: none when the geometry check passes.
7. **SLIM for Aster and the homelands (C, needs Jiro).** Aster draws 1,822 opaque draws at aster_02 from about
   13,600 single-use baked building meshes, which cannot instance. `Model.LevelOfDetail = SLIM` on static
   building models renders cheap stand-ins at distance. Needs a published place with Team Create on and the
   SLIM beta (only Jiro can enable). Homeland content sits in Folders: wrap static groups in Models first (check
   scripts that look them up by class). Visual risk: low (distant stand-ins), verify with aster_02/forge_07/
   moon_07/elder_07 captures.
8. **Terrain draw calls (C, investigate first).** Terrain is 226-1,146 draws per view, often the largest group
   (aster_06: 1,146 of 2,143). Find voxels nobody can see (under buildings, inside rock, deep sea floor) with
   `Terrain:ReadVoxels` against the part grid, and measure whether clearing a test block lowers terrain draws at
   a reference spot before doing more. Visual risk: medium until proven; never change visible terrain.
9. **CanQuery and CanTouch off on decor (A, F, M, E).** 33,362 non-collidable MeshParts still CanQuery true,
   7,807 parts CanTouch true. Turn CanQuery off on non-collidable decor (then Box, lever 4) and CanTouch off on
   static parts no script listens to (keep Seats, ForgeHazard, quest/trigger parts; grep `Touched` in src).
   Camera wall checks only test CanCollide parts, so the camera is unaffected; ProximityPrompt line of sight
   becomes more permissive through decor. Gain: small CPU in raycasts and broadphase. Visual risk: none.
10. **DoubleSided per asset (A, F, M, E).** 60,129 MeshParts are DoubleSided (Flora 10,459, Trees 7,623,
    MoonVibe 20,175). Turning it off halves rasterised faces for closed meshes but opens holes on open ones.
    Only per MeshId, only where the before/after capture passes. GPU gain at elder_03/07 (GPU 15-19 ms).
    Visual risk: medium.
11. **Per-frame scripts (owner of each script).** Total 0.18-0.49 ms per frame. Options: NpcMotion skips
    writePose for rigs outside the camera frustum; LightShadows/EmitterCull/NightGlow batch their
    DescendantAdded work while streaming (16 ms/s together in Elderwood during stream-in). Gain under 0.2 ms per
    frame. Visual risk: none.

Not recommended: lowering StreamingTargetRadius (2048) or raising StreamingMinRadius, because distant islands
are part of the view (the world tree is visible from Aster) and the server setting cannot differ per player;
removing invisible markers (NpcSpot, FrontKeep, Seats are used by scripts); changing collidable Collider parts.

## Not measured

- True uncapped frame rate: Studio holds 60 fps, so gains under the cap only show in render CPU/GPU ms and
  draw counts. A Roblox player client or MicroProfiler (LibMP) session would give real numbers.
- Client-only memory: Studio reports one process for server and client.
- Lighting.Technology (not readable from execute_luau).
- Per-mesh triangle cost in view: SceneAnalysisService only reports per pass; folder removal attribution is
  unstable after the first removal (occlusion changes).
- Physics memory saved by lever 4: can only be measured after the change.
- 33 of 56 reference images (see Status above), docks and overviews entirely.

## Performance Mode: the Graphics setting (lever 2, agent O1, 2026-12-22)

Menu (I) > Settings > Graphics: **High / Medium / Low**. High is the default and the game as designed. It replaces the
old "High quality graphics" toggle, which switched every PostEffect and every ParticleEmitter by hand and fought
DayCycle and EmitterCull. Client only; nothing on the server, no geometry or collision touched.

- Presets: `src/shared/Rules/Graphics.luau` (the High values are the constants the scripts used before).
- State: `src/client/GraphicsMode.luau`. The player attribute `Graphics` ("High", "Medium", "Low") is the switch:
  the menu writes it, GraphicsMode listens and tells LookBlend and the scripts. It lasts the session (respawns
  included). It is not saved across sessions: the profile has no settings field and this pass did not touch the
  server. To save it, add `settings.graphics` to the account in PlayerDataService and a validated remote that writes
  `Graphics.parse(value)`; the client already restores whatever the attribute holds on join.
- Lighting goes through the single write path: `LookBlend.quality` (nil at High). At High `LookBlend.write` writes
  exactly what it wrote before (checked: 1,440 clock x position x weather cases, write log identical to e51a8f3).

| | High | Medium | Low |
|---|---|---|---|
| Sun shadows (GlobalShadows) | on | on | off |
| Bloom | as day cycle | intensity x0.6 | off |
| SunRays | on | on | off |
| Stars | on | on | off |
| ColorCorrection, Atmosphere, water, clouds | unchanged | unchanged | unchanged |
| Shadowed street lamps (LightShadows) | nearest 6 within 70 | nearest 3 within 45 | none |
| Room lamps | 4, lit from outside with shadows | same | 2, only while inside their building, no shadows |
| Emitter reach (EmitterCull) | 140 / 260 | 105 / 195 | 70 / 130 |
| Fireflies (camera + Elderwood glades) | on | on | off |
| Street lamp PointLights (NightGlow) | all | all | within 120 studs (glowing parts stay lit) |
| Foliage: Flora, LeafDensity, Greenery, Meadow (FloraCull) | all | hidden past 160 | hidden past 80 |
| Trees folders | all | all | hidden past 260 |
| NPC poses (NpcMotion) | full under 60, half to 110 | same | full under 30, half to 70; far walkers every 20th tick |

FloraCull hides with `LocalTransparencyModifier` per 48-stud ground cell (whole plant per cell, 10-stud hysteresis)
and switches off the lights of hidden plants (492 glowing-mushroom lights in Elderwood Flora; no other script owns
their Enabled), restoring each light's own value when the cell shows; it scans nothing until a lower level is first
chosen. Not possible from a LocalScript: `Terrain.Decoration` (write
needs the PluginOrOpenCloud capability), `Lighting.Technology`. Atmosphere has no cheaper mode, so it is unchanged.
Roblox's own graphics slider is only read (`GraphicsMode.robloxLevel`), never set.

Measured in Play (954x764, clock 13, sunny, 120 frames; avg is capped at 60 fps in Studio, so read cpu/gpu/draws):

| Spot | Level | render CPU ms | render GPU ms | triangles | draws | opaque tris / draws | shadow tris / draws (max of 3) |
|---|---|---|---|---|---|---|---|
| elder_03 | High | 24.5 | 15.3 | 14,100,776 | 3,916 | 13,799,380 / 3,544 | 42,682 / 28 |
| elder_03 | Medium | 23.0 | 14.6 | 13,664,828 | 3,833 | 13,363,440 / 3,461 | 42,682 / 28 |
| elder_03 | Low | 21.0 | 9.4 | 9,038,072 | 3,748 | 8,779,426 / 3,404 | 0 / 0 |
| aster_02 | High | 11.9 | 6.7 | 1,849,577 | 1,402 | 1,240,919 / 698 | 53,374 / 36 |
| aster_02 | Medium | 10.9 | 6.0 | 1,834,757 | 1,394 | 1,225,859 / 690 | 53,590 / 36 |
| aster_02 | Low | 11.3 | 6.7 | 1,770,737 | 1,349 | 1,215,417 / 681 | 0 / 0 |
| forge_05 | High | 10.3 | 10.6 | 248,413 | 325 | 68,280 / 66 | 61,217 / 40 |
| forge_05 | Medium | 10.1 | 2.4 | 247,092 | 321 | 67,652 / 61 | 61,217 / 40 |
| forge_05 | Low | 9.1 | 4.6 | 181,022 | 261 | 63,220 / 54 | 0 / 0 |

elder_03 average frame: High 25.45 ms, Medium 23.77, Low 22.09. Finding: distant Flora is not where the Elderwood
draw calls are. Hiding 20,899 of 21,130 Flora parts (everything past 160 studs) cut 436k triangles but only 83 draws,
and reparenting those models out of workspace gave the same count, so the 2,600 Flora draws P0 attributed come from
the plants near the camera. Low saves GPU (sun shadows, 4.6M triangles of trees) but the elder_03 CPU stays about 21 ms:
the remaining fix there is lever 3 (Flora batching), not a distance cull. Single samples are noisy (GPU at forge_05
High vs Medium); shadow numbers here were small because the sun shadow map was cached.
Screenshots: `art/out/perf/modes/` (elder_03 High/Medium/Low and Low at night, aster_02 Medium/Low, forge_05
Medium/Low). Low reads as the same place with flat sun light and no shadows; no pink, missing or black surfaces.
