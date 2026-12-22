# Transparency and overdraw audit (agent Q1, 2026-12-22)

Audit only: nothing in the place, the scripts or the properties was changed. Edit-mode counts were read with
`execute_luau` in chunks; the measured part was one Play session (16:25-16:33, play lock held 8.5 minutes) where
each category was hidden in the CLIENT datamodel only, measured, and restored before the next one. Nothing persists.

## Method

- Spot setup as in `docs/PERF.md` (954x764, FieldOfView 70, ClockOverride 13 or 22, weather sunny, UI hidden).
- Per category: hide, wait 1.5 s, average `Stats.RenderCPUFrameTime` / `RenderGPUFrameTime` over 90 frames, then one
  `SceneAnalysisService:GetTriangleCompositionAsync()`; restore. A base run before and a base2 run after each sweep.
- Categories: `foliage` (LocalTransparencyModifier 1 on every part with a SurfaceAppearance: all leaf, fern and vine
  cards), `sastrip` (SurfaceAppearance unparented, mesh still drawn), `semi` (LocalTransparencyModifier 1 on every
  part with 0 < Transparency < 1), `particles` (every ParticleEmitter unparented), `beams` (Enabled false),
  `atmosphere` (unparented), `clouds`, `bloom`, `sunrays` (Enabled false).
- Noise: GPU ms moves about +-1 ms between identical runs (forge_05 `-beams` read -1.4 ms with zero beams in the
  area; dock_moon base 7.1 vs base2 3.9 ms because it was still settling). Hiding geometry also invalidates the
  cached sun shadow map, so some hidden runs read a full shadow redraw (shadow tris 0.1M -> 6M) and a higher GPU
  number than base. Those runs are marked "confounded". Draw calls and render CPU are stable to about 1 percent and
  0.5 ms.

## Measured results (Play, quality 10)

| Spot | category hidden | render CPU ms | render GPU ms | draws | note |
|---|---|---|---|---|---|
| elder_03 c13 | base / base2 | 25.3 / 25.5 | 15.6 / 15.7 | 3,907 / 3,910 | opaque 13.8M tris / 3,535 draws |
| elder_03 | foliage (20,771 parts) | **-2.1** | **-4.8** | -151 | opaque tris -3.4M |
| elder_03 | sastrip | +0.7 | +0.3 | -69 | cards drawn opaque: no saving, the cost is the geometry, not the alpha mode |
| elder_03 | semi (11,450 parts) | **-4.7** | +0.4 | **-2,315** | opaque draws 3,535 -> 1,191 |
| elder_03 | particles / beams | +1.0 / -0.3 | +0.4 / 0.0 | -1 / -43 | noise |
| elder_03 | atmosphere / clouds / bloom / sunrays | 0 to +0.8 | 0.0 / +0.1 / +0.1 / 0.0 | 0 | noise |
| elder_08 c13 | base / base2 | 30.6 / 29.0 | 28.2 / 27.3 | 7,981 / 7,966 | |
| elder_08 | foliage | -2.3 | confounded (+0.8, shadow pass 0.1M -> 6.1M) | +342 | opaque tris -5.6M, opaque draws -177 |
| elder_08 | semi | **-5.5** | -2.3 (shadow redraw included) | **-5,231** | opaque draws 7,212 -> 1,420 |
| elder_08 | particles / beams / atmosphere / bloom | -0.4 / -0.3 / -2.0 / -1.4 | confounded / confounded / -1.0 / -0.8 | | within the base-to-base2 drift (1.6 ms CPU, 0.9 ms GPU) |
| over_elder | base / base2 | 33.3 / 32.6 | 33.2 / 33.0 | 10,253 / 10,253 | no shadow pass in view |
| over_elder | foliage | **-4.9** | **-15.6** (33.2 -> 17.6) | -154 | opaque tris 39.0M -> 30.0M |
| over_elder | semi | **-3.9** | -3.0 | **-7,998** | opaque draws 9,339 -> 1,341 |
| over_elder | particles / beams / atmosphere / clouds | -0.2 / -0.6 / -0.7 / +0.2 | -0.1 / -0.4 / -0.2 / -0.3 | 0 / -289 / 0 / 0 | |
| forge_05 c13 | base / base2 | 10.0 / 10.1 | 6.0 / 6.2 | 308 / 321 | 1,314 foliage parts, 104 semi, 624 emitters (45 on), 0 beams |
| forge_05 | foliage / semi / particles | confounded (shadow 0.04M -> 2.5-3.4M) | +1.0 / +1.7 / +0.7 | | particles: 1 draw, under 1k tris |
| forge_05 | atmosphere / bloom | -0.1 / 0.0 | -0.1 / 0.0 | | |
| forge_02 c22 | base / base2 | 13.5 / 14.6 | 11.0 / 11.4 | 1,362 | crucible HeatGlowSmoke on (night) |
| forge_02 c22 | particles | -0.2 to -1.3 | **-0.6 to -1.0** | (shadow redraw) | all crucible smoke in view |
| forge_02 c22 | bloom | -0.5 to -1.6 | -0.4 to -0.8 | 0 | |
| dock_moon c13 | base / base2 | 13.5 / 14.0 | 7.1 / 3.9 | 903 | still settling: GPU unusable |
| dock_moon | foliage / semi / particles / beams / atmosphere | 0 / +0.4 / -1.1 / -1.2 / +0.9 | | -43 / -9 / -1 / -3 / 0 | draws and CPU only; all small |
| aster_02 c13 | base / base2 | 11.7 / 11.7 | 5.8 / 6.2 | 1,477 | |
| aster_02 | foliage / semi | confounded (shadow 0.05M -> 3.0-3.6M, 3,400 shadow draws) | | | opaque draws -38 / -2 |
| aster_02 | particles / atmosphere | +1.0 / -0.2 | +0.4 / -0.3 | | noise |

