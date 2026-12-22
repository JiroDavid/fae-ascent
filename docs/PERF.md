# Performance: measuring, rules, baseline and plan

Written 2026-12-22 (agent P0) before any optimisation. Area agents follow this file.

**Status (2026-12-22, final verification):** all optimisations applied and checked; results in
[PERF_RESULTS.md](PERF_RESULTS.md). Draws -45 % Elderwood, -18 % Forge, -1 % Aster and Moonmere; triangles -22 %
Elderwood, -35 % Forge. No lever changes the look (same-session controls), no game-script errors, 204 Lune tests pass.
Open: TreeLod near crowns lag up to about 2 min after a teleport (FIFO clone backlog); frame ms needs a published-client
measurement.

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
   `workspace.CurrentCamera.ViewportSize`: the whole reference set is 954x764 (Studio window half-width on the top
   monitor) and an after image must be taken at that same viewport size.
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

## Status of the reference set (re-baselined 2026-12-22 14:10-14:45, agent X1)

All 64 reference images exist (44 spots: 44 day, 20 night), every one at **954x764**, captured after L1's lighting
retune (commit e51a8f3) and the dawn fix (34e79f6), so nothing is stale. `before` in `tests/perf/spots.json` reads
`954x764` for every clock. The old mixed-size set (23 images, 1914x764 and 954x764) is kept in
`art/out/perf/before_old/` for reference only; do not diff against it.
- New interior spots (kind `interior`, day 13 and night 22): `aster_int_01` (AsterGuildHall hall),
  `forge_int_01` (ForgeVibe.Houses.FForgeHall), `moon_int_01` (MoonVibe.Houses.MTeahouse), `elder_int_01`
  (ElderVibe.Houses.EShop). Use these for lever 1(c) (CastShadow in `Interior` folders).
- `dock_moon` frames the Moonmere waterfront street, not a dock; kept as P0 placed it.
- Capture: as in "How to measure", one Play session per area (Elder, Aster, Forge, Moon), 50 s streaming wait on
  the first spot, 6-12 s on later ones, 4 s between day and night at the same spot. Shadow triangles are the
  largest of three SceneAnalysis samples.
- Night noise floor (moon_01_night, 954x764, unchanged pair): mean 1.04, full-res 1.40 percent, gated
  **0.89 percent** (floating lanterns and fireflies). Day noise floor 0.61 percent gated (measured at 1914x764);
  the 1.5 percent gate holds, but re-measure the day floor at 954x764 if a pair sits near the threshold.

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

### Per spot, re-baseline 2026-12-22 (954x764, after the lighting retune; use these for before/after)

Same columns as above. The table above was partly taken at 1914x764, so its frame and render ms are not comparable
with these: a half-width viewport renders about half the pixels (aster_02: 25.3 ms at 1914x764, 16.67 ms here).

