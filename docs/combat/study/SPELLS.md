# Spell study: boss and mob magic that looks and sounds far better

2026-12-30. Read only: no code, Studio or git was touched. Owner's brief: "Jiro Feedback 2026-12-30" in the vault.

How to read the claims:
- **Code** = read in the repo, with file and line. Nothing was run in Play.
- **Film** = seen in contact sheets (`art/out/work/study_fx/`) made from mg1, ba1, dc1 to dc5 at 1 frame a second.
- **Source** = stated by a linked page. **Opinion** = my design judgement, to be tried in Studio. All new numbers are opinion.

## 1. Why it looks and sounds weak, ranked

1. **The Bramble Witch has no effect set and no sound set at all (code).** She is not in `Data/BossFx.luau` or `Data/BossSounds.luau`, and `MobSteel` only runs for duelists (`client/MobView.luau:1033`, `:1299`), so her whip has no ribbon. Lash (30 stud strip), fan (three strips), coil (ring out to 25 studs), thorns and vault draw **nothing** when they land, only the red floor shape before. Roots and thicket raise 5 small thorn meshes per zone, 8 sparks and the `deflect` sound, a thin "blade skids off" ping (`client/MobHazard.luau:199-228`). Her warnings are the old stand-ins (whoosh, chime) through `client/MobWarn.luau:131`.
2. **Whole sound banks have no file id (code).** `Data/SoundIds.luau:5-12`: only `combat` is uploaded; `enemies` and `races` are 0. So `shot` (`MobView.luau:278`), `voice_attack` (`:688`) and `voice_death` (`:205`) play nothing: these cues have no stand-in and `SoundLibrary.common` has no entry. The spitter is silent when it spits. So is the Witch's voice. The built files exist in `art/out/sfx/` but they are synthesised, not library sounds.
3. **The spitter's orb is a flat neon ball (code and film).** `MobView.luau:281` mixes its body green with yellow-green, `:290` makes a 1.54 stud `Enum.PartType.Ball` in neon, `:296-303` gives it a one-colour 0.18 s Trail, `:363` ends it in 14 sparks. No shape, no inner detail, no value range, no launch, no splash, no impact sound. In mg1 at second 10 to 14 it reads as a yellow tennis ball. The same code draws the Mire Slime's spit and every other non-stone shot.
4. **Aurel was designed to show almost nothing (code and film).** `Data/BossFx.luau:477-514`: every attack is `{}`, `gather = {}`, weight 0.3, one streak on contact. `client/BossFx.luau:964` gives him a single ribbon lane 0.05 wide. `BossSounds.luau:333` has the identity "Near silence, then one clean blade". No shadow anything exists. ba1 shows only white hit stars from the player.
5. **Area attacks never fill their area (code).** Contact puffs are 1.6 to 5 studs, cracks are clamped to 6 to 9 studs (`client/BossFx.luau:781`), light range to 16 (`:471`). Against a 25 stud coil or a 6.5 stud zone radius the effect is a small patch in a big red shape.
6. **The effect model has no stages for flight, hold or afterglow (code).** `Rules/BossFx` and `BossSounds` know warn, strike, ground and death. There is no cast, travel, sustain, tail or fizzle cue. A broken warning is cut off silently (`client/BossVoice.luau:179`) instead of fizzling.
7. **The main place does not switch the new sets on (code).** `BossFx` and `BossVoice` need LabMode or `BossFxMode` / `BossSoundMode` (`client/BossFx.luau:102-103`, `client/BossVoice.luau:42-43`); `default.project.json` has neither. If the owner tests the main place, none of the ten bosses' sets show. The films look like the lab.
8. **No space in the mix (code).** `client/Sfx.luau:60` builds buses with one equalizer and a limiter: no reverb, no per-cue filter, no pitch sweep.

## 2. Audit: the owner's stages per magic attack

Y = present, thin = present but weak, silent = a cue exists but plays nothing, none = no cue. Sound side only unless said. No Creator Store id in `BossSounds` has ever been listened to (`BOSS_SOUND.md:10`).

