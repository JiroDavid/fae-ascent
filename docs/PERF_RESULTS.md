# Performance results: final verification (2026-12-22)

Agent V1, read-and-measure pass after every optimisation of 2026-12-22 (A1 Aster, A2 Forge, A3 Moonmere, A4 Elderwood,
E1 Elderwood paper merge, T1 far tree detail, O1/P1 Graphics menu, F1 Luau fixes; E2 foliage and C1 crucible applied
nothing). Before = the re-baseline in [PERF.md](PERF.md) ("Baseline numbers"). After = this pass: 64 captures (44 spots,
20 of them also at night), 954x764, High, 3 samples of 90 frames each, median shown. Images in
`art/out/perf/final/` (controls in `art/out/perf/final/checks/`). No game content was changed by this pass.

**Read the frame ms with care.** Studio caps at 60 fps (16.67 ms), so most street spots read 16.7 both ways. Studio was
more loaded in this pass than in the baseline (Edit `task.wait()` about 37 ms, a console flooded with TexturePack
upload failures): over_moon has identical triangles and draws before and after (16.52M, 1,576) but reads 19.00 -> 22.09
ms, and the Aster high views read 2-3 ms slower with fewer draws. So a slower frame with equal or fewer draws and
triangles is load drift, not a regression. Draws and triangles are exact counts and are the trustworthy columns.
Night triangle totals include the sun or moon shadow pass, which flips between a cached map and a redraw (sample to
sample spikes of several million), so night triangle changes are only indicative.

## Summary by area

| Area | spots | draws total before -> after | median draws change | tris total before -> after | median tris change | median ms change | median GPU change |
|---|---|---|---|---|---|---|---|
| aster | 16 | 60,590 -> 59,869 (-1 %) | -1 % | 65.4M -> 65.2M (-0 %) | -0 % | +0.15 ms | -0.5 ms |
| forge | 16 | 21,852 -> 17,984 (-18 %) | -14 % | 62.0M -> 40.2M (-35 %) | -20 % | +0.00 ms | -1.6 ms |
| moon | 16 | 23,560 -> 23,300 (-1 %) | -1 % | 89.2M -> 86.9M (-3 %) | -1 % | +0.05 ms | -0.4 ms |
| elder | 16 | 50,595 -> 28,009 (-45 %) | -28 % | 181.0M -> 141.3M (-22 %) | -13 % | +0.88 ms | -1.5 ms |

- **Elderwood** gained most: -45 % draws in total (the paper merge: elder_03 3,955 -> 2,294, elder_08 8,892 -> 4,056,
  over_elder 10,233 -> 4,425, dock_elder 7,298 -> 3,507) and -22 % triangles (far tree detail: over_elder 39.4M -> 32.7M,
  elder_08 35.5M -> 23.9M). GPU at the heavy views: elder_08 32.0 -> 28.3 ms, over_elder 30.5 -> 27.8, dock_elder
  23.2 -> 21.1. Frame ms at the worst views barely moved (CPU bound, and the session was slower).
- **Forge**: -18 % draws, -35 % triangles, mostly from shadows of occluded parts (forge_05 3.23M -> 0.25M,
  forge_06 4.85M -> 0.52M, forge_07 7.55M -> 3.98M, dock_forge 4.53M -> 2.23M). Median GPU -1.6 ms.
- **Aster**: draws -1 % (aster_07/08 and over_aster about -150 each); triangles flat. The A1 levers (shadow, collision,
  MeshId dedup) were never expected to move draws much.
- **Moonmere**: draws -1 %, triangles -3 % (interior moon_int_01 -9 % / -11 %); the A3 levers are collision and shadow
  only.

## Worst 10 spots now (median frame ms of 3 samples)