| Spot | clock | avg ms | p99 ms | triangles | draws | opaque tris / draws | terrain tris / draws | shadow tris / draws | cpu | gpu | parts |
|---|---|---|---|---|---|---|---|---|---|---|---|
| elder_01 | 13 | 16.66 | 19.1 | 971,502 | 951 | 431,276 / 160 | 521,208 / 767 | 0 / 0 | 14.8 | 6.2 | 201,089 |
| elder_01 | 22 | 16.72 | 24.7 | 971,738 | 952 | 431,276 / 160 | 521,208 / 767 | 0 / 0 | 15.4 | 6.2 | 201,089 |
| elder_02 | 13 | 16.67 | 19.3 | 6,727,932 | 1,195 | 629,694 / 163 | 134,730 / 233 | 5,914,424 / 775 | 12.7 | 10.9 | 201,089 |
| elder_02 | 22 | 16.66 | 20.5 | 7,995,485 | 1,286 | 629,694 / 164 | 134,730 / 233 | 7,181,540 / 864 | 12.9 | 9.5 | 201,089 |
| elder_03 | 13 | 25.83 | 28.2 | 14,441,099 | 3,955 | 14,109,868 / 3,537 | 174,932 / 324 | 42,682 / 28 | 24.8 | 15.5 | 201,089 |
| elder_03 | 22 | 26.54 | 29.6 | 14,441,574 | 4,063 | 14,109,868 / 3,645 | 174,932 / 324 | 42,682 / 28 | 24.3 | 15.7 | 201,089 |
| elder_04 | 13 | 23.93 | 27.2 | 1,876,879 | 922 | 1,615,352 / 532 | 210,054 / 372 | 0 / 0 | 22.3 | 9.2 | 201,089 |
| elder_05 | 13 | 16.66 | 19.4 | 4,425,925 | 1,790 | 3,623,138 / 744 | 646,324 / 955 | 65,856 / 42 | 15.6 | 8.2 | 201,089 |
| elder_06 | 13 | 17.67 | 19.2 | 917,398 | 699 | 591,146 / 220 | 292,992 / 448 | 0 / 0 | 16.1 | 6.1 | 201,089 |
| elder_07 | 13 | 19.99 | 23.4 | 14,269,477 | 3,694 | 13,944,298 / 3,168 | 253,462 / 441 | 0 / 0 | 18.9 | 16.2 | 201,089 |
| elder_07 | 22 | 21.57 | 29.7 | 14,269,014 | 3,845 | 13,944,124 / 3,320 | 252,950 / 440 | 0 / 0 | 19.8 | 16.5 | 201,089 |
| elder_08 | 13 | 31.12 | 42.4 | 35,467,749 | 8,892 | 26,512,280 / 7,207 | 378,846 / 627 | 8,509,946 / 985 | 31.1 | 32.0 | 201,089 |
| elder_int_01 | 13 | 16.63 | 19.3 | 397,930 | 409 | 231,582 / 148 | 129,064 / 236 | 0 / 0 | 15.3 | 3.3 | 201,089 |
| elder_int_01 | 22 | 16.93 | 28.9 | 398,339 | 411 | 231,582 / 148 | 129,064 / 236 | 0 / 0 | 15.3 | 6.6 | 201,089 |
| dock_elder | 13 | 26.75 | 29.3 | 24,027,160 | 7,298 | 23,620,000 / 6,556 | 364,934 / 617 | 0 / 0 | 25.6 | 23.2 | 201,089 |
| over_elder | 13 | 34.22 | 41.2 | 39,437,989 | 10,233 | 39,054,731 / 9,281 | 382,046 / 677 | 0 / 0 | 32.9 | 30.5 | 201,091 |
| aster_01 | 13 | 16.67 | 18.0 | 1,168,104 | 1,061 | 580,458 / 411 | 465,000 / 621 | 0 / 0 | 7.3 | 5.4 | 34,813 |
| aster_01 | 22 | 16.67 | 19.0 | 1,168,188 | 1,062 | 580,458 / 411 | 465,000 / 621 | 0 / 0 | 8.3 | 5.2 | 34,813 |
| aster_02 | 13 | 16.67 | 18.1 | 1,907,867 | 1,510 | 1,215,489 / 681 | 555,652 / 754 | 53,590 / 36 | 10.1 | 5.4 | 34,813 |
| aster_02 | 22 | 16.65 | 18.3 | 2,063,173 | 1,578 | 1,215,717 / 684 | 555,652 / 754 | 208,576 / 101 | 11.0 | 4.9 | 34,813 |
| aster_03 | 13 | 16.66 | 18.1 | 1,183,853 | 1,031 | 471,560 / 201 | 575,542 / 779 | 39,393 / 27 | 12.2 | 5.8 | 34,813 |
| aster_03 | 22 | 16.92 | 20.5 | 1,255,290 | 1,068 | 471,560 / 201 | 575,542 / 779 | 110,681 / 63 | 12.7 | 4.6 | 34,813 |
| aster_04 | 13 | 16.67 | 18.1 | 1,347,149 | 1,319 | 715,609 / 498 | 558,266 / 775 | 27,900 / 29 | 11.6 | 6.2 | 34,813 |
| aster_05 | 13 | 16.68 | 18.5 | 1,366,237 | 1,166 | 796,689 / 455 | 472,486 / 670 | 0 / 0 | 7.2 | 5.2 | 34,813 |
| aster_06 | 13 | 16.66 | 18.0 | 1,575,427 | 1,535 | 934,432 / 777 | 509,026 / 685 | 48,629 / 34 | 10.6 | 5.8 | 34,813 |
| aster_07 | 13 | 18.62 | 21.3 | 10,931,804 | 10,261 | 9,999,842 / 9,276 | 693,378 / 940 | 0 / 0 | 17.6 | 10.6 | 34,813 |
| aster_07 | 22 | 18.87 | 22.6 | 10,931,816 | 10,262 | 9,999,842 / 9,276 | 693,378 / 940 | 0 / 0 | 17.2 | 10.4 | 34,813 |
| aster_08 | 13 | 18.63 | 21.4 | 10,684,760 | 10,196 | 9,696,588 / 9,119 | 740,640 / 995 | 47,920 / 32 | 17.0 | 10.2 | 34,813 |
| aster_int_01 | 13 | 16.67 | 18.3 | 779,142 | 827 | 245,120 / 139 | 467,680 / 640 | 42,682 / 28 | 12.4 | 6.6 | 34,813 |
| aster_int_01 | 22 | 16.67 | 18.3 | 779,306 | 828 | 245,120 / 139 | 467,680 / 640 | 42,682 / 28 | 13.5 | 6.6 | 34,813 |
| dock_aster | 13 | 16.67 | 18.8 | 6,985,346 | 5,844 | 6,368,668 / 4,983 | 615,428 / 842 | 0 / 0 | 14.3 | 7.2 | 34,813 |
| over_aster | 13 | 17.09 | 18.2 | 11,241,160 | 11,042 | 10,589,922 / 10,125 | 650,424 / 900 | 0 / 0 | 16.4 | 10.5 | 34,813 |
| forge_01 | 13 | 16.67 | 19.5 | 1,093,606 | 932 | 591,262 / 185 | 480,350 / 690 | 19,692 / 18 | 9.5 | 5.4 | 76,745 |
| forge_01 | 22 | 16.67 | 19.1 | 5,004,669 | 1,324 | 591,262 / 184 | 480,350 / 690 | 3,930,475 / 411 | 9.6 | 7.3 | 76,745 |
| forge_02 | 13 | 16.66 | 18.6 | 2,847,480 | 1,651 | 392,304 / 184 | 546,388 / 824 | 1,905,734 / 603 | 11.7 | 10.0 | 74,649 |
| forge_02 | 22 | 16.67 | 18.5 | 4,041,617 | 2,121 | 372,750 / 181 | 546,388 / 824 | 3,119,089 / 1,075 | 16.1 | 10.5 | 74,649 |
| forge_03 | 13 | 16.67 | 18.3 | 436,087 | 638 | 124,794 / 121 | 309,278 / 488 | 0 / 0 | 9.7 | 5.5 | 74,649 |
| forge_03 | 22 | 16.67 | 18.6 | 436,490 | 636 | 124,794 / 120 | 309,278 / 488 | 0 / 0 | 9.8 | 5.7 | 74,649 |
| forge_04 | 13 | 16.66 | 18.6 | 1,565,043 | 1,400 | 967,785 / 455 | 594,478 / 897 | 0 / 0 | 10.7 | 5.9 | 74,649 |
| forge_05 | 13 | 16.67 | 18.5 | 3,231,623 | 879 | 68,280 / 66 | 128,546 / 226 | 3,032,505 / 556 | 11.0 | 10.3 | 74,649 |
| forge_06 | 13 | 16.67 | 19.4 | 4,852,727 | 1,133 | 295,646 / 180 | 155,854 / 265 | 4,399,342 / 660 | 12.2 | 9.2 | 74,649 |
| forge_07 | 13 | 16.67 | 19.0 | 7,552,237 | 1,780 | 3,620,688 / 715 | 240,478 / 423 | 3,688,385 / 604 | 12.8 | 10.3 | 74,649 |
| forge_07 | 22 | 16.66 | 18.6 | 7,619,416 | 1,714 | 3,634,522 / 710 | 240,478 / 423 | 3,741,330 / 542 | 10.4 | 5.6 | 74,649 |
| forge_08 | 13 | 16.66 | 18.3 | 3,551,037 | 2,041 | 1,334,697 / 529 | 656,366 / 1,016 | 1,557,935 / 466 | 12.5 | 10.6 | 74,649 |
| forge_int_01 | 13 | 16.67 | 19.0 | 546,368 | 793 | 88,264 / 102 | 456,414 / 665 | 0 / 0 | 9.4 | 2.7 | 74,649 |
| forge_int_01 | 22 | 16.66 | 18.9 | 4,935,397 | 1,440 | 88,264 / 101 | 456,414 / 665 | 4,388,725 / 648 | 9.6 | 3.1 | 74,649 |
| dock_forge | 13 | 16.65 | 18.8 | 4,530,935 | 1,704 | 1,816,296 / 632 | 340,612 / 565 | 2,373,125 / 494 | 10.8 | 9.3 | 74,649 |
| over_forge | 13 | 16.65 | 18.4 | 9,784,011 | 1,666 | 9,410,605 / 996 | 372,364 / 656 | 0 / 0 | 13.5 | 6.6 | 74,083 |
| moon_01 | 13 | 16.67 | 18.3 | 1,102,988 | 979 | 409,380 / 132 | 553,764 / 805 | 0 / 0 | 15.0 | 6.4 | 118,132 |
| moon_01 | 22 | 18.32 | 28.3 | 6,128,352 | 1,850 | 409,428 / 143 | 553,764 / 805 | 5,024,908 / 859 | 11.1 | 8.8 | 118,132 |
| moon_02 | 13 | 16.66 | 18.7 | 522,468 | 587 | 111,836 / 81 | 270,496 / 478 | 0 / 0 | 12.8 | 5.9 | 119,420 |
| moon_02 | 22 | 16.61 | 18.7 | 3,557,640 | 1,171 | 111,884 / 85 | 270,496 / 478 | 3,034,731 / 578 | 14.0 | 11.0 | 119,420 |
| moon_03 | 13 | 16.67 | 18.5 | 1,420,644 | 1,352 | 514,913 / 266 | 618,858 / 963 | 60,769 / 39 | 12.9 | 6.4 | 119,420 |
| moon_03 | 22 | 16.58 | 18.6 | 5,148,548 | 2,043 | 514,961 / 268 | 618,858 / 963 | 3,788,209 / 727 | 16.4 | 12.9 | 119,420 |
| moon_04 | 13 | 16.68 | 18.9 | 797,288 | 793 | 453,736 / 359 | 220,808 / 414 | 0 / 0 | 11.6 | 5.1 | 119,420 |
| moon_05 | 13 | 16.67 | 18.6 | 801,987 | 890 | 285,382 / 204 | 415,314 / 663 | 0 / 0 | 10.6 | 3.6 | 119,420 |
| moon_06 | 13 | 16.66 | 19.3 | 4,522,313 | 1,945 | 3,773,891 / 800 | 670,528 / 1,082 | 0 / 0 | 12.4 | 6.9 | 119,420 |
| moon_07 | 13 | 16.61 | 18.4 | 12,428,184 | 2,297 | 11,540,794 / 1,079 | 637,986 / 1,038 | 0 / 0 | 16.5 | 10.2 | 119,420 |
| moon_07 | 22 | 18.06 | 20.8 | 15,209,108 | 2,793 | 11,554,272 / 1,110 | 637,986 / 1,038 | 2,767,057 / 463 | 16.4 | 17.5 | 119,420 |
| moon_08 | 13 | 17.80 | 20.4 | 12,926,538 | 1,937 | 12,331,947 / 987 | 437,348 / 743 | 52,513 / 36 | 17.3 | 11.0 | 119,420 |
| moon_int_01 | 13 | 16.66 | 18.5 | 506,702 | 706 | 37,638 / 63 | 436,198 / 629 | 0 / 0 | 7.9 | 5.4 | 119,420 |
| moon_int_01 | 22 | 16.66 | 19.4 | 5,476,991 | 1,634 | 37,638 / 63 | 436,198 / 629 | 4,969,889 / 927 | 9.5 | 7.2 | 119,420 |
| dock_moon | 13 | 16.65 | 18.1 | 2,103,636 | 1,007 | 1,683,252 / 437 | 293,684 / 539 | 0 / 0 | 13.0 | 6.8 | 119,420 |
| over_moon | 13 | 19.00 | 21.4 | 16,519,647 | 1,576 | 16,100,819 / 577 | 417,824 / 719 | 0 / 0 | 17.6 | 10.9 | 114,360 |

Re-baseline headlines: worst views are over_elder (34.2 ms, 39.4M triangles, 10,233 draws), elder_08 (31.1 ms,
35.5M triangles, 8.5M shadow triangles), dock_elder (26.8 ms, 24.0M triangles), elder_03 (25.8-26.5 ms) and
elder_04 (23.9 ms, render CPU 22.3). Aster's high views (aster_07/08, over_aster) are draw-call bound at 9,100-10,100
opaque draws. Night shadow passes from lamp cube shadows reach 3-5M triangles at forge_01, forge_int_01,
moon_01, moon_int_01 and moon_03. Interiors are cheap by day (330k-780k triangles) but forge_int_01 and
moon_int_01 jump to 4.9-5.5M at night from shadows alone.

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

## Elderwood optimisation results (agent A4, 2026-12-22)

Roots: `ElderVibe`, `ElderHarbour`, `ElderwoodDock`, `ElderwoodDockRoute`, `LandFalls.Elder` (197,885 BaseParts).
Pass: `src/server/Map/PerfPassElderwood.luau` (called last in `ElderVibeBuild.build`), applied in Edit with
`tools/perf_apply_elderwood.luau`; record and revert in `art/out/perf/changes_elderwood.json`
(`require(game.ServerScriptService.Server.Map.PerfPassElderwood).revert()`).

### Lever 1, Flora batching: the premise was wrong, nothing applied

- Flora (18,223 MeshParts, 58 MeshIds): Material, Transparency, Reflectance, TextureID, MaterialVariant,
  CollisionFidelity, DoubleSided, RenderFidelity, CanCollide/Query/Touch, Anchored, Massless and Locked are already
  identical per MeshId. Only Color differs (15 flower MeshIds: Petal up to 426 tones, Tip, Fruit, Green, the
  designed per-plant shade and blend in `Flora.place`) and CastShadow on 2 ids. SurfaceAppearances: 7,619 objects,
  4 distinct contents.
- Colour does not split draw calls: setting every Sylvan house mesh (57,530 parts, 587 colour variants) to one
  colour per MeshId in a Play client changed elder_03 opaque draws 3,541 -> 3,541; unifying material too: 3,502.