| Attack | Antic | Cast | Travel | Impact | Sustain | Tail | Fizzle | Picture |
|---|---|---|---|---|---|---|---|---|
| Witch lash, fan, coil | stand-in | none | none | none | none | none | none | floor shape only |
| Witch thorns, vault | stand-in | none | none | none | none | none | none | floor shape only |
| Witch roots, thicket | stand-in | none | none | thin (deflect ping) | none | none | none | 5 small thorns |
| Briar Spitter spit, volley | stand-in chime | silent | none | none | none | none | none | neon ball, sparks |
| Mire Slime spit | stand-in chime | silent | none | none | none | none | none | neon ball, drops |
| Aurel, all 9 attacks | Y (quiet) | thin | none | only highwater | none | none | none | streak, faint ribbon |
| Drowned Toll (bell, water) | Y | thin (strike) | none | palm, under, drag, clap | place loop only | none | none | rings, mist |
| Hesta coals, vent | Y | thin | none | anvil, ring | place loop only | none | none | sparks, smoke |
| Slagback spit, flare | Y | thin | none | roll, slide, club; not spit | place loop only | none | none | ash, splashes, neon-ball style shot |
| Silk Matron dust, eggs, shriek | Y | thin | none | roll, eggs, shriek; not dust | none | none | none | scales, threads |
| Dust Heir blink, glass | Y | thin | none | pounce only | none | none | none | wing glints |
| Red Cradle spill, spores | Y | thin | none | trap, pendulum | place loop only | none | none | spores, red pulse |
| Antler King, Vaelith roots | Y | thin | none | Y | none | none | none | cracks, leaves |
| Assayer verdict, coins | Y | thin | none | pan_drop only | none | none | none | dust, coins, chalk |

"Silent" for every boss too: any ranged attack goes through `MobView.onShot`, whose launch cue `shot` has no file. Thorn Golem has no effect or sound set of its own either (same situation as the Witch, but its fists do raise dust).

## 3. Research