Reading: two things matter, everything else is inside the noise.
1. **Semi-transparent window paper in Elderwood houses is the draw-call problem** (2,300-8,000 draws, 3.9-5.5 ms
   render CPU at every Elder view). This is the source P0 attributed to Flora and O1 could not find there.
2. **Foliage cards are the GPU problem** (4.8 ms GPU at elder_03, 15.6 ms at over_elder, 2-5 ms render CPU).
   Their cost is triangle and fill volume of stacked double-sided canopy layers, not the alpha mode.

Particles, beams, Atmosphere, Clouds, Bloom and SunRays each cost under about 1 ms GPU at every measured view.

## Ranked findings

| # | issue | location (area, path pattern) | count | measured / estimated GPU effect | fix | visual impact | risk |
|---|---|---|---|---|---|---|---|
| 1 | Semi-transparent shoji paper and shutters: every pane is its own MeshPart with Transparency 0.45-0.5, so none instance or batch; each is a draw call | ElderVibe `Houses/<EHouseA-E, ETerrace, EHerbHall, EShop>/Sylvan/Paper` (Neon) and `.../Sylvan/PaperShut` (SmoothPlastic) | Paper 5,506 + PaperShut 3,928 (ElderVibe); MoonVibe Paper 61 | **-2,315 / -5,231 / -7,998 draws and -4.7 / -5.5 / -3.9 ms render CPU** (elder_03 / elder_08 / over_elder) for all 11,450 semi parts; GPU 0 to -3 ms | Merge each house's panes into one MeshPart per material (Paper, PaperShut) in Blender, keep Transparency: one draw per house side instead of 20-80. Cheaper alternative to test first: PaperShut to Transparency 0 with a colour that matches its current blended look by day (it is a closed shutter) | none if merged; PaperShut opaque loses the faint interior glow through closed shutters at night | low (merged mesh); medium (opaque shutters) |
| 2 | Stacked double-sided foliage canopies: 3-4 overlapping leaf shells per tree, each about 85x45x68 studs, all DoubleSided | ElderVibe `Trees/ETreeA, ETreeB, ETreeD, EFir` (Leaves + LeavesDeep x2 + LeavesGold + Vine), `Flora/EBushE, EFern, EGrass...`; MoonVibe `MPine, BushA/B, OakB, Sakura`; ElderHarbour/MoonHarbour `Greenery, Cliffs, Setting/Cladding` | 32,263 leaf/fern/vine MeshParts, all DoubleSided, 22,068 CastShadow; 1,851 models carry 3+ card layers (731 with 3, 1,120 with 4 or more; ElderHarbour `Setting/Cladding` 160) | **-4.8 ms GPU elder_03, -15.6 ms GPU over_elder**, -2 to -5 ms render CPU, -3.4M to -9.0M opaque tris | Per tree kind, drop or shrink the innermost layer where it is covered (ETreeA has two LeavesDeep), lower-poly canopy meshes for distance (RenderFidelity stays Automatic, so the LOD must be in the mesh), CastShadow off on inner layers only (shadows come from the outer shell). Performance Mode Low can hide far Trees (already does past 260) | low if only covered inner layers go; check with perf_diff at elder_03/07/08 | medium (tree silhouette) |
| 3 | Foliage cards cast shadows from 22,068 double-sided alpha-cut meshes | same as 2 | 22,068 | not isolated (shadow cache): the sun shadow pass reaches 6-8.5M tris at elder_08/elder_02 | CastShadow off on inner canopy layers and on Fern/LeavesFine ground cover under trees (lever 1 owners A1-A4 already work on CastShadow; hand them the list) | small softening under trees | low |
| 4 | Glass material on interior and window parts (Glass renders with a refraction pass at High) | ElderVibe `Houses/EHerbHall/.../Part` Glass T0.25 (612), `EShop` (126), `PaneInner` (283), ERootHouse `Water` Glass (162), MoonVibe 471 Glass | 1,759 Glass parts (ElderVibe 1,221, MoonVibe 471, ForgeVibe 45, Aster 10, harbours 12) | included in finding 1's semi set; not isolated | Merge per building like finding 1; use SmoothPlastic + Transparency for panes that do not need refraction | small (loses Glass distortion) | low |
| 5 | Crucible sky haze: 22 particles of 380-480 studs, lifetime 22 s, on at night at any distance (CrucibleSway enables it, no CullReach, EmitterCull skips it because it is disabled when tracked) | ForgeVibe `Crucible/SkyGlow/HeatGlow/HeatGlowSmoke` at y 780 over the crater | 1 emitter | -0.6 to -1.0 ms GPU at forge_02 night (all particles), likely more when the haze fills the screen from the harbour | Cut Size to about 200-250 and Rate x2 (same coverage, fewer full-screen layers), or give CrucibleSway a distance gate like EmitterCull | small | low |
| 6 | Crucible plume and rim glow: 50 and 22 particles of 67-150 studs with CullReach 4000 | ForgeVibe `Crucible/Splash/PlumeFx/PlumeSmoke`, `RimGlowFx/RimGlowSmoke`, `Crane/BeaconFx/*` | 4 emitters | inside the forge_02 particle number above | Reach 4000 to about 1500; leave the look | none at street level | low |
| 7 | Waterfall beams and splash mist | LandFalls `Moon/MoonVeil`, `MoonShelf`, `MoonTwin`, `Elder/ElderSea*`; ElderVibe `Water/Fall*`; harbour `Setting/River*` | 536 beams (total width x length 228k stud^2, largest 43x134), 47 LandFalls emitters, splash mist 15-66 studs | over_elder -0.4 ms GPU, -289 draws; elsewhere noise | Nothing now. If needed, merge stacked beams per fall (MoonVeil has 4 overlapping) | | |
| 8 | Chimney and lava smoke in the Forge: 616 emitters, 45 on at forge_05 after EmitterCull | ForgeVibe `Landmarks/*/Chimney`, `Houses/FChimney`, `Lava/LavaLake/Chimney`, `LavaLakeBasin/LakeFx` | 616 | all particles at forge_05: within noise (+0.7 ms), 1 draw, under 1k tris | None needed on PC. EmitterCull already works | | |
| 9 | Post effects and atmosphere | Lighting: Bloom 0.35 / size 21.7 / threshold 1.75, SunRays 0.18, DepthOfField off, Atmosphere density 0.27 haze 1.02 glare 0.43, Clouds cover 0.52 density 0.34 | 1 each | each under 1 ms GPU at every spot (Atmosphere -0.1 to -1.0, Bloom 0 to -0.8, Clouds and SunRays 0) | None. Performance Mode Low already drops Bloom and SunRays | | |
| 10 | Large semi-transparent planes | AsterPlaza `StarFountain_Water` (Glass T0.45, 1,957 stud^2), ForgeVibe `Crucible/Stream/PourSheath` (Neon T0.9, 475), harbour `Props/FoamBase/Foam` (434 each) | 4 parts over 400 stud^2 | not isolated; tiny counts | None | | |