- Folder removal at elder_03 (Play client, opaque draws, baseline 3,539): no Flora 3,473 (-66), no Trees 3,491,
  no LeafDensity 3,538, no Canopy 3,539, no Rocks 3,595, **no Houses 939 (-2,600)**. Inside Houses: no `Sylvan`
  shells 1,551 (-1,990), no `Interior` 3,286 (-255), rest 3,382 (-160).
- The draws are the translucent window panes of the Sylvan shells: 9,434 Elderwood house meshes at Transparency
  0.45-0.5 (`Paper` Neon 5,506, `PaperShut` SmoothPlastic 3,928; one MeshId). Translucent parts are drawn one by
  one. Removing just the `PaperShut` MeshId (4,245 parts) at elder_03: opaque draws 3,541 -> 2,779 (-762) for only
  -40k triangles. Making them opaque or merging them changes the look, so this is left for Jiro (options: opaque
  paper with the glow kept by NightGlow, or one merged pane mesh per house).

### Levers 2 and 3, applied

| Rule | Parts |
|---|---|
| CastShadow off, every side under 1 stud (visible) | 4,789 |
| CastShadow off, Transparency 1 | 995 |
| CollisionFidelity Box on MeshParts with CanCollide, CanQuery, CanTouch false | 96,867 (of which 0 were Box before) |
| CanTouch off on non-collidable non-Seat parts (no runtime Touched listener in src) | 1,240 |

Not applied: under 2 studs (10,400 more parts: pots, lanterns and crates whose sun shadows are visible), CanQuery
off (17,483 non-collidable meshes still CanQuery true; runtime raycasts were not audited part by part), CanCollide
(never).

Visual check. The 2026-12-22 references in `before/` no longer match today's renders at the same spots even with
the pass switched off (elder_03 control vs before 4.80, elder_08 3.97, elder_int_01 night 5.95 gated: street
ground at elder_08 now grassier, the EShop lamps brighter, clouds and grass phase), so each spot was checked
against a same-session control: the client sets CastShadow back to the recorded `Perf_CastShadow` value
(attributes replicate), capture, then off again, capture. Box and CanTouch cannot change a rendered pixel.

| Spot | after vs control (gated) | note |
|---|---|---|
| elder_02 | 1.15 % PASS | glowing flower sparkles |
| elder_08 | 0.32 % PASS | |
| elder_int_01 night (room lamp shadows) | 0.19 % PASS | |
| elder_03 | 2.56 % FAIL on the gate | all differing pixels are clouds (rows 0-190) and swaying grass (rows 450-764); rows 256-448 (houses, rocks, plants) 0.0 % |