### 3.1 Picture
- Riot's VFX style guide, as summarised by [VFX Apprentice](https://www.vfxapprentice.com/blog/10-league-of-legends-vfx-design-tips) (source): no pure black or white; mid values for the body, the brightest value only for the impact flash; effects get the widest saturation range over a muted world; one dominant colour; hand painted shapes; clear primary and secondary shapes; no linear timing; anticipation, impact peak in the first quarter of the life, smooth dissipation; keep it short. The original PDF link now redirects, so this is second hand. Riot's own pages: [style guide note](https://nexus.leagueoflegends.com/en-us/2017/10/dev-leagues-vfx-style-guide/), [clarity in League](https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/) (gameplay reading beats theme).
- Stages and curves: [VFX Apprentice on timing](https://www.vfxapprentice.com/blog/the-soul-of-effects-what-is-timing-in-vfx), [80.lv on shape, colour and motion](https://80.lv/articles/vfx-staples-shape-color-and-motion/), [VFX as game design tools](https://gamedeveloper.com/design/vfx-as-game-design-tools-the-ludology-of-vfx-in-god-of-war-ragnarok-and-halo-infinite).
- Blending: additive washes out over bright backgrounds; keep the focal body in normal or premultiplied alpha and use additive only to light parts ([realtimevfx thread](https://realtimevfx.com/t/diving-into-color-tips-tricks-i-use-for-using-color/16220), practitioner opinion). In Roblox this is `LightEmission` 0 (normal) to 1 (additive), and `Brightness` only works with `LightInfluence` 0 ([particle docs](https://create.roblox.com/docs/effects/particle-emitters), source).
- Dark auras that read day and night: I found no solid source. Opinion, from the blend facts above: a dark body in normal blending reads against day sky and pale stone; a thin pale fringe drawn behind it (negative `ZOffset`) with some `LightEmission` reads at night against dark ground; a small dim light on the wearer ties them together. Never an additive dark: black adds nothing.
- Igris: black armour, tattered black cape, a light purple glow ([HobbyDB entry](https://www.hobbydb.com/marketplaces/hobbydb/subjects/igris-character), weak source). The feeling (opinion, from general knowledge of the anime): loyal knight, stillness, then smoke that rises off the armour, slit light in the helmet, afterimages, a kneel.

### 3.2 What Roblox offers now (source)
- ParticleEmitter: flipbooks 2x2, 4x4, 8x8 or custom grid, up to 30 fps; `Squash`, `ZOffset`, `LightEmission`, `ShapeStyle`, `ShapeInOut`; rate up to 400/s desktop, 100/s on mobile; low memory devices may drop flipbooks ([docs](https://create.roblox.com/docs/effects/particle-emitters)).
- Detail texture, Warp and AlphaErosion are a **Studio beta from 2026-12-04 and cannot be published**; they cost about twice the vertex data ([announcement](https://devforum.roblox.com/t/studio-beta-particleemitter-secondary-detail-texture-warp-and-alpha-erosion-effects/5016333)). Do not build on them yet.
- Beam: Bezier curve with `CurveSize0/1`, `TextureSpeed`, `FaceCamera` ([docs](https://create.roblox.com/docs/effects/beams)). Good for tethers, lassos, roots of light and rays. Trail for moving things. Mesh effects: the repo already has `fx_thorn`, `fx_wave`, `fx_tornado`, `fx2_*` (`Data/FxMeshes.luau`).
- Audio API: `AudioPlayer` (`PlaybackSpeed`, `PlaybackRegion`, `LoopRegion`, scheduled `Play(atTime)`; [reference](https://create.roblox.com/docs/reference/engine/classes/AudioPlayer)), `AudioEmitter` with distance attenuation ([objects](https://create.roblox.com/docs/audio/objects)), effects `AudioReverb`, `AudioPitchShifter`, `AudioChorus`, `AudioEcho`, `AudioFlanger`, `AudioDistortion`, `AudioCompressor` (ducking), `AudioEqualizer` ([effects](https://create.roblox.com/docs/audio/effects)) and [`AudioFilter`](https://create.roblox.com/docs/reference/engine/classes/AudioFilter). Reverse playback is not documented, so reversed sounds must be picked from the library.
- Library: the Creator Store has over 100,000 free professional effects and tracks from partners ([audio assets](https://create.roblox.com/docs/audio/assets)). Stay with account ProSoundEffects (user 7462895450), as the project already does.

### 3.3 How layered spell sound is built
- Retro spells use 3 to 8 layers; modern ones add element, weapon and impact layers on synth and chime; bounce Cast and Impact separately; add delay so the end is not abrupt ([Making of RPG Magic 2](https://www.gamedeveloper.com/audio/making-of-rpg-magic-2-sound-pack), source).
- Opinion (common practice): each moment has a transient (crack), a body (the element) and a sub (weight). Layers must sit in different pitch ranges. Leave 80 to 150 ms of near quiet before a big impact. Phones play little below about 150 Hz, so every sub needs a mid crack over it.

## 4. Recipe, stage by stage

One ultimate ("big") and one normal spell. Volume is `AudioPlayer.Volume` after the file has been levelled with `tools/boss_sound_check.luau`; first guesses.

| Stage | Time | Picture | Sound | Particles (normal / big) |
|---|---|---|---|---|
| Antic (gather) | 0.6 to 1.0 s; big 1.3 to 1.8 s | motes and leaves pulled **inward** (`ShapeInOut = Inward`), size 0.3 to 0.8; wisps on the hand 1 to 2 studs; cracks open where it will land; light ramps 0 to 1.2, range 8 | riser or reversed swell 0.5 rising to 0.8; `PlaybackSpeed` tween 0.85 to 1.2; big adds a sub drone 0.4. The shared answer sound stays on top, untouched | 20 / 50 |
| Cast (release) | 0.12 to 0.2 s | one flash 3 studs, big 6, bright for 2 to 4 frames; ring of dust at her feet; body recoil | sharp burst 0.9, start at the onset | 8 / 20 |
| Travel | as the server says | a shaped core (mesh or flipbook), spin 6 to 10 rad/s, two trails (dark wide 0.12 s, thin bright 0.2 s), shed bits at 20/s | loop on the projectile 0.35; `PlaybackSpeed` 1.15 while coming, ease to 0.85 once past (hand-made doppler) | 25 live |
| Impact | 0 to 0.25 s peak | flash 1 frame, then **shape**: eruption, splash flipbook or thorns to 60 to 100% of the radius; 8 to 16 chunks at 16 to 24 studs/s; crack to 80% of radius; shake 0.55 | sub 0.9 + element crack 0.8 + debris 0.5 delayed 0.08 s; duck the World bus to 0.65 for 0.35 s | 40 / 120 |
| Sustain | while it stays | low motion, 3 to 6/s per patch, never brighter than the warning | seamless loop 0.25, fade in 0.3 s, out 0.5 s | 15 live |
| Tail | 0.6 to 1.5 s | smoke, falling leaves, embers, the light falling to 0; nothing opaque | shimmer, ringing or crumble 0.35 | 10 / 25 |
| Fizzle (broken) | 0.35 s | gathered motes drop with gravity, pale puff 2 studs | falling pitch (1.0 to 0.6) and muted puff 0.6 | 8 |

Budget (opinion, against `BossFx.PARTICLES = 150`): keep 150 live for normal attacks; allow 260 for the three ultimates on desktop and 130 on phones or low graphics; 3 lights, none casting shadows, range 16 at most, brightness 2.2 at most and under 0.15 s when above 1.5; 24 beams; 16 floor pictures. Night glow: only fringes and impact flashes may use `LightEmission` above 0.3.

Code this needs (plan only): new cues `cast`, `travel`, `sustain`, `tail`, `fizzle` in `BossSounds` and `Rules/BossVoice`; loop with fade through `Sfx.loop`; a `PlaybackSpeed` sweep in `Sfx.raw`; an `AudioReverb` send on the World bus for magic only (short, wet low); a continuous-rate emitter kind for auras in `client/BossFx` (today it only bursts).

Cheap wins first (hours, not days): set `roots = true` on the Witch's lash, fan and coil in `Data/Mobs.luau`, which makes `RootLane` break roots along the whole strip or ring (read only by `client/MobWarn.luau:147`); give `MobHazard` thorns a wood sound in place of `deflect`; give the shot cue library ids in `SoundLibrary.common`; switch `BossFxMode` and `BossSoundMode` on where the owner tests.

New textures wanted (white and grey on alpha, `art/fx_textures_boss.py` style): `wisp_flame_4x4` (torn rising tongue, the key one for aura and magic), `splat_ground` (ragged, not round), `shadow_pool` (ragged blot), `sap_splash_4x4` (or tint the existing water splash). No circles, symbols or boxes.

## 5. Designs

Damage, timing and radius stay the server's rows unless marked **needs a balance change**.

### 5.1 Aurel: shadow aura
Colour: he is not on a violet palette and `tests/bossfx.spec.luau` allows only style bible colours. Recommended: core near-black navy (16, 20, 38), fringe a muted blue violet (122, 108, 196). The fringe is **a new colour and needs the owner's yes**. Without it, use the existing TEAL (42, 125, 133) lightened.

| Layer | Where | Settings | Live |
|---|---|---|---|
| Smoke body | torso, shoulders, blade | `wisp_flame_4x4`, `LightEmission` 0, `LightInfluence` 0.2, size 1.6 to 3.0, transparency 0.45 to 1, life 0.9 to 1.3, rate 14, speed 1 to 2, up acceleration 4, not locked to part | about 17 |
| Fringe | same points | size 0.7 to 0.1, transparency 0.35 to 1, `LightEmission` 0.6, `LightInfluence` 0, brightness 1.3, `ZOffset` -0.9, rate 8 | about 6 |
| Ground shadow | under him | ragged `shadow_pool` 7 by 7, transparency 0.35, turns slowly, breathes 6.5 to 7.5 | 1 decal |
| Eyes | helm slit | two tiny glints, rate kept alive | 2 |
| Light | chest | range 7, brightness 0.7, no shadows | 1 |

Phase 1: half rates, blade only smokes before an attack. At `roar2` `burst1` ("Arise"): 0.8 s inward pull, then a column 10 studs high of 40 wisps, pool snaps out to 14 studs, then full rates. Phone: half. Death: the smoke is sucked into the blade and goes out.

### 5.2 Aurel: three shadow abilities (existing clips, no new animation)

**A. Black Tide** (on `highwater`, strip 11.2 by 4, release 0.9, hit 1.0).
Antic 0 to 0.9: smoke runs down the arm into the blade, blade turns dark with a pale edge. Impact 1.0: a low ragged wall of shadow (tinted `fx_wave` plus flame flipbook, 3.5 studs high) runs the strip in 0.12 s, leaving a torn trail on the floor for 1.2 s. Sound: reversed suction, sharp dark burst, sub thud, whisper tail. A longer 28 stud tide **needs a balance change** and is the "bigger attack" version.

**B. Shadow Echo** (on `tides`, hits 0.78, 1.32, 1.87).
Each cut leaves a second, dark ribbon that replays the same blade path 0.22 s later (the path is already sampled in `sweepLimb`, so store and replay it), dark core with a pale edge, gone in 0.3 s. Third cut adds a dark figure-less smoke burst where he stood. Picture only, so it must not look like a new hit: keep it inside the same cone and under 50% opacity. Sound: each echo is the swish again at pitch 0.7 with a ghost layer, quieter (0.45).

**C. Knight's Vanishing** (on `ebb`, back step 0.07 to 0.4, dash 9 studs at 0.9 to 1.07).
Back step: the pool swallows him to the knees, body parts transparency 0 to 0.6, smoke column. Dash: a black streak beam 3 studs wide along the path for 0.25 s and two smoke silhouettes left behind (bursts at body height, not cloned models). Arrival 1.02: cone cut with a dark crescent along the real blade, eyes flare, floor crack. Sound: suck in, a beat of near silence (0.1 s), hard metal and sub.

### 5.3 Briar Spitter: thorn seed (replaces the orb)
- Shape: a dark seed pod (bark colour, `fx2_boulder` scaled 0.9 by 0.9 by 1.4) with 4 `fx2_thorn` spikes, spinning 9 rad/s along its flight. No neon. About 1.8 studs long (hit radius 1.4 unchanged).
- Read against dark grass: a thin fringe of pale sap (214, 225, 140) drops, `LightEmission` 0.3, and a thin second trail. Keep a clear value contrast; the player must see it coming.
- Antic 0.35 s before 0.75: throat swells, 4 drops dribble, small glint. Wet gurgle rising.
- Cast 0.75: 10 sap drops and 3 leaves in a 30 degree cone from the mouth, head kicks back. Wet spit pop plus stick snap.
- Travel: trails 0.12 s (dark, 0.6 wide) and 0.2 s (sap, 0.15 wide), drops shed 15/s with gravity. Soft wet flutter loop 0.3.
- Impact: splash flipbook 2.5 studs tinted sap, 10 drops, 4 splinters, ragged splat on the floor fading in 2 s. Wet splat + wood crack. Blocked or parried: pale puff, dry knock.
- About 45 particles. The Mire Slime keeps a round glob (tear shape, `drop` picture, no thorns), also not neon.

### 5.4 Bramble Witch: three biggest attacks
Give her a `BossFx` creature entry and a `BossSounds` entry (both kinds: `bramble_witch`, `bramble_witch_new`). She floats 2.5 to 4 studs during coil and thicket: a client-side lift of the drawn body with a trailing shadow on the floor, hit shape unchanged (opinion: check the whip still reaches).

**Thorn Forest** (`thicket`, warn 1.3, hit 1.7, 12 zones r6.5, stay 7).
Antic: she rises, both arms up; green-brown motes stream from each zone toward her; cracks tear open in all zones (stagger 0.05 s each). Low wood groan and riser. Cast 1.5: arms down, flash at staff. Impact 1.7: zones erupt outward from her over 0.35 s; 9 thorns each, 3 to 7 studs tall, tallest in the middle, dust ring and 8 splinters. Only the 4 zones nearest the camera get particles (cap 260); the rest get meshes and cracks. Sustain 7 s: thorns creak and sway 4 degrees, 2 spores/s per near zone. Tail: sink 0.6 s, leaves. Sound: one big eruption at her plus up to 3 local cracks, not 12.

**Bramble Maelstrom** (`coil`, hit 1.3, ring 7.5 to 25).
Antic: lasso overhead, two curved beams with thorn texture orbit her at radius 6 then 12, speeding up (1 to 3 turns/s), leaves lifted in a `fx_tornado` mesh tinted bark at 0.6 transparency. Rising whoosh that loops faster. Impact: roots along nine lanes (`roots = true`), a second ring of thorns at radius 25, dust to the edge, shake 0.7. Sub boom + wood tear + whip crack. Safe hole (under 7.5 studs) stays empty so it reads.

**Witch's Fall** (`vault`, release 0.95, hit 1.45, leap 48).
Antic: crouch, line of pale motes to the target. She flies high and **hangs** 0.15 s before falling (drawn height only), trailing petals of bark and a green-black wisp. Impact: 14 thorns in a star to radius 6 (bigger radius 10 **needs a balance change**), crack large, 16 splinters, 1 short light. Sound: whistle down with falling pitch, then thud + crack + leaves tail.

## 6. Sound shopping list
Search the Creator Store, creator ProSoundEffects, sound effects. "Ids" are already in our notes (`BOSS_SOUND.md`, `SOUND_CANDIDATES.md`); none of the boss ones was listened to.

| Stage / texture | Search words | Wanted | Ids to try first |
|---|---|---|---|
| Antic, generic magic | reverse suck, reverse cymbal, riser, suction, swell | 0.8 to 2 s, rises, no hit at the end | 9118158795, 9120736182, 9113069138, 9113959958 (reversed thunder) |
| Cast burst | magic burst, zoom up, whomp, poof | under 0.6 s, instant onset | 9125647922, 9113042060, 9116428382 |
| Travel | whoosh by, pass by, doppler, spirit whoosh, loop hum | 1 to 3 s, steady middle | 9114428748, 9113166206, 9125990638 |
| Impact sub | boom deep, sub hit, synth whomp | 1 to 3 s, clean attack | 9125484700, 9125403635, 9119882039, 9114361757 |
| Impact debris | debris, rocks dirt impacts, crackle | 0.5 to 1.5 s, many small hits | 9118686201, 9119039998, 9118598279 |
| Sustain loop | drone, hum loop, wind tonal, shield loop | seamless, no events | none in notes |
| Tail | shimmer, chimes, waterphone, ringing | 1 to 3 s, soft attack | 9120575442, 9116409574, 9125646918 |
| Fizzle | power down, deflate, poof muted, air release | under 0.5 s, falls in pitch | 9113074084 (air regulator, maybe) |
| Dark | dark drone, reversed whisper, ghost, metal scrape, waterphone, dissonance | low and uneasy, no melody | 9125991236, 9125990792, 9116428382, 9120575442, 9114352428, 9113948074, 9117323053, 9116806259 |
| Shadow knight voice | spirit growl, breath dark, male whisper | short, no words | 9119467693 |
| Wood, thorns (Witch) | wood creak groan, branch snap, wood tear, vine growth, beanstalk, whip crack | crackly, dry, big and small takes | 9112747578, 9112747788, 9125407250, 9120967605, 9120818605, 9126239755, 9126212438 |
| Wet (spitter, slime) | spit, squish, splat, slime, gurgle, bubble | short, close, no cartoon pop | 9117388761, 9125702803, 9113605885, 9120586893, 9120589380 |
| Arcane | bell tone magic, granular glass, resonant pad | airy, bright but soft | 9116409574, 9125646918 |
| Fire | fire whoosh, kerosene explosion, ember crackle | | 9114446277, 9114442751, 9125615451, 9120009199 |
| Ice | ice crack, glass freeze, frost | | none in notes |
| Lightning | electric zap, thunder crack, arc | | 9113959958, 9120023325 |
| Earth | rock slide, stone grind, rumble | | 9112775165, 9125879362, 9118612665, 9125869505 |
| Water | splash, surge, wave, bubbles | | 9114498900, 9117945931, 9117823374 |
| Holy | choir, harp gliss, chimes, air up | | 9120575442 (ghostly choir only) |
| Summon, portal | vortex, phase whoosh, vacuum pop, suction | | 9120736182, 9118158795, 9119467693 |

Listening order (opinion): spitter (wet set, smallest job), Witch (wood set and sub), Aurel (dark set), then travel and fizzle for the other bosses. After picking: run `tools/boss_sound_check.luau` for length, level and onset.

## 7. Not checked
Nothing was seen or heard in Studio. Films were read at 1 frame a second and no film shows a full Witch attack. Film audio was not analysed. The Riot PDF and a primary source for Igris's effects could not be opened or found. Floating the Witch and replaying Aurel's ribbon are designs, not tried.