### SurfaceAppearance AlphaMode

All 32,263 SurfaceAppearances use `AlphaMode = Transparency` (Overlay 0, TintMask 0). They share three ColorMaps:
`rbxassetid://85305255509373` (LeavesFine / Fern, 15,516), `rbxassetid://98514387800402` (Leaves / LeavesDeep /
LeavesGold, 12,055) and `rbxassetid://100466183103562` (Vine, 4,692). Every one sits on a foliage card, so the mode is
correct (the cards need the alpha cut). Measured: these parts render in the opaque pass (hiding them removed opaque
triangles, the Transparent pass stayed at 40-270 draws), and unparenting the SurfaceAppearance did not lower GPU
(elder_03 15.6 -> 15.9 ms). Changing the alpha mode would not help; the cost is the geometry (finding 2).

By area (SurfaceAppearances, Transparency mode): ElderVibe 18,059 (Flora 7,619, Trees 5,559, Walls 1,292,
LeafDensity 1,068, CanopyBridges 544, Rocks 473, Lamps 451), MoonVibe 6,146 (Mountain 2,997, Meadow 995, Greenery
699, Trees 679), ElderHarbour 2,990, MoonHarbour 2,069, Aster 1,637 (Hedges 806, Trees 509, DoorPlanter 203),
ForgeVibe 1,345, ElderwoodDock 12, ElderwoodDockRoute 5. Of these, 10,484 parts have a largest face over 400 stud^2
(ElderVibe 6,036, MoonVibe 2,191, ElderHarbour 751, MoonHarbour 580, ForgeVibe 518, Aster 208).