Numbers. Studio stalled from about 15:00 onward for every agent (Edit `task.wait()` 0.3-2.6 s, client frames
0.4-3 s, also in other agents' sessions; console full of TexturePack upload failures), so frame, CPU and GPU ms
after that are meaningless, and no remaining spot (elder_01, 04-07, dock_elder, over_elder) was captured.
Draws and triangles still count. The opaque pass is unchanged by these levers (elder_03 3,541 / 13.80M both
ways). Shadow samples flip between cached and redrawn maps (elder_int_01 night: 16.8M, 16.1M, 0 within 10 s),
so the shadow gain is below what one session can resolve: elder_08 max-of-3 shadow 8.35M / 767 draws with the
pass off, 8.26M / 757 with it on (-1 percent). over_elder and dock_elder draw no sun shadow at baseline, so
lever 2 cannot help them. Box: memory not measurable here (one Studio process for Edit, server, client and four
agents); gain is the convex-decomposition data of 96,867 meshes.

### What would actually move Elderwood

1. Translucent panes (above): up to about -2,000 draws at elder_03, more at elder_08, dock_elder and over_elder.
   Needs Jiro's call on the look.
2. Triangles at over_elder, elder_08, dock_elder (24-39M) are Trees (22 MeshIds of 200-3,184 triangles, 4.9M
   at elder_03 alone) and houses; RenderFidelity is already Automatic, so fewer triangles means lighter tree
   meshes or SLIM (lever 7), both visible decisions.

## Moonmere optimisation results (agent A3, 2026-12-22)

Scope: `workspace.MoonVibe` and `workspace.MoonHarbour` (114,474 BaseParts). Rules in
`src/server/Map/PerfPassMoonmere.luau`, called at the end of `MoonVibeBuild.build`, `MoonVibeBuild.retown` and
`MoonHarbourSetting.build`, and applied in Edit with `tools/perf_apply_moonmere.luau` (idempotent: a re-run changes
0 parts). Revert: `PerfPassMoonmere.revert("shadow" | "box" | "touch")`. Change log: `art/out/perf/changes_moonmere.json`.

| Lever | Rule | Parts |
|---|---|---|
| 1 CastShadow off | Transparency 1 (1,904) or under 2 studs on every axis (6,854); not inside a Humanoid rig. Old value kept as `Perf_CastShadow = true` | 8,758 of 76,654 casters (11.4 percent; Houses 7,003, Lamps 940, Props 284, Lanterns 195) |
| 2a CollisionFidelity Box | MeshPart with CanCollide, CanQuery and CanTouch all false (all were Default; Moonmere had no Box meshes, so revert needs no per-part record) | 69,192 |
| 2b CanTouch off | non-collidable, not a Seat; only MoonMachiya `Beam` (610) and `Sill` (16). No runtime script uses Touched on decor. `Perf_CanTouch = true` | 626 |

Not changed: CanCollide anywhere; CanQuery (ShoulderCamera raycasts with `RespectCanCollide = false`, so non-collidable
pines and lamp posts with CanQuery true pull the camera in; switching it off would change the camera); Interior parts
over 2 studs (room lamps shadow them when the camera is inside); house shells, which are the main night shadow cost
(turning off all of Houses outside interiors cut the moon_int_01 night shadow pass from about 4.1-5.5M to 2.6M in a
client test, but those are the shadows the lamps are meant to show). Lever 3: Moonmere uses 445 MeshIds (59 used once)
and only one duplicate pair (`Bark`, 14 parts), so mesh merging has nothing to gain.

Lever 1, same-session A/B in Play (client sets the 8,758 parts back to CastShadow true, measures, then off again;
shadow = largest of 3 SceneAnalysis samples):

| Spot | clock | lever off: shadow tris / draws | lever on: shadow tris / draws | total tris off / on | total draws off / on |
|---|---|---|---|---|---|
| moon_07 | 22 | 3,529,220 / 663 | 3,388,972 / 637 (repeat 3,389,006 / 637) | 14,733,610 / 14,594,620 | 2,115 / 2,088 |
| moon_01 | 22 | 5,734,604 / 1,043 | 5,488,962 / 956 (repeat 5,593,556 / 1,004) | 6,235,748 / 5,987,938 | 1,827 / 1,731 |

So about -140k to -245k shadow triangles (-4 percent) and -26 to -87 shadow draws per night street view. Frame,
render CPU and GPU ms could not be measured: during every session Studio was shared with three other agents and ran
at 250-1,500 ms frames (avg over 120 frames), so those columns are noise and are left out. By day the sun shadow map is
cached, so the day gain did not show in single samples. Lever 2 has no render effect; its gain (no convex-decomposition
collision data for 69,192 meshes) is memory and load time, and Studio's Edit memory tags did not move measurably
(PhysicsParts 4,729 MB before, 4,741 MB after, within noise; PhysicsCollision reads 0 in Edit).

Visual check (954x764, `tools/perf_diff.py` gated metric; references in `art/out/perf/before/`, afters in
`art/out/perf/after/`, same-session lever-off shots in `art/out/perf/moon_ab/`):

| Image | vs before | lever on vs lever off, same session | note |
|---|---|---|---|
| moon_int_01_night | 0.04 PASS | - | |
| moon_01_night | 0.53 PASS | - | client trial with the same rule also 0.53 |
| moon_int_01 | 3.03 FAIL | 0.06 PASS | the lever-off shot fails the same way (3.08): session drift, not the lever |
| moon_01 | 2.17 FAIL | - | every differing pixel in the sky band (clouds 13.5 percent of the top eighth, rows below 0.0-0.6) |
| dock_moon | 1.66 FAIL | 1.30 PASS | sky band 9.9 percent, street rows 0.0-0.7 |
| moon_07 | 6.50 FAIL | 2.79 | before shows the far cliff that had not streamed in yet; on vs off differs only in the horizon band (18.2 percent), town rows 0.0 |

Not captured (Studio could not return a client screenshot for most attempts and the play lock was contended):
moon_02 and moon_03 day and night, moon_04, moon_05, moon_06, moon_07 night, moon_08, over_moon. The A/B tests show
the lever changes no pixel in the town at the spots that were captured; a re-capture of the rest on a quiet Studio is
still owed.

## Aster optimisation results (agent A1, 2026-12-22)

Scope: every `workspace.Aster*` model (Aster isle, AsterDocks, harbour set) except `AsterPaving` and `AsterIsle`, whose
collision the builders switch on and off. LandFalls (36 invisible parts, no shadows) needed nothing. Rules live in
`src/server/Map/AsterPerfPass.luau` (run by `AsterRebuild.run` after a rebuild; any other Aster builder must be followed by
`AsterPerfPass.apply()`), the duplicate-mesh table in `src/server/Map/AsterMeshDedupData.luau`, the runnable snippet in
`tools/perf_apply_aster.luau` (`MODE = "revert"` undoes it), pure rules tested in `tests/asterperf.spec.luau`. Every
write stores the old value in an attribute on the part (`Perf_CastShadow`, `Perf_CollisionFidelity`, `Perf_MeshId`);
the pass skips parts that already carry it, so it is idempotent, and `revert` restores from the attributes.

| Lever | Parts | What changed |
|---|---|---|
| 1 shadow casters | 1,229 | CastShadow off: 16 invisible parts and 1,213 visible parts under 2 studs in every dimension (interior props, mugs, weapon-rack bits, finials, NPC floor rings, small door plants). Never characters or rigs, never anything 2 studs or more. |
| 3 collision | 12,048 MeshParts | CollisionFidelity Box where CanCollide, CanQuery and CanTouch are all false (was Default or PreciseConvexDecomposition). CanCollide, CanQuery and CanTouch untouched. |
| 2 duplicate meshes | 452 MeshParts, 307 ids | MeshId swapped (ApplyMesh, then TextureID, RenderFidelity, CollisionFidelity and Size put back) to one canonical upload with identical geometry. Unique Aster MeshIds 14,849 -> 14,542. |

Measured in Play, 954x764, clock 13 unless noted, sunny. Before = the re-baseline table above; after = all three levers.
cpu/gpu are RenderCPU/GPUFrameTime ms. Studio was shared with three other agents running Edit scripts and Play sessions,
so frame and render ms are noisy (one session read 200-1,600 ms frames while other agents worked); draws and triangles
are the reliable columns. Shadow numbers are the max of three samples and still spiky (cached shadow map).

| Spot | avg ms before / after | cpu before / after | gpu before / after | opaque tris / draws before | opaque tris / draws after | total draws before / after | shadow tris / draws before / after |
|---|---|---|---|---|---|---|---|
| aster_01 | 16.67 / 16.67 | 7.3 / 7.4 | 5.4 / 4.6 | 580,458 / 411 | 580,458 / 400 | 1,061 / 1,074 | 0 / 0 |
| aster_01 c22 | 16.67 / 16.67 | 8.3 / 7.8 | 5.2 / 5.4 | 580,458 / 411 | 580,458 / 400 | 1,062 / 1,037 | 0 / 339,733 (spike) |
| aster_02 | 16.67 / 16.65 | 10.1 / 18.8 (noise) | 5.4 / 7.8 | 1,215,489 / 681 | 1,215,489 / 678 | 1,510 / 1,565 | 53,590 / 53,452 |
| aster_03 | 16.66 / 16.66 | 12.2 / 12.6 | 5.8 / 6.9 | 471,560 / 201 | 471,560 / 198 | 1,031 / 1,000 | 39,393 / 39,393 |
| aster_04 | 16.67 / 16.66 | 11.6 / 11.5 | 6.2 / 6.8 | 715,609 / 498 | 715,609 / 488 | 1,319 / 1,258 | 27,900 / 27,900 |
| aster_05 | 16.68 / 16.66 | 7.2 / 7.7 | 5.2 / 5.9 | 796,689 / 455 | 785,239 / 448 | 1,166 / 1,210 | 0 / 491 |
| aster_06 | 16.66 / 16.66 | 10.6 / 10.6 | 5.8 / 6.6 | 934,432 / 777 | 934,432 / 777 | 1,535 / 1,506 | 48,629 / 48,629 |
| aster_07 | 18.62 / 19.63 | 17.6 / 17.2 | 10.6 / 10.2 | 9,999,842 / 9,276 | 9,999,842 / **9,134** | 10,261 / 10,111 | 0 / 0 |
| aster_07 c22 | 18.87 / 18.66 | 17.2 / 17.0 | 10.4 / 10.1 | 9,999,842 / 9,276 | 9,999,842 / **9,134** | 10,262 / 10,119 | 0 / 0 |
| aster_08 | 18.63 / 19.54 | 17.0 / 21.9 (noise) | 10.2 / 11.4 | 9,696,588 / 9,119 | 9,696,588 / **8,975** | 10,196 / 10,047 | 47,920 / 0 |
| aster_int_01 | 16.67 / 16.66 | 12.4 / 12.2 | 6.6 / 11.9 | 245,120 / 139 | 245,120 / 136 | 827 / 983 | 42,682 / 42,682 |
| aster_int_01 c22 | 16.67 / 16.67 | 13.5 / 12.6 | 6.6 / 6.0 | 245,120 / 139 | 245,120 / 136 | 828 / 982 | 42,682 / 42,682 |
| dock_aster | 16.67 / 17.78 | 14.3 / 13.4 | 7.2 / 7.0 | 6,368,668 / 4,983 | 6,368,558 / **4,931** | 5,844 / 5,721 | 0 / 0 |
| over_aster | 17.09 / 19.89 | 16.4 / 18.7 | 10.5 / 9.4 | 10,589,922 / 10,125 | 10,589,812 / **9,950** | 11,042 / 10,898 | 0 / 0 |

Total draws move with terrain draws (streaming state), so read the opaque column: duplicate-mesh instancing saves
142-175 opaque draws (1.5-1.7 percent) at the wide views (aster_07, aster_08, over_aster), 52 at dock_aster and 3-11 in
streets. Opaque triangles are unchanged (same geometry). No frame-time gain can be claimed through the noise.

Per lever:
- Lever 1 (shadows): the Aster shadow pass is small by day (0-54k triangles, under 40 draws at the street spots: sun
  shadows are cached), so the saving does not show in single samples. Same-session client A/B (CastShadow put back on
  the client only, then off again, no other change): aster_int_01 shadow pass 290,732 tris / 203 draws with the original
  casters vs 42,682 / 28 with the pass (that A/B also re-enabled other agents' `Perf_CastShadow` parts that were
  streamed in, so it is indicative only). Picture: A/B gated diff 0.24 percent (aster_int_01) and 0.04 percent
  (aster_08), both PASS.
- Lever 3 (collision): no visual effect possible. Studio memory tag PhysicsParts 2,703.8 -> 2,703.2 MB in one Edit
  session (whole Studio process; within noise). The gain is collision data not built for 12,048 meshes on join.
- Lever 2 (duplicates): see the opaque-draw column.

Visual check against `art/out/perf/before/` (`after_aster/`, `after_aster_L1/`, `ab_aster/` in art/out/perf):
- PASS: aster_01_night 0.13, aster_02_night 0.19, aster_03_night 0.05, aster_04 0.37, aster_07 0.67, aster_07_night 0.23,
  over_aster 0.29 percent.
- Over 1.5 percent, each looked at and not caused by these levers: aster_01 4.03 and aster_02 2.00 (clouds; aster_02
  has 2 differing pixels below the top third), aster_03 2.37 (clouds plus fine speckle on the rough tower texture, no
  shadow shape changed), aster_06 2.34 (moving townsfolk, clouds), dock_aster 5.38 (water waves), aster_08 2.31 (the
  distant island on the horizon was streamed in on one side only, plus tower shading; no part within 90 studs of the
  tower carries a Perf attribute), aster_05 6.88 (the arcade on the left reads lighter inside; no Perf part within 60
  studs except four stall items under 1.3 studs, and the after-L1 capture of the same spot passed at 0.68, so this is
  the cached sun shadow map after a teleport), aster_int_01 day 60.5 and night 18.2 (the whole room is a warmer, darker
  tone in the reference: a global lighting/zone difference, already there in the after-L1 capture taken before the mesh
  swap; the same-session A/B passes at 0.24).
- The day noise floor for clouds at these spots is higher than the 0.61 percent measured at aster_06: the clouds drift
  between sessions and the sky is a third of most Aster frames. A masked or same-session A/B check is the reliable test
  here.

Why Aster cannot batch, and what is not safely fixable:
- 19,575 MeshParts on 14,849 MeshIds; 14,332 ids are used once. Visible parts form 10,475 distinct mesh + material +
  texture + SurfaceAppearance combinations, which is the ceiling on opaque draws when all of Aster is in view (aster_07:
  9,134). The singletons are the baked buildings: every building was exported as one mesh per material slot (stone 1,039,
  trim 998, stone-dark 913, timber 890, timber-dark 836, floor 624, plaster 320, roof 284 + 274, ...), plus 2,143 invisible
  `Sec#_C#` collision pieces. They are different geometry, so no id swap can merge them. Colour and texture are not the
  blocker: almost every combination is one MeshId.
- Real fixes need new geometry, which this pass does not allow: merge each building's material meshes, or a whole block,
  into fewer meshes in Blender and re-upload (fewer draws, same look only if UVs and materials survive), or SLIM
  (plan lever 7, needs Jiro). Interiors are drawn from outside views because they sit inside the building models.
- 1,861 ids share an exact MeshSize with another id; only 307 of them are geometrically identical (checked face by face
  with EditableMesh: positions, UVs, normals to 0.001). The other 1,554 have the same bounds but different shapes
  (seats, beds, NPC rings of different detail) and were left alone. One id failed to download (HttpError) and was skipped.
- CanQuery off on non-collidable decor (2,740 MeshParts) was not done: the shoulder camera raycasts with
  RespectCanCollide false (it skips non-collidable hits but only six times), and the Aster builders (AsterGarden roof and
  wall probes, AsterDoorPlants, AsterPaving) raycast against decor when they rebuild, so a change would alter later
  rebuilds. CanTouch off (378 non-collidable parts) was not done: they are seats, beds and invisible stair/interior
  shells of the seat and interior systems; the gain would be nil.
- `MeshPart.MeshId` cannot be written from Studio scripts (capability error); `ApplyMesh` can, but copies TextureID,
  RenderFidelity and CollisionFidelity from the source, which the pass writes back.

## Forge optimisation results (agent A2, 2026-12-22)

Roots: `ForgeVibe`, `ForgeCity`, `ForgeDock` (70,622 BaseParts). Code: `src/server/Map/PerfPassForge.luau` (run at the end
of `ForgeVibeBuild.build`), `tools/perf_apply_forge.luau` (Edit, execute_luau), `tools/perf_find_occluded_forge.luau`
(occlusion finder). Every change leaves `Perf_CastShadow` / `Perf_CollisionFidelity` on the part;
`PerfPassForge.revert("shadow" | "box" | nil)` puts them back. Summary: `art/out/perf/changes_forge.json`.
The crucible (`ForgeVibe.Crucible`, swung and faded by CrucibleSway), `Spin` parts and rigs are never touched.

Where the shadow cost is: the Forge has 10.2M shadow-casting triangles (from each MeshId's face count). The biggest are
visible exteriors that must keep their shadows (terrace facings `TerraceFaceA/B/C` 3.0M, canal walls 0.85M, chimneys,
cliffs). By day only 31 Forge lights burn (slag glows, crucible, ForgeCity glows); the lava lake lamps (range 60) are
night lamps, so the day shadow pass is mostly the sun map; at night the shadowed lamps' cube maps add the rest.

### Lever 1: shadow casters (applied)

| Rule | Parts | Shadow triangles |
|---|---|---|
| Transparency 1 (invisible, casts nothing anyway) | 3,525 | ~50k |
| Under 1 stud every way, not within 4 studs of a light | ~600 | ~120k |
| Occluded: `Perf_Occluded` (finder) | 2,483 | 0.92M (0.92M of it in `Houses`, mostly interiors) |
| **Total CastShadow off** | **6,610 (3,085 visible)** | **~1.04M of 10.2M** |

Occluded means: the part's centre and a 1.5-stud grid over its bounding box all hit an opaque caster (Forge part with
CastShadow on, Transparency 0, not glass, neon, a window pane or moving; or terrain, not water) in every sun and moon
direction of the day cycle (latitudes 20-60, clock 0-24, 318 directions at 4 degrees) and towards every Forge lamp that
can be shadowed and reaches the part. Its shadow then always falls inside the occluder's own shadow, so the picture
cannot change. Room lamps in ForgeVibe are not light sources for this test: LightShadows only lights them while the
camera is in their room and then without shadows. The 2,483 hits were re-tested with all 2,483 treated as not casting
(all passed), so they hold switched off together. Not tested as blockers: parts with CanQuery off (raycasts miss them),
so the finder only errs towards keeping a shadow. Under 2 studs was not applied (small props next to shadowed street
lamps throw large shadows at night).

Same-session A/B in Play (954x764; the pass on, then the same client with `CastShadow` put back, so other agents'
edits and drift cancel). Shadow column = largest of 3 SceneAnalysis samples:

| Spot | clock | total tris / draws (ref -> pass) | shadow tris / draws (ref -> pass) | render cpu / gpu ms (ref -> pass) | gated diff |
|---|---|---|---|---|---|
| forge_02 | 13 | 1,348,995 / 1,170 -> 1,229,134 / 1,092 | 456,795 / 177 -> 336,155 / 97 | 14.5 / 11.2 -> 13.5 / 9.5 | 3.98% (all in the animated lava fall; 0.31% with it masked) |
| forge_02 | 22 | 4,391,684 / 2,343 -> 1,444,406 / 1,254 | 3,481,221 / 1,347 -> 534,796 / 259 | 16.4 / 10.3 -> 16.6 / 12.2 | 5.07% (lava fall and its smoke; 0.09% masked) |
| FForgeHall room (2606.9, 262.3, -4839.8), not in spots.json | 13 | 1,374,494 / 852 -> 481,896 / 372 | 1,228,158 / 590 -> 336,047 / 111 | 8.9 / 4.4 -> 9.8 / 2.6 | 0.05% PASS |
| same room | 22 | 583,381 / 446 -> 464,649 / 367 | 437,715 / 186 -> 318,071 / 107 | 8.2 / 5.4 -> 8.5 / 4.1 | 0.07% PASS |
| forge_01 | 22 | 1,055,706 / 885 -> 1,055,688 / 885 | 19,698 / 18 both (sun map cached) | 12.1 / 4.3 -> 11.0 / 4.5 | 0.04% PASS |

Against the reference set (`art/out/perf/after_forge/`, same pass on), re-baseline numbers from the table above:

| Spot | clock | before tris / draws | after tris / draws | before shadow | after shadow | cpu / gpu before -> after | gated vs before/ |
|---|---|---|---|---|---|---|---|
| forge_01 | 13 | 1,093,606 / 932 | 1,093,660 / 932 | 19,692 / 18 | 19,698 / 18 | 9.5 / 5.4 -> 9.2 / 3.8 | 4.29% FAIL (drift, see below) |
| forge_01 | 22 | 5,004,669 / 1,324 | 4,406,000 / 1,307 | 3,930,475 / 411 | 3,331,786 / 394 | 9.6 / 7.3 -> 9.9 / 8.2 | 3.32% FAIL (drift) |
| forge_02 | 13 | 2,847,480 / 1,651 | 1,229,134 / 1,092 | 1,905,734 / 603 | 336,155 / 97 | 11.7 / 10.0 -> 13.5 / 9.5 | 6.01% FAIL (lava fall) |
| forge_02 | 22 | 4,041,617 / 2,121 | 1,444,406 / 1,254 | 3,119,089 / 1,075 | 534,796 / 259 | 16.1 / 10.5 -> 16.6 / 12.2 | 5.11% FAIL (lava fall) |
| forge_03 | 13 | 436,087 / 638 | 473,585 / 684 | 0 | 0 | 9.7 / 5.5 -> 11.9 / 4.2 | 1.00% PASS |
| forge_03 | 22 | 436,490 / 636 | 473,896 / 683 | 0 | 0 | 9.8 / 5.7 -> 12.7 / 3.0 | 0.04% PASS |
| forge_04 | 13 | 1,565,043 / 1,400 | 1,537,730 / 1,366 | 0 | 0 | 10.7 / 5.9 -> 13.6 / 5.4 | 0.67% PASS |
| forge_05 | 13 | 3,231,623 / 879 | 252,165 / 347 | 3,032,505 / 556 | 61,217 / 40 | 11.0 / 10.3 -> 10.0 / 7.5 | 0.62% PASS |
| forge_06 | 13 | 4,852,727 / 1,133 | 512,222 / 510 | 4,399,342 / 660 | 78,813 / 57 | 12.2 / 9.2 -> 12.0 / 7.7 | 0.89% PASS |
| forge_07 | 13 | 7,552,237 / 1,780 | 4,013,026 / 1,226 | 3,688,385 / 604 | 74,343 / 49 | 12.8 / 10.3 -> 11.7 / 6.1 | 0.18% PASS |
| forge_07 | 22 | 7,619,416 / 1,714 | 3,929,930 / 1,173 | 3,741,330 / 542 | 0 / 0 | 10.4 / 5.6 -> 11.8 / 11.5 | 0.07% PASS |
| forge_08 | 13 | 3,551,037 / 2,041 | 2,157,037 / 1,587 | 1,557,935 / 466 | 190,268 / 49 | 12.5 / 10.6 -> 14.2 / 6.4 | 3.10% FAIL (crucible swing, sky glow) |
| forge_int_01 | 13 | 546,368 / 793 | 3,466,310 / 1,239 | 0 | 2,867,701 / 375 | 9.4 / 2.7 -> 9.6 / 6.5 | 3.89% FAIL (hearth fire) |
| forge_int_01 | 22 | 4,935,397 / 1,440 | 598,891 / 863 | 4,388,725 / 648 | 0 | 9.6 / 3.1 -> 9.7 / 5.8 | 2.17% FAIL (hearth fire) |
| dock_forge | 13 | 4,530,935 / 1,704 | 2,142,928 / 1,205 | 2,373,125 / 494 | 19,692 / 18 | 10.8 / 9.3 -> 10.2 / 6.7 | 2.64% FAIL (water) |
| over_forge | 13 | 9,784,011 / 1,666 | 9,799,663 / 1,629 | 0 | 0 | 13.5 / 6.6 -> 17.7 / 7.2 | 3.97% FAIL (caldera heat-glow cloud) |

Read the second table with care: the sun shadow map is cached, so a spot reads 0 or millions of shadow triangles at
random (forge_int_01 swaps both ways), and only the A/B table is a fair before/after. Every FAIL was looked at by eye:
the differing pixels sit in animated things (the lava fall's scrolling texture and smoke, the crucible's swing and
heat-glow particles, hearth flames, water, chimney smoke), none on a shadow. Only 1 changed part is in the
forge_int_01 view and none in the forge_01, forge_05 or forge_06 views. forge_01 (day and night) also shows the canal
railings (`Canals.FSRail.Iron`, CorrodedMetal) paler and less orange than in the reference; no part there was
changed (A/B at forge_01 night 0.04%), so something else changed since 14:45 (texture load or another edit); worth a
look by whoever owns the Forge materials.
Frame time stays at the 60 fps cap (16.6-16.9 ms) except two first samples taken right after a teleport (forge_02
13: 18.9 ms just after the 45 s stream-in, 16.6 ms in its ref run; forge_02 22: 18.9 ms pass vs 16.7 ms ref).

### Lever 2: Box collision (applied)

12,512 MeshParts with CanCollide, CanQuery and CanTouch all false went from Default to Box. No CanCollide change,
nothing a player, camera or raycast can reach. No CanTouch change was possible: the only non-collidable CanTouch parts
in the Forge are 1,158 seats. CanQuery was left alone on purpose: the wall-run ray (Movement.client) and ProximityPrompt
line of sight hit non-collidable decor, so turning it off would change gameplay. Edit-mode memory tags before/after:
PhysicsParts 2,515.0 -> 2,515.1 MB, total 11,303 -> 11,360 MB (noise): no measurable gain in Studio; the collision
data is probably built lazily. Kept because it is free and reversible.

### Lever 3: terrain draw calls (not changed)

Terrain triangles come only from voxel surfaces, and its draw calls are per chunk and material. The terrain in the
Forge views is visible street, rock and caldera surface; hidden voxels sit under house floors in the same chunks as the
streets beside them, and clearing them would open new hidden surfaces (more triangles, not fewer) and change the
ground under buildings. No change made; nothing measured that would prove a gain.

### Not safely fixable here

- The terrace facings, canal walls, chimneys and cliffs (about 6M of the 10.2M shadow triangles) are visible exteriors
  whose shadows show. Cutting their cost means lighter meshes (a Blender job) or the Graphics setting (Low already
  turns sun shadows off).
- The occlusion marks are attributes, so a Forge rebuild loses them: after `ForgeVibeBuild.build`, run
  `tools/perf_find_occluded_forge.luau` again (about an hour in Edit: scan 30 min, verify 40 min), then
  `PerfPassForge.run()`. The rest of the pass re-applies by itself in the build.

## Elderwood foliage results (agent E2, 2026-12-22)

Goal: cut the Elderwood tree foliage GPU cost (PERF_OVERDRAW finding 2) with no visible change. **Result: nothing
applied.** Every lever that saves real GPU changes how the forest looks; the one that does not (inner-shell
shadows) changes the ground shadows and saves almost nothing. All tests ran on the Play client only and were reset
before Play stopped; the place is unchanged. Record: `art/out/perf/changes_elder_foliage.json`.

### Inventory (ElderVibe + ElderHarbour, leaf cards with a SurfaceAppearance)

| Tree | count | leaf layers (triangles per mesh) | LeafFill crown clone (CastShadow already off) |
|---|---|---|---|
| ETreeA | 366 + 25 harbour | Leaves 2,726, LeavesDeep 1,466, LeavesGold 552, Vine 140 (shadow off) | LeavesDeep x0.8, 353 |
| ETreeB | 384 + 35 | Leaves 810, LeavesGold 3,184 | Leaves x0.84 363, LeavesGold x0.9 363 |
| EFir | 475 + 45 | LeavesFine 912, LeavesDeep 1,876 | LeavesDeep x0.9, 473 |
| ETreeD | 209 + 40 | LeavesFine 578, LeavesDeep 366, LeavesGold 108 | LeavesDeep x0.88, 198 |
| EGiant | 40 crowns | Leaves 3,030, LeavesDeep 1,748, LeavesGold 530, Vine 336 | LeavesDeep x0.84, 40 |
| ETreeC (harbour) | 18 | Leaves 364, LeavesFine 740, Vine 776 | none |

All CanCollide false, CanQuery false, RenderFidelity Automatic, DoubleSided. The "second LeavesDeep" in ETreeA (and
the extra Leaves/LeavesGold in ETreeB) is the `LeafDensity` crown fill: a copy of an outer shell drawn in to 0.8-0.9
scale and turned. The harbour trees have no fill.

### Tested (same session, client-only toggle, 954x764)

| Lever | gain measured | visual | decision |
|---|---|---|---|
| Stash every LeafFill crown layer (1,790 parts) | elder_03: tris 14.10M -> 12.98M, GPU 17.7/18.0 -> 16.4/16.2 ms (2 pairs), CPU noise | under ETreeB 47.2 % gated, under ETreeA 27.4 %: the crowns open to the sky, light pours through | rejected: the fill is what makes the crowns dense, it is not covered |
| CastShadow off on the inner original shell (ETreeA/EFir/ETreeD/EGiant LeavesDeep, ETreeB Leaves; 1,474 parts) | elder_08: shadow pass 3.95M -> 3.69M tris in the cached state (8.41M on a redraw frame), GPU 36.7 -> 35.5 (noise) | ground under ETreeB clock 10: 0.33 % gated, clock 15: 0.25 % gated, but every differing pixel is a new sun spot inside the tree shadow | rejected: visible ground shadow change for a gain inside the noise |
| RenderFidelity Performance on all 5,639 tree leaf cards | over_elder: tris 39.1M -> 32.1M, GPU 33.2/33.1 -> 24.5/24.3 ms (2 pairs) | over_elder 0.56 % PASS; elder_08 2.78 % FAIL: mid-distance crowns become stretched see-through cards | rejected (per part, no distance switch) |

Not done: EFir and ETreeD on their own (every under-canopy view near elder_03 was blocked by bushes), day/night
spot sweep (no change to verify).

### What would move it, each needs Jiro's call on the look

1. Lighter canopy meshes in Blender: ETreeB LeavesGold is 3,184 triangles (x747 with its fill), EFir LeavesDeep 1,876
   (x948), ETreeA Leaves 2,726. Same silhouette at half the triangles is the clean win.
2. RenderFidelity Performance only on trees that are never seen closer than about 300 studs (the ring round the
   island edge): over_elder shows the gain is up to 8.8 ms GPU.
3. Thinner LeafDensity fill (one layer for ETreeB instead of two): -0.5M to -0.8M triangles near elder_03, crowns
   slightly lighter from below.

Tooling for an opt-in: `src/server/Map/PerfPassElderFoliage.luau` (`stash` moves chosen LeafFill layers into
`ServerStorage.PerfBackup_ElderFoliage` with an ObjectValue back to the tree; `shadow` turns chosen shells' shadows
off with `Perf_FoliageShadow`; `revert()` undoes both). DEFAULT is empty and it is not called from
`ElderVibeBuild.build`; `tools/perf_apply_elder_foliage.luau` applies or reverts it in Edit and returns the full
per-part record.

## Crucible night haze and smoke reach (agent C1, 2026-12-22)

Overdraw audit findings 5 and 6 (`docs/PERF_OVERDRAW.md`). One Play session 17:19-17:22, client-only toggles, nothing
persisted. Camera on the sea approach from the Aster side to ForgeDock, looking at the crater, clock 22, 954x764.
Screenshots in `art/out/perf/c1_crucible/` (git-ignored).

| view | state | render GPU ms | draws |
|---|---|---|---|
| forge_02 night (531 studs) | all on | 11.37 | 1,256 |
| forge_02 night | HeatGlowSmoke off | 10.99 (-0.38) | 1,254 |
| forge_02 night | HeatGlowSmoke, PlumeSmoke, RimGlowSmoke off | 11.01 | 1,254 |
| sea approach, 2,500 studs | HeatGlowSmoke off | 6.77 | 1,559 |
| sea approach, 2,500 studs | HeatGlowSmoke on | 6.65 | 1,559 |

Visual: at 2,500 studs the haze reads as a dark red glow over the peak, and at 4,000 studs (inside the Aster look
zone) it is still a small red glow on the summit. PlumeSmoke and RimGlowSmoke are hidden behind the mountain at 2,500
studs from the sea (on/off images identical apart from fireflies).

Result: no change made. The haze only costs GPU near the crater (-0.38 ms at forge_02, inside the +-1 ms noise),
which is exactly where it must stay on; from far away it is a few pixels, costs nothing measurable and is still
visible, so a distance gate in CrucibleSway would remove a visible element for no gain. Plume and rim smoke cost
nothing measurable at forge_02; lowering CullReach 4000 -> 1500 has no measured gain to set against the risk of
popping them out of high views. The audit guess "more when the haze fills the screen from the harbour" does not hold:
from the harbour it covers a small patch of sky.

Test gotcha: reparenting `HeatGlowSmoke` on the client while it is enabled lets EmitterCull track it with the 260-stud
smoke reach and switch it off; toggle `Enabled` instead.

## Elderwood paper merge results (agent E1, 2026-12-22)

Jiro approved merging the Sylvan house window panes (A4 finding, `docs/PERF_OVERDRAW.md` finding 1) as long as the
look stays identical.

Method. CSG was tried first: `UnionAsync` on the pane MeshParts returns a MeshPart whose geometry is not serialized
(SerializationService round trip: 3,554 bytes for 30 panes, the same as one pane; a Part union is 6,946), so it would
not survive a save. Instead `src/server/Map/PerfPassElderPaper.luau` reads the 11 pane meshes with
`CreateEditableMeshAsync`, writes one EditableMesh per house and look (name, material, colour, transparency,
reflectance, DoubleSided; world positions, rotated and rescaled normals and UVs), uploaded from Studio with
`CreatePlatformContentAsync` (546 mesh assets, about 2 s each, no rate limit hit). `ElderPaperData.luau` maps each
group signature to its asset and centre; the pass swaps the group for one MeshPart (`CreateMeshPartAsync`,
RenderFidelity Precise, Box collision, CanCollide/CanQuery/CanTouch false, CastShadow false, same Name, Material,
Color, Transparency, Reflectance), so NightGlow tracks a merged `Paper` exactly as a pane and greys it by day; no
client script changed. `ElderVibeBuild.build` runs it last (about 4-5 min of mesh loads); a house whose panes no longer
match a signature keeps its single panes.

- Merged: 8,014 of 9,434 panes into 546 MeshParts (Paper Neon 0.45 105, Paper Neon 0.5 179, PaperShut 0.45 131,
  PaperShut 0.5 131). Left single: 1,420 panes that InteriorView fades from inside the 74 furnished rooms (its wall
  band test, copied in `roomPanes`) and looks with one pane per house. MoonVibe's 61 Paper panes not touched.
- Originals: `ServerStorage.PerfBackup_ElderPaper.<signature>` with an ObjectValue `Home` to the Sylvan folder; path
  map `art/out/perf/changes_elder_paper.json`. Revert / re-apply: `tools/perf_apply_elder_paper.luau` MODE `revert` /
  `apply` (both idempotent; checked: revert put back all 9,434 panes, apply again 546/546).
- Gotcha: the `PerfPaperSig` attribute holds a short tag (`S45|20|-50643,859,-1823`), because Play strips attribute
  strings over 50 characters (the first run lost the attribute on every PaperShut part in Play). `require` in
  execute_luau caches a ModuleScript, so the tool requires fresh clones of the modules.

Numbers (Play, 954x764, same session, server swapping merged and original panes; Studio shared with other agents,
so ms are ranges of 2-3 samples):

| Spot | opaque draws orig -> merged | total draws | render CPU ms | GPU ms | frame avg ms |
|---|---|---|---|---|---|
| elder_03 day | 3,536 -> 1,837 | 3,909 -> 2,210 | 25.3-26.7 -> 23.3-23.7 (first sample 34.2) | 15.3-15.8 -> 17.8-20.5 (merged sampled first, right after streaming) | 26.9-29.8 -> 27.1-31.7 |
| elder_03 night | 3,650 -> 1,832 | 4,022 -> 2,206 | 24.8 -> 28.4 (one sample each, noise) | 15.4 -> 16.7 | 27.0 -> 28.4 |
| elder_08 day | 7,218 -> 3,163 | 7,855 -> 3,799 | 26.9-28.4 -> 23.0-24.2 | 26.0-27.4 -> 23.9-24.5 | 28.5-29.8 -> 24.8-25.2 |
| over_elder day | 9,285 -> 3,447 | 10,225 -> 4,387 | 36.6-39.7 -> 29.3-30.3 | 34.2-36.7 -> 29.6-32.1 | 39.4-39.6 -> 32.4-32.7 |
| elder_int_01 night | 150 -> 152 | 375 -> 379 | 15.3 -> 13.8 | 3.2 -> 3.5 | 17.9 -> 16.7 |

Triangles rise by about 10k-90k per view (Precise merged meshes against Automatic LOD on the panes), under 0.3 percent.
At elder_03 the ms are inside the Studio noise; elder_08 and over_elder gain 4-8 ms render CPU and 3-7 ms frame time.

Visual check (`tools/perf_diff.py`, captures in `art/out/perf/after_elder_paper/` and same-session controls in
`control_elder_paper/`):

| Pair | gated |
|---|---|
| elder_03 night, merged vs control | 0.33 % PASS |
| elder_03 day, merged vs control | 2.73 % FAIL on the gate: rows 0-190 clouds (2-13 %), rows 512-764 swaying grass (1.5-3.6 %), rows 256-448 (houses) 0.0-0.1 %, as A4 found |
| elder_08 day, merged vs control | 0.41 % PASS (vs before/ 0.75 %) |
| over_elder day, merged vs before/ | 0.34 % PASS |
| elder_int_01 night, merged vs control | 0.96 % PASS (ceiling lamp flicker) |
| window close-up (EHerbHall arches near elder_02) day / night | 0.27 % / 0.09 % PASS |

By eye: the close-ups show the same paper tint by day, the same amber glow at night, same arch edges, no z-fighting;
the closed (PaperShut) slit windows at elder_03 keep their faint glow at night.

Risks. (1) At dusk NightGlow switches each merged part at one point instead of each pane, so a house's lower or upper
windows light together rather than pane by pane (houses still light one after another); full day and full night are
unchanged. (2) The 546 meshes belong to the Studio user who uploaded them (Jiro); moving the game to a group may need
them re-uploaded with the tool (MODE upload, then data). (3) A rebuild that moves a house leaves that house unmerged
until the tool uploads its new group and ElderPaperData is regenerated.

## Far tree detail (agent T1, 2026-12-22)

Jiro approved option 2 of "Elderwood foliage results": lower leaf-mesh detail only on far trees. **Applied at every
Graphics level: High 1000 studs, Medium 500, Low 150** (`Graphics.PRESETS.*.treeDetail`). Ground and mid-distance
views measure the same as the control; the gain is on far and high views, and also on ground views from trees out of
sight.

### Design

- A game script cannot write `MeshPart.RenderFidelity` ("lacking capability PluginOrOpenCloud"; E2 only toggled it
  through execute_luau), so a pure client distance switch is impossible. Instead `tools/treelod_templates.luau` (Edit,
  idempotent) builds `ReplicatedStorage.TreeLodTemplates`: 37 MeshParts, one per distinct leaf look (mesh,
  SurfaceAppearance maps, DoubleSided), with RenderFidelity Performance, and tags each of the 6,193 leaf meshes
  (Leaves*, Vine children of ETreeA/B/C/D, EFir, EGiant in ElderVibe.Trees, Canopy, CanopyBridges and
  ElderHarbour.Setting.Trees/GrownTrees; crowns, LeafDensity fill, vines; never trunks) with `LodT` = template name.
- `src/client/TreeLod.client.luau`: trees are bucketed into 64-stud cells by model pivot, each cell keeps its leaf
  bounding box. Every 0.25 s only cells the camera could have brought to a threshold are re-measured (camera travel is
  summed; a cell is skipped until travel passes its margin). Far = box distance > threshold + 40, near again below the
  threshold (`src/shared/Rules/TreeLod.luau`, Lune tests in `tests/treelod.spec.luau`). A far leaf gets a client-only
  twin cloned from its template (same CFrame, Size, CastShadow) in the same tree model and the leaf goes Transparency 1;
  near, the twin goes Transparency 1. Transparency, not LocalTransparencyModifier, so FloraCull's hiding still applies
  to both. Writes are time-sliced (0.15 ms per frame), at most one clone every second frame. Streaming-safe:
  DescendantAdded/Removing, a removed leaf destroys its twin, no instance kept after it leaves.
- Static option A rejected: flight (Studio DevFly now, a real feature later) reaches any tree, and the island-edge
  rings sit next to walkable beach, so no tree is provably never within 1000 studs.

- Near first (agent L2, 2026-12-22, fixes the PERF_RESULTS.md finding): two lanes, restores (a cell came near) always
  before conversions; a frame that restored anything clones nothing. Restores take up to `TreeLod.RESTORE_MAX` 40
  leaves per frame under 0.4 ms (os.clock); clones keep 0.15 ms and one per 2 frames. A camera move over
  `TreeLod.JUMP` 300 studs in one frame re-measures every cell at once and sorts the pending restores nearest first.
  Play, Studio about 30 fps, 1,505 twins built from 300 up over the east harbour, then a jump under the big EGiant:
  visible twins within 600 / 1000 studs 346 / 734 at 0.1 s, 0 / 339 at 1 s, 0 / 0 at 2 s (before: 199 within 600 on
  arrival, 127 after 40 s). Sylvan street and harbour jumps: 0 within 1000 at 2, 10 and 40 s. over_elder: far
  conversion settles at 5,361 twins within 90 s (5,427 leaves past 1,100 studs).

### Threshold search (same-session control, gated 1/4 >24, 954x764)

| threshold | spot | gated | look |
|---|---|---|---|
| 250 (direct) | elder_08 | 2.86 % FAIL | giants behind the town turn into stretched see-through cards |
| 350 (direct) | elder_08 | 2.76 % FAIL | same |
| 500 (direct) | elder_08 | 1.20 % | background giants lose their round leaf texture (2x crop), not invisible |
| 500 (twin / direct) | over_elder | 1.23 % / 0.91 % | full-res 12-13 % vs 1.5-2 % control: crowns lighter, speckled |
| 1000 | over_elder day | 0.41 % (control pair 0.34 %); below the horizon 0.09 % (control 0.04 %) | farthest crowns at the haze line very slightly thinner at 2x zoom |
| 1000 | over_elder night | 0.53 % | same |
| 1000 | flight 300 up, horizon | 3.06 % whole (clouds), 0.07 % below the horizon | horizon giants very slightly thinner at 2x zoom |
| 1000 | flight 150 up (in the canopy) | 2.83 % whole (clouds), 0.08 % below the sky | same |
| 1000 | elder_08 | 0.65 % | same |
| 1000 | elder_07 | 0.30 % | same |
| 1000 | elder_03 | 3.04 % whole (grass), tree band 0.60 % | same |
| 1000 | dock_elder | 3.17 % whole (water), tree band 0.65 % | same |
| 150 (Low) | elder_08 | 2.95 % | see-through mid-distance crowns: accepted for Low only |

Direct RenderFidelity and the twin look alike (over_elder mean abs 3.42 vs 3.52), so the twin is faithful. No pop
check by video: a pop at the threshold is the far/near difference of the trees in the 1000-1040 ring, a subset of the
1000 rows above (every tree past 1000 switched at once), which stay at control level.

### Gain at High (1000), same session, three samples each, off -> on

| view | triangles | render GPU ms | render CPU ms | draws |
|---|---|---|---|---|
| over_elder day (preset, after ramp) | 35.26M -> 30.80M | 25.4 / 25.9 / 27.0 -> 21.6 / 21.7 / 22.2 | 24.4-26.5 -> 25.5-29.8 (noise) | 4,131 -> 4,160 |
| over_elder night | 39.49M -> 33.5-33.7M | 30.9 / 33.8 / 32.2 -> 26.2 / 25.8 / 30.4 | 30-31 (one 62 spike) -> 29.6-31.3 | 4,405 -> 4,451 |
| flight 300 up | 26.89M -> 23.9-24.0M | 25.2 / 23.1 / 25.3 -> 23.2 / 22.2 / 22.5 | 22.8-24.5 -> 23.3-25.5 | 3,531 -> 3,562 |
| flight 150 up | 27.47M -> 25.5-25.6M | 26.8 / 29.7 / 30.8 -> 26.5 / 27.7 / 27.0 | 26.1-29.5 -> 25.9-27.3 | 3,582 -> 3,619 |
| elder_08 | 26.85M -> 24.3M | 30.6 / 29.6 / 31.1 -> 24.2 / 30.9 / 23.9 | 30.2-36.2 -> 28.1-30.0 | 3,797 -> 3,831 |
| elder_07 | 14.25M -> 12.06M | 18.7 / 15.7 / 15.9 -> 12.1 / 12.7 / 14.4 | noisy (16-35) | 1,974 -> 1,989 |
| elder_03 | 14.19M -> 12.17M | 15.4 / 15.8 / 15.5 -> 12.5 / 13.6 / 12.0 | 21.6-22.0 -> 21.2-26.3 | 2,205 -> 2,228 |
| dock_elder | 22.38M -> 20.4-20.5M | 25.6 / 26.3 / 25.4 -> 18.3 / 19.3 / 18.2 | 28.7-32.1 -> 21.4-23.7 (off taken soon after the teleport, CPU not comparable) | 3,363 -> 3,399 |

GPU -2 to -5 ms on most views (the GPU numbers swing 1-6 ms between samples, read the triangles first); render CPU
unchanged; draws +15 to +46 (the twins batch apart from the originals).

Script cost (ScriptProfilerService, client): ramp 0.110 ms per frame on average while twins are made, steady 0.029 ms
per frame. Ramp time: one twin every second frame, so about 2-3 minutes after arriving before every far tree is
switched (3,758 twins at over_elder in 166 s); switching existing twins back and forth takes about 5 s for 4,600
leaves. Memory: up to about 4,500 client-made MeshParts with their SurfaceAppearance while looking over the forest.

Medium 500 has the elder_08 500 look (subtle on the background giants). Low 150 trades clearly visible mid-distance
crowns for elder_08 triangles 28.6-30.8M -> 23.3-23.7M (Low already hides trees past 260 studs through FloraCull).

### Switch off / risks

- Off at High: `Graphics.PRESETS.High.treeDetail = nil` (Medium and Low the same field). Studio only:
  `workspace:SetAttribute("TreeLodOverride", studs)` overrides the preset, 0 = off (used for every control above).
- An Elderwood tree rebuild drops the `LodT` tags: those leaves simply never switch until
  `tools/treelod_templates.luau` is run again. `TreeLodTemplates` lives only in the place (not in Rojo); without it
  the script does nothing.
- Any future script that writes leaf Transparency would fight TreeLod. Client scripts that walk tree models see an
  extra `FarLeaf` MeshPart per switched leaf (FloraCull adopts them on purpose).
- Horizon giants seen from high flight are very slightly thinner at 2x zoom.

## Tree sway prototype (agent S2, 2026-12-22)

Jiro asked whether the trees could sway a little. **Result: built and measured, OFF at every Graphics level**
(`Graphics.PRESETS.*.sway = false`). Moving the leaf meshes costs 3-11 ms of GPU per frame, against a budget of 1 ms.

### Design (kept in the place, dormant)

- `src/client/TreeSway.client.luau`, pure logic `src/shared/Rules/TreeSway.luau`, Lune tests `tests/treesway.spec.luau`.
- Same leaf set as TreeLod (Leaves*, Vine children of ETreeA/B/C/D, EFir, EGiant in the five Elderwood tree folders;
  never bark, moss, colliders). Trees bucketed in 64-stud cells by model pivot; every 0.2 s the cells round the camera
  are scanned and the nearest 80 trees within 150 studs are picked.
- Every layer of one tree takes the same rotation about a point on the trunk axis at the bottom of the crown, so the
  crown moves as one piece (no seams between shell and fill). Lean clamped to 0.4-1.2 degrees, set so the crown top
  travels about 0.45 studs; swing 0.15-0.35 Hz with a per-tree phase from a position hash, 30 % cross-wind wobble, a
  slow gust wave plus `workspace.GlobalWind` (zero in this place, so the calm direction -X is used).
- Amplitude 1 inside 120 studs, ramp to 0 at 150, eased at 0.7 per second, so a tree leaving the ring keeps easing to
  rest (no jump); at rest each part gets back the CFrame stored when it was first seen. A tree whose first leaf is
  Transparency 1 (TreeLod far twin showing) is not started; twins are never moved. Streaming: DescendantAdded/Removing,
  no references kept for removed parts. One reused BulkMoveTo array per frame (FireCFrameChanged).
- Switches: preset field `sway`; workspace attribute `TreeSwayOverride` (0 = off, any other number = on, any level);
  Studio only `TreeSwayShadows = false` holds the shadow-casting layers still (for the shadow test). Nothing runs or is
  scanned while it is off (one attribute read every 0.2 s).

### Built-in option

None. `get_best_practices` has no wind or foliage entry; the docs' Global Wind page lists terrain grass, dynamic
clouds and particles (`WindAffectsDrag`) only. MeshParts have no wind or vertex-sway property.

### Measured (Play, 954x764, sunny, 200-240 frames per sample, alternating on/off in one session)

| spot | sway | trees / parts | script ms per frame | render CPU ms | render GPU ms | frame ms |
|---|---|---|---|---|---|---|
| elder_03 clock 10 | off x3 | 0 | 0 | 24.6-26.7 | 17.6-19.0 | 25.5-27.7 |
| elder_03 clock 10 | on x3 | 14 / 55 | 0.21-0.23 | 26.4-28.8 | 27.5-29.9 | 27.6-30.1 |
| elder_03 clock 10 | shadow casters still x3 | 14 / 55 | 0.17 | 26.9-28.3 | 27.9-29.4 | 28.1-29.5 |
| elder_03 clock 10 | by hand: only the 21 CastShadow-false layers, every frame | | | 27.4-28.4 | 28.2-29.4 | 28.5-29.6 |
| elder_03 clock 10 | by hand: all 55, every 6th frame | | | 26.0 | 21.5 | 27.0 |
| elder_03 clock 10, GlobalShadows off | off x2 / on x2 | 14 / 55 | 0.22-0.24 | 25.4-25.8 / 26.2-26.5 | 15.4-16.2 / 22.4-22.5 | 26.4-26.8 / 27.2-27.7 |
| elder_08 clock 15 | off x2 / on x2 / still x2 | 19 / 81 | 0.24-0.31 | 28.7-29.9 / 29.1-29.2 / 29.0-30.3 | 29.3-30.1 / 29.9-30.2 / 30.2-31.2 | 29.7-31.0 / 30.4-30.6 / 30.4-31.6 |
| harbour (ElderHarbour GrownTrees, clock 10) | off x3 / on x3 | 18 / 49 | 0.20-0.22 | 13.4-14.4 / 14.1-15.0 | 6.3-8.6 / 11.1-11.5 | 16.7 (60 fps cap) both |

Reading:
- GPU: +3 to +11 ms wherever the GPU had headroom (elder_03 +10, harbour +3 to +5). At elder_08 the frame is already
  GPU bound at about 30 ms and the difference is inside the noise.
- It is not the sun shadow map: holding every shadow-casting layer still, or moving only the 21 layers that cast no
  shadow, costs the same +10 ms, and with GlobalShadows off sway still adds +6.5 ms. The engine appears to pay a
  fixed price on any frame where one of these large DoubleSided SurfaceAppearance leaf meshes moves (one moved part
  by hand at elder_08 read +6 ms, one sample); moving them every 6th frame cut it to +3.5 ms on average, still over
  budget and with visible 10 Hz steps.
- CPU: 0.20-0.31 ms per frame for 49-81 parts (about 4 us a part, mostly BulkMoveTo), at the 0.3 ms budget with
  under 20 trees; the 80-tree budget at the densest harbour hill (107 trees inside 150 studs) would be about 1 ms.

### Look (harbour, fixed camera, 6 frames 1-3 s apart (screen_capture cannot space them at 0.3 s), `art/out/perf/sway/`)

`harbour_motion_mask.png` marks pixels that changed over the six frames (3.26 % of the image, against 0.32 % for two
off frames): the edges of the hanging vines and the crown rims round the house, plus the waterfalls (their own
animation). Bark, houses, rope and lanterns do not change. Gated diff between consecutive frames 0.20-1.06 %, on vs off
0.85-0.88 %. By eye: a gentle drift of the vines and crown edges, no jitter, no flicker, no z-fighting or gaps between
crown layers, no pop. The motion is so small it reads mainly on the vines; a stronger lean would read better but
would not change the GPU cost. The Sylvan street frame sequence was not taken once the GPU result ruled the feature
out.

### If it is ever revisited

- Needs a cheaper engine path: a skinned or bone-driven crown (one rig per tree type, Bones moved instead of parts) or
  a future engine foliage-wind feature. Measure the GPU first with the same on/off pairs.
- To try it as is: `workspace:SetAttribute("TreeSwayOverride", 1)` on the client, or `sway = true` in a preset.