| Spot | ms | CPU | GPU | tris | draws |
|---|---|---|---|---|---|
| over_elder day | 34.92 | 32.2 | 27.8 | 32.72M | 4,425 |
| elder_08 day | 32.72 | 36.5 | 28.3 | 23.85M | 4,056 |
| elder_03 night | 27.18 | 28.9 | 15.8 | 12.56M | 2,297 |
| elder_03 day | 26.93 | 25.3 | 16.5 | 12.70M | 2,294 |
| dock_elder day | 26.67 | 27.5 | 21.1 | 20.75M | 3,507 |
| elder_04 day | 24.66 | 22.6 | 7.7 | 1.58M | 881 |
| over_moon day | 22.09 | 21.0 | 13.5 | 16.52M | 1,576 |
| aster_07 day | 21.96 | 20.9 | 13.1 | 10.93M | 10,111 |
| elder_07 night | 21.73 | 18.5 | 14.4 | 12.03M | 2,014 |
| elder_07 day | 21.54 | 20.9 | 15.2 | 12.11M | 2,018 |

All ten are Elderwood except over_moon and aster_07. elder_04 (24.7 ms at 1.6M triangles, 881 draws, GPU 7.7) is CPU
bound, as in the baseline (23.9 ms).

## Every spot

| Spot | ms before | ms after | draws before | draws after | change | tris before | tris after | change | GPU ms b/a |
|---|---|---|---|---|---|---|---|---|---|
| elder_01 day | 16.66 | 17.02 | 951 | 818 | -14 % | 0.97M | 0.90M | -7 % | 6.2 / 5.9 |
| elder_01 night | 16.72 | 17.74 | 952 | 820 | -14 % | 0.97M | 0.90M | -7 % | 6.2 / 4.8 |
| elder_02 day | 16.67 | 16.68 | 1,195 | 1,155 | -3 % | 6.73M | 4.18M | -38 % | 10.9 / 9.0 |
| elder_02 night | 16.66 | 16.66 | 1,286 | 534 | -58 % | 8.00M | 0.85M | -89 % | 9.5 / 4.0 |
| elder_03 day | 25.83 | 26.93 | 3,955 | 2,294 | -42 % | 14.44M | 12.70M | -12 % | 15.5 / 16.5 |
| elder_03 night | 26.54 | 27.18 | 4,063 | 2,297 | -43 % | 14.44M | 12.56M | -13 % | 15.7 / 15.8 |
| elder_04 day | 23.93 | 24.66 | 922 | 881 | -4 % | 1.88M | 1.58M | -16 % | 9.2 / 7.7 |
| elder_05 day | 16.66 | 17.73 | 1,790 | 1,656 | -7 % | 4.43M | 4.45M | +1 % | 8.2 / 7.8 |
| elder_06 day | 17.67 | 18.76 | 699 | 741 | +6 % | 0.92M | 0.97M | +6 % | 6.1 / 5.0 |
| elder_07 day | 19.99 | 21.54 | 3,694 | 2,018 | -45 % | 14.27M | 12.11M | -15 % | 16.2 / 15.2 |
| elder_07 night | 21.57 | 21.73 | 3,845 | 2,014 | -48 % | 14.27M | 12.03M | -16 % | 16.5 / 14.4 |
| elder_08 day | 31.12 | 32.72 | 8,892 | 4,056 | -54 % | 35.47M | 23.85M | -33 % | 32.0 / 28.3 |
| elder_int_01 day | 16.63 | 17.96 | 409 | 398 | -3 % | 0.40M | 0.37M | -7 % | 3.3 / 4.1 |
| elder_int_01 night | 16.93 | 17.96 | 411 | 395 | -4 % | 0.40M | 0.37M | -7 % | 6.6 / 4.5 |
| dock_elder day | 26.75 | 26.67 | 7,298 | 3,507 | -52 % | 24.03M | 20.75M | -14 % | 23.2 / 21.1 |
| over_elder day | 34.22 | 34.92 | 10,233 | 4,425 | -57 % | 39.44M | 32.72M | -17 % | 30.5 / 27.8 |
| aster_01 day | 16.67 | 16.66 | 1,061 | 1,050 | -1 % | 1.17M | 1.17M | -0 % | 5.4 / 3.9 |
| aster_01 night | 16.67 | 16.66 | 1,062 | 1,051 | -1 % | 1.17M | 1.17M | -0 % | 5.2 / 4.6 |
| aster_02 day | 16.67 | 16.66 | 1,510 | 1,509 | -0 % | 1.91M | 1.91M | -0 % | 5.4 / 7.8 |
| aster_02 night | 16.65 | 16.67 | 1,578 | 1,511 | -4 % | 2.06M | 1.91M | -7 % | 4.9 / 4.5 |
| aster_03 day | 16.66 | 16.67 | 1,031 | 1,027 | -0 % | 1.18M | 1.18M | +0 % | 5.8 / 5.0 |
| aster_03 night | 16.92 | 17.57 | 1,068 | 1,037 | -3 % | 1.26M | 1.20M | -5 % | 4.6 / 5.0 |
| aster_04 day | 16.67 | 16.68 | 1,319 | 1,246 | -6 % | 1.35M | 1.30M | -3 % | 6.2 / 4.4 |
| aster_05 day | 16.68 | 16.67 | 1,166 | 1,179 | +1 % | 1.37M | 1.37M | +0 % | 5.2 / 3.7 |
| aster_06 day | 16.66 | 16.66 | 1,535 | 1,535 | +0 % | 1.58M | 1.58M | +0 % | 5.8 / 4.8 |
| aster_07 day | 18.62 | 21.96 | 10,261 | 10,111 | -1 % | 10.93M | 10.93M | -0 % | 10.6 / 13.1 |
| aster_07 night | 18.87 | 21.15 | 10,262 | 10,112 | -1 % | 10.93M | 10.93M | -0 % | 10.4 / 12.4 |
| aster_08 day | 18.63 | 21.14 | 10,196 | 10,049 | -1 % | 10.68M | 10.66M | -0 % | 10.2 / 12.0 |
| aster_int_01 day | 16.67 | 17.01 | 827 | 906 | +10 % | 0.78M | 0.84M | +7 % | 6.6 / 5.3 |
| aster_int_01 night | 16.67 | 16.96 | 828 | 908 | +10 % | 0.78M | 0.84M | +7 % | 6.6 / 4.9 |
| dock_aster day | 16.67 | 17.00 | 5,844 | 5,758 | -1 % | 6.99M | 6.95M | -1 % | 7.2 / 8.1 |
| over_aster day | 17.09 | 19.53 | 11,042 | 10,880 | -1 % | 11.24M | 11.24M | -0 % | 10.5 / 11.2 |
| forge_01 day | 16.67 | 16.67 | 932 | 932 | +0 % | 1.09M | 1.09M | -0 % | 5.4 / 4.3 |
| forge_01 night | 16.67 | 16.66 | 1,324 | 1,316 | -1 % | 5.00M | 4.50M | -10 % | 7.3 / 6.7 |
| forge_02 day | 16.66 | 16.66 | 1,651 | 1,162 | -30 % | 2.85M | 1.27M | -55 % | 10.0 / 5.2 |
| forge_02 night | 16.67 | 18.18 | 2,121 | 1,740 | -18 % | 4.04M | 3.02M | -25 % | 10.5 / 11.0 |
| forge_03 day | 16.67 | 16.66 | 638 | 680 | +7 % | 0.44M | 0.47M | +9 % | 5.5 / 3.3 |
| forge_03 night | 16.67 | 16.66 | 636 | 680 | +7 % | 0.44M | 0.47M | +9 % | 5.7 / 3.5 |
| forge_04 day | 16.66 | 16.66 | 1,400 | 1,498 | +7 % | 1.57M | 1.65M | +5 % | 5.9 / 5.2 |
| forge_05 day | 16.67 | 16.67 | 879 | 347 | -61 % | 3.23M | 0.25M | -92 % | 10.3 / 5.9 |
| forge_06 day | 16.67 | 16.87 | 1,133 | 517 | -54 % | 4.85M | 0.52M | -89 % | 9.2 / 4.0 |
| forge_07 day | 16.67 | 16.67 | 1,780 | 1,223 | -31 % | 7.55M | 3.98M | -47 % | 10.3 / 5.3 |
| forge_07 night | 16.66 | 16.67 | 1,714 | 1,178 | -31 % | 7.62M | 3.93M | -48 % | 5.6 / 5.4 |
| forge_08 day | 16.66 | 17.43 | 2,041 | 1,637 | -20 % | 3.55M | 2.21M | -38 % | 10.6 / 5.7 |
| forge_int_01 day | 16.67 | 16.66 | 793 | 863 | +9 % | 0.55M | 0.60M | +9 % | 2.7 / 3.3 |
| forge_int_01 night | 16.66 | 16.68 | 1,440 | 1,288 | -11 % | 4.94M | 4.24M | -14 % | 3.1 / 3.9 |
| dock_forge day | 16.65 | 16.67 | 1,704 | 1,296 | -24 % | 4.53M | 2.23M | -51 % | 9.3 / 5.3 |
| over_forge day | 16.65 | 18.22 | 1,666 | 1,627 | -2 % | 9.78M | 9.78M | -0 % | 6.6 / 7.6 |
| moon_01 day | 16.67 | 16.68 | 979 | 1,006 | +3 % | 1.10M | 1.14M | +4 % | 6.4 / 4.6 |
| moon_01 night | 18.32 | 16.67 | 1,850 | 1,816 | -2 % | 6.13M | 6.00M | -2 % | 8.8 / 8.3 |
| moon_02 day | 16.66 | 16.67 | 587 | 636 | +8 % | 0.52M | 0.54M | +4 % | 5.9 / 4.8 |
| moon_02 night | 16.61 | 18.44 | 1,171 | 1,118 | -5 % | 3.56M | 2.34M | -34 % | 11.0 / 12.4 |
| moon_03 day | 16.67 | 16.85 | 1,352 | 1,409 | +4 % | 1.42M | 1.45M | +2 % | 6.4 / 5.5 |
| moon_03 night | 16.58 | 18.68 | 2,043 | 2,059 | +1 % | 5.15M | 5.00M | -3 % | 12.9 / 13.0 |
| moon_04 day | 16.68 | 16.66 | 793 | 806 | +2 % | 0.80M | 0.79M | -0 % | 5.1 / 3.9 |
| moon_05 day | 16.67 | 16.66 | 890 | 969 | +9 % | 0.80M | 0.86M | +7 % | 3.6 / 4.4 |
| moon_06 day | 16.66 | 16.64 | 1,945 | 1,871 | -4 % | 4.52M | 4.47M | -1 % | 6.9 / 6.0 |
| moon_07 day | 16.61 | 19.12 | 2,297 | 2,267 | -1 % | 12.43M | 12.41M | -0 % | 10.2 / 12.3 |
| moon_07 night | 18.06 | 21.18 | 2,793 | 2,723 | -3 % | 15.21M | 15.02M | -1 % | 17.5 / 20.6 |
| moon_08 day | 17.80 | 20.84 | 1,937 | 1,994 | +3 % | 12.93M | 12.97M | +0 % | 11.0 / 13.3 |
| moon_int_01 day | 16.66 | 16.67 | 706 | 643 | -9 % | 0.51M | 0.46M | -10 % | 5.4 / 3.2 |
| moon_int_01 night | 16.66 | 16.66 | 1,634 | 1,461 | -11 % | 5.48M | 4.86M | -11 % | 7.2 / 6.2 |
| dock_moon day | 16.65 | 16.73 | 1,007 | 946 | -6 % | 2.10M | 2.08M | -1 % | 6.8 / 6.4 |
| over_moon day | 19.00 | 22.09 | 1,576 | 1,576 | +0 % | 16.52M | 16.52M | +0 % | 10.9 / 13.5 |