### Parts with 0 < Transparency < 1 by area

| Area | count | note |
|---|---|---|
| ElderVibe | 11,394 | Paper Neon 5,506, PaperShut 3,928, Glass Part 751, PaneInner Glass 283, Water Glass 183, Part Metal T0.7 448, Part Neon 179 |
| ForgeVibe | 103 | Water Glass 45, Neon pour and embers 45 |
| MoonVibe | 92 | Paper 61, Glass 17 |
| MoonHarbour, ElderHarbour | 34 each | Foam 28, LipWater 6 |
| Aster | 6 | fountain water and glows |

### ParticleEmitters: top 30 by estimated peak coverage

`alive = Rate x mean Lifetime`; `cover = alive x mean Size^2 x (1 - mean Transparency)` in stud^2 of live particle
area (an upper bound of overdraw when the camera is inside the cloud). 815 emitters in total (ForgeVibe 616,
MoonHarbour 54, ElderHarbour 48, LandFalls 47, ElderVibe 44, MoonVibe 4, Aster 2); about 11,350 particles alive if
every one ran; EmitterCull keeps 9-45 on per measured view. No Fire, Smoke or Sparkles objects, no Trails, no Decals;
84 Textures (ForgeVibe Crucible).

| # | emitter | rate | life s | size mean / max | transp. | LightEmission | alive | cover |
|---|---|---|---|---|---|---|---|---|
| 1 | ForgeVibe.Crucible.SkyGlow.HeatGlow.HeatGlowSmoke (night only) | 1 | 22 | 380 / 480 | 0.78 | 1 | 22 | 675,070 |
| 2 | ForgeVibe.Crucible.Splash.PlumeFx.PlumeSmoke | 2 | 25 | 67 / 110 | 0.80 | 0.12 | 50 | 44,890 |
| 3 | ForgeVibe.Crucible.Splash.RimGlowFx.RimGlowSmoke | 1.2 | 19 | 105 / 150 | 0.85 | 0.45 | 22 | 36,030 |
| 4 | ForgeVibe.Crucible.Splash.SplashFx.SplashSmoke | 6 | 5 | 21 / 34 | 0.75 | 0.25 | 30 | 3,308 |
| 5 | LandFalls.Moon.MoonVeil.Splash | 4 | 5 | 46 / 67 | 0.92 | 0 | 20 | 3,071 |
| 6 | ForgeVibe.Crucible.Crane.BeaconFx.BeaconSmoke | 2 | 10 | 24 / 40 | 0.80 | 0.2 | 20 | 2,304 |
| 7 | LandFalls.Moon.MoonTwin.Splash | 4 | 5 | 32 / 46 | 0.92 | 0 | 20 | 1,472 |
| 8-11 | MoonVibe.Mountain.Mist (x4) | 1.2 | 17 | 42 / 55 | 0.95 | 0 | 20 | 1,405 each |
| 12 | ForgeVibe.Landmarks.FChimney.Chimney | 2.5 | 7.5 | 17 / 29 | 0.78 | 0 | 18 | 1,198 |
| 13 | ForgeVibe.Landmarks.FFoundry.Chimney | 2.5 | 7.5 | 17 / 29 | 0.78 | 0 | 18 | 1,198 |
| 14 | LandFalls.Moon.MoonVeil.Splash (VelocityPerpendicular) | 5 | 3 | 21 / 29 | 0.81 | 0 | 15 | 1,190 |
| 15 | LandFalls.Moon.MoonShelf.Splash | 4 | 5 | 28 / 41 | 0.92 | 0 | 20 | 1,163 |
| 16 | ForgeVibe.Crucible.Crane.BeaconFx.BeaconFire | 22 | 1.1 | 9.5 / 16 | 0.60 | 1 | 26 | 953 |
| 17 | ElderVibe.Water.Splash | 4 | 4 | 28 / 42 | 0.92 | 0 | 16 | 947 |
| 18 | LandFalls.Elder.ElderSeaA.Splash | 4 | 5 | 25 / 36 | 0.92 | 0 | 20 | 890 |
| 19 | ForgeVibe.LavaLakeBasin.LakeFx.LakeSmoke | 3 | 6.5 | 17 / 26 | 0.84 | 0.3 | 19 | 845 |
| 20 | ForgeVibe.Landmarks.FChimney.Chimney | 2.5 | 7.5 | 14 / 24 | 0.78 | 0 | 18 | 832 |
| 21 | ElderVibe.Water.Splash | 4 | 4 | 26 / 39 | 0.92 | 0 | 16 | 807 |
| 22 | ForgeVibe.Landmarks.FChimney.Chimney | 2.5 | 7.5 | 13 / 23 | 0.78 | 0 | 18 | 725 |
| 23 | ElderVibe.Water.Splash | 4 | 4 | 24 / 35 | 0.92 | 0 | 16 | 678 |
| 24 | LandFalls.Elder.ElderSeaB.Splash | 4 | 5 | 21 / 31 | 0.92 | 0 | 20 | 654 |
| 25 | LandFalls.Elder.ElderGlen.Splash | 4 | 5 | 21 / 31 | 0.92 | 0 | 20 | 654 |
| 26 | ForgeVibe.Landmarks.FChimney.Chimney | 2.5 | 7.5 | 12 / 21 | 0.78 | 0 | 18 | 625 |
| 27 | MoonHarbour.Setting.River.Splash | 5 | 4.5 | 19 / 30 | 0.92 | 0 | 22 | 621 |
| 28 | LandFalls.Moon.MoonTwin.Splash (VelocityPerpendicular) | 5 | 3 | 14 / 20 | 0.81 | 0 | 15 | 570 |
| 29 | ElderVibe.Water.Splash | 4 | 4 | 22 / 32 | 0.92 | 0 | 16 | 560 |
| 30 | ForgeVibe chimneys (Landmarks, Training, FFoundry, Houses, Lava.LavaLake) | 2.5 | 7.5 | 10.5-11.4 / 18-19 | 0.78 | 0 | 18 | 450-530 each |

