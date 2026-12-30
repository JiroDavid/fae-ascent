# Graphics pass (2026-12-30)

Client only, plus the material variants saved in the main place. Seen in the main game on 2026-12-30 in all four homelands; before and after pictures in art/out/review/graphics. 56 fps with, 57 without, at one spot in Moonmere.

## Switches
| What | How |
|---|---|
| Whole pass off / on | `workspace:SetAttribute("GraphicsLook", "old")` / `"new"` (unset = new), from the client command bar |
| Cheap mode | Menu > Settings > Graphics: Medium halves mist and practical lights and shortens the wet radius; Low turns those three off and keeps the grade |
| Force rain or sun, time | `workspace` attributes `WeatherOverride`, `ClockOverride` |
| Infected ground and red mist | tag parts `Infected` (texture) and boxes `InfectedZone` (mist). Nothing is tagged yet |

## Parts
- **Film grade** (`Rules/Film`, applied in `DayCycle`): per hour and homeland, over the LookZones look. Warm sun / cool shade
  split, small contrast and saturation, tighter night bloom, `Atmosphere.StartDistance` for a clear foreground.
- **Mist** (`Rules/Mist`, `client/Mist`): soft cards on terrain water, Elderwood grass and ground, `InfectedZone` boxes.
  At most 48 cards (High), 24 (Medium), none nearer than 26 studs.
- **Wetness** (`Rules/Wetness`, `client/Surfaces`): soaks in 25 s, dries in 110 s, three stages. Darker colour and a little
  Reflectance on anchored, uncovered parts within 110 studs (70 Medium) and on stone terrain slots; `_wet` variants from
  stage 2 if they exist.
- **Textures** (`client/Surfaces`, `art/pbr_sets.py`): parts of plain Plaster, ClayRoofTiles, Ground and timber beams take
  the new variants if they exist.
- **Practical lights** (`Rules/Practical`, `client/Practicals`): pool of 14 (7 Medium) PointLights on lit lamps, panes,
  braziers and crystals that have no light within half the range. Range 10 to 20, brightness up to 1. LightShadows gives
  the nearest their shadows.

## Limits of the engine
- No custom shaders, tonemapper curves, LUTs or lift/gamma/gain. `ColorGradingEffect` offers Default or Retro only; Default stays.
- No volumetric or local fog. Mist is particle cards; they can show as flat shapes against walls.
- Scripts cannot change material maps, so wetness swaps variants. Textured meshes (most Aster building walls and roofs,
  anything with a SurfaceAppearance or TextureID) do not get wet and do not get the new textures.
- Emissive masks exist (SurfaceAppearance, MaterialVariant) but cast no light; not used here.
- `Lighting.LightingStyle` (Realistic) and `PrioritizeLightingQuality` can only be set by hand in Studio. Check both.

## Textures to upload
From `art/out/tex/pbr/` (1024 jpg, `python art/pbr_sets.py` makes them again). All sources are Poly Haven, licence CC0
(https://polyhaven.com/license). Put the image ids into `tools/graphics_variants_studio.luau`, run it in Edit, save.

| Files | Variant | Source |
|---|---|---|
| plaster_color, _normal, _rough | FA_plaster | https://polyhaven.com/a/white_plaster_02 |
| rooftile_color, _normal, _rough | FA_rooftile | https://polyhaven.com/a/clay_roof_tiles |
| timber_color, _normal, _rough | FA_timber | https://polyhaven.com/a/brown_planks_03 |
| ground_color, _normal, _rough | FA_ground | https://polyhaven.com/a/forrest_ground_01 |
| infected_color, _normal, _rough, _rough_wet | FA_infected, FA_infected_wet | https://polyhaven.com/a/brown_mud_leaves_01 plus generated veins |
| cobble_rough_wet | FA_cobble_wet | https://polyhaven.com/a/cobblestone_floor_08 |
| stone_rough_wet | FA_stone_wet | https://polyhaven.com/a/stone_brick_wall_001 |
| plank_rough_wet | FA_plank_wet | https://polyhaven.com/a/weathered_brown_planks |
| rock_rough_wet (shore rock) | FA_rock_wet | https://polyhaven.com/a/rock_face_03 |

Cobble, wall stone, plank and bark already have FA_ variants from Poly Haven (`art/fetch_tex.py`); they keep them.
The new colour maps are light and near neutral so the part's palette colour decides the hue. The infected map carries its
own muted ground and CITY_WINE veins, so give infected parts a light colour.

## Cost (estimates, none measured)
Base figures from PERF.md / PERF_RESULTS.md at High: most street spots hold 16.7 ms with GPU 4 to 11 ms; the Elderwood
views already run 22 to 35 ms.
| Part | Frame time | Memory |
|---|---|---|
| Film | none (same effects, different numbers) | none |
| Mist | GPU 0.3 to 1.5 ms, most when cards are near | a few emitters |
| Practicals | GPU about 0.3 to 1 ms; up to 1 ms more if LightShadows shadows moving ranks | 14 lights, a table of fixtures |
| Wetness | 1 to 3 ms CPU for a few seconds at each stage change (350 writes a frame) | a table entry per eligible part: maybe 10 to 30 MB |
| Variants | about none per draw; may add batches | 20 new 1024 maps, very roughly 20 to 35 MB on the GPU |

The one-time scans at join add CPU for a few seconds. In Elderwood try Medium first.