## Look check: perf_diff against `art/out/perf/before/`

29 PASS, 35 FAIL on the gate (1.5 %). The references were taken before the lighting retune of the same day, and A4
already found they no longer match even with every pass switched off. Each failing area was checked with a same-session
control: the client puts `CastShadow` back from the `Perf_CastShadow` attributes (the only lever of A1-A4 that can
change a rendered pixel), capture, compare.

| Control (same session, lever off vs on) | gated | result |
|---|---|---|
| aster_int_01 guild hall, CastShadow restored on 250 parts | 0.22 % | PASS, lever invisible |
| aster_int_01, 1 s vs 36 s after arriving | 0.00 % | PASS, no slow convergence |
| moon_03 day, CastShadow restored on 940 parts | 1.48 % | PASS (grass sway) |
| elder_05 day, CastShadow restored on 5,750 parts | 1.71 % | at the grass-sway floor (same-condition repeat 1.74 %) |
| elder_int_01 day, CastShadow restored | 0.04 % | PASS |
| 300 studs above elder_03, TreeLod on vs off | 0.11 % | PASS |

Failures and their reason (none is caused by an optimisation lever):

| Spot | gated | reason |
|---|---|---|
| aster_01 / 02 / 03 / 06 | 3.80 / 1.86 / 2.47 / 1.90 | clouds, swaying grass and leaves, walking townsfolk; aster_02 is all sky band |
| aster_05 | 6.98 | arcade interiors in shadow now, sunlit in the reference: the opposite of a removed caster, so a different shadow map state |
| aster_08 | 2.22 | tower shading and one cottage door (only Box-collision skin parts project there; door state or NPC) |
| dock_aster / dock_forge / dock_elder | 3.85 / 1.77 / 5.55 | animated water and sky |
| aster_int_01 day / night | 67.89 / 29.95 | whole-room grade: the reference is a darker warm grade; differs session to session (A1's own pre-swap capture vs this pass 15.8 % / 28.9 %, this pass vs the smoke-test session 16.1 %); same-session lever control 0.22 % |
| forge_01 day / night | 4.48 / 3.33 | rail metal hue (see below) and lava under the rail |
| forge_02 day / night | 5.94 / 5.27 | animated lava fall |
| forge_int_01 day / night | 2.38 / 1.92 | hearth fire |
| moon_01 / 02 / 04 / 05 / 06 / 08 | 2.6-6.4 | clouds, grass, tree lighting (control at moon_03: lever invisible) |
| moon_03 | 8.80 | tree trunk lit now, shaded in the reference; control with CastShadow restored still lit (8.90 vs reference) |
| moon_07 night, moon_int_01 day | 1.57 / 3.02 | fireflies; one lantern face brightness |
| elder_01 / 02 / 03 / 06 / 07 | 2.8-6.6 | clouds, grass, crown shading |
| elder_04 / elder_05 | 18.48 / 13.87 | crowns and trunks lighter (less self-shadow) than the reference; restoring CastShadow does not bring it back (elder_05 reference vs control 13.63 %); no TreeLod twin within 600 studs |
| elder_int_01 day / night | 19.44 / 6.04 | stove and right wall lit differently; same-session control 0.04 % |

Flagged look changes (not from a lever, but worth Jiro's eye): the guild hall interior grade, the lighter Elderwood
crowns at elder_04/05, the moon_03 trunk. Compare `before/<spot>.jpg` with `final/<spot>.jpg`.

## Specific checks

- **Aster guild hall (aster_int_01)**: present and complete (275 parts, 70 SurfaceSkin pieces; 27 props carry
  `Perf_MeshId` from the A1 dedup, 71 `Perf_CastShadow`, 73 `Perf_CollisionFidelity`). Fully drawn in Play (banner,
  notice board, chandelier, tables). It looks missing in Edit because the baked shells are Transparency 1 with the look
  in SurfaceSkin (AsterSurface, decc168). The big diff is the interior grade, not missing parts.
- **Forge canal railings (Canals.FSRail.Iron, CorrodedMetal)**: no Perf attribute on the rail, and MaterialService has
  no CorrodedMetal variant, so no optimisation touched it. The paler, pinker rust comes with the Forge's clearer day
  grade from the lighting retune (e51a8f3) and the sky reflection on the metal; the P0 capture before the retune is
  orange under a hazy sky. Not fixed: no lever to revert, and the colour is a look decision.
- **Elderwood houses and windows**: merged paper panes (546 MeshParts, all with uploaded `rbxassetid` meshes, none
  `rbxassethash`) glow orange at night at elder_01, elder_03, elder_07, and read as paper by day. Harbour (dock_elder)
  fine.
- **Tree crowns (TreeLod)**: from the ground, 150 and 300 studs up the crowns are full; switching TreeLod off at the 300
  stud view changes 0.11 % (no visible popping at the switch). **Finding:** after joining or teleporting, near crowns
  can stay on the lower-detail twin for up to about 2 minutes: 199 visible twins within 600 studs right after
  arriving, 127 after 40 s, 8 within 1000 after about 2 min. Cause: `TreeLod.client.luau` has one FIFO queue and
  makes at most one twin clone every 2 frames, so cells that turn near wait behind the backlog of far cells still
  being cloned. Suggested fix (not applied, it is a code change, not a revert): handle near flips before far clones
  (a second queue, or skip far cells while near work is pending). Turning TreeLod off clears every twin within 5 s.
- **Smoke test in Play**: spawn at the Aster plaza, walked 20 s (W/A/S), DevFly F + Space + W flew to 400 studs.
  Graphics through the `SetGraphics` remote: Medium (bloom 0.22, treeDetail 500, lampShadows 3), Low (shadows, bloom and
  sun rays off, treeDetail 150, lampShadows 0), back to High (bloom 0.36, treeDetail 1000, lampShadows 6); the server
  set the attribute each time. 16 of 39 NPCs moved in 20 s. Console over 4 sessions covering Aster, Forge, Moonmere and
  Elderwood (60 s or more each): no game-script error or warning. Only Studio noise: TexturePack upload failures and
  their `rbxassethash` misses, the Building Tools plugin, `EditableImage is not accessible` (MapImage, unchanged
  today), one asset type mismatch (203785492, not in src), the known `Removed invalid attribute` lines.
- **Backups and size**: ServerStorage HomelandOld 866,145 instances (unchanged), CombatStash 75, PerfBackup_ElderPaper
  9,106, A2_Backup 43, A2b_Backup 7, StrayPropsBackup 16, ForgeOldDressing 1,127; no PerfBackup_ElderFoliage (nothing
  applied). Workspace BaseParts 404,926 vs 412,392 at baseline: the only change is ElderVibe -7,468 (8,014 panes merged
  into 546). Workspace instances 496,104 (503,572).

## Source checks

- Lune: 204 passed, 0 failed.
- Selene (src): 13 errors, 75 warnings, the same as at a510b77 (before today).
- StyLua: 89 files would change vs 90 before; new: `ElderPaperData.luau` (generated data); fixed:
  `Ambience.client`, `CrucibleSway.client`.
- git: clean except the known untracked `art/__pycache__/`, `art/gallery/`, `art/plan/forge/`, `art/refs/vibe/`.
- Studio vs disk: 37 of the 38 scripts changed today match. `PerfPassElderPaper` differs only in formatting (Studio has
  the one-line `table.insert(out, { ... })`, disk the StyLua-wrapped one); same code, the next Rojo sync fixes it.

## Not verified

- Frame ms gains: this Studio session was slower than the baseline's, and both cap at 60 fps; a published-client
  MicroProfiler run is still needed for real frame times.
- Memory from Box collision (one Studio process holds Edit, server and client).
- The Graphics menu buttons themselves (tested through the same remote the menu sends).
- Phones and low-end GPUs.