All use the stock `smoke_main.dds` / `fire_main.dds`, FacingCamera, LightInfluence 0-0.8. Every emitter is in one
Particles draw call per view; measured cost is under 1 ms GPU everywhere except the crucible haze at night.

## Settings that could not be read

- `Lighting.Technology` cannot be read from `execute_luau` (capability RobloxScript). `src/server/Map/Builder.luau`
  sets `Enum.Technology.Future` inside a pcall, so the place is very likely on Future. Future makes each of the 4,331
  PointLights a per-pixel light; to confirm, Jiro reads Lighting > Technology in the Properties panel.
  Not measured here.
- `workspace` in **Edit** carries the attribute `WeatherOverride = "sunny"` (ClockOverride is nil on workspace and
  Lighting). Q1 never wrote to Edit, so another agent or capture left it; every Play session inherits it. Flagged to the
  coordinator, not changed.

## Recommended first fixes (not applied)

1. Elderwood window paper (finding 1): merge Paper and PaperShut panes per house into one mesh per material, or as a
   quick test make PaperShut opaque. Expected: about -2,300 draws and -4.7 ms render CPU at elder_03, up to -8,000
   draws at over_elder. This is the biggest single CPU win measured in Elderwood.
2. Elderwood canopy layers (finding 2): for ETreeA/B/D and EFir, remove the covered inner LeavesDeep shell and turn
   CastShadow off on the remaining inner layers; then capture elder_03/07/08 and over_elder. The whole foliage set
   is worth 4.8 ms GPU at elder_03 and 15.6 ms at over_elder, so even a quarter of it is a 1-4 ms gain.
3. Crucible night haze (finding 5): smaller particles or a distance gate in CrucibleSway.
4. Leave particles, beams, Atmosphere, Clouds, Bloom and SunRays alone on PC: none of them is above the noise.
