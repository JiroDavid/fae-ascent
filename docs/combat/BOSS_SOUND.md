# Sounds of the ten new bosses, the two boars and the infected forest

2026-12-30. Library sounds only: Creator Store, account ProSoundEffects (user 7462895450), no price on any of them.

**Nobody has listened to any of this.** Every id was chosen by its title, its description and its length. None has
been loaded or measured in Studio, and nothing has run in Play. Volumes and pitches are first guesses.

## Before anything is judged

1. Run `tools/boss_sound_check.luau` in Studio (Edit mode). It prints length, level, peak and onset of every id, and
   marks ids that do not load and warnings that start late (over 0.12 s of silence).
2. Listen in the lab: `LabStage` = a kind, `LabClip` = a clip. Sounds hang on the clips, so no server fight is needed.
   Listen to all warnings of one boss with your eyes shut. That is the test that matters.
3. Test the chosen ids once in the published game.

## Files

| File | Holds |
|---|---|
| `src/shared/Data/BossSounds.luau` | every creature: identity, cues, layers (ids, volume, pitch, seconds, offset, spread), distance, places, asset list |
| `src/shared/Rules/BossVoice.luau` | which cue a clip sets off, voice limit, ranks, places |
| `src/client/BossVoice.luau` | plays it |
| `tests/bosssounds.spec.luau` | coverage, warnings distinct, limits |
| `tools/boss_sound_check.luau` | measures the ids in Studio |

Switched on by `LabMode`, or by a BoolValue `BossSoundMode` = true in ReplicatedStorage. The main place has neither,
so nothing changes there.

## How it works

- Driven by the clips MobView draws, through `MobBeats.step`. No server change.
- **Warning** = the shared answer sound plus the creature's own sound for that attack, on the Warn bus (never
  muffled), heard 1.3 times further than the rest. The shared part says what to do, the own part says which attack.
  The answer sound comes on the glint or flash mark of the clip when it has one. A warning is never refused by the
  voice limit, and it is cut off when the creature kneels, staggers or dies.
- Other cues: `notice` (wake, alert, salute, roar), `strike` (release, further hits), `ground` (hits of attacks that
  reach the floor), `parried` (your perfect block within 22 studs), `posture` (kneel, stagger), `phase` (roar2, roar3),
  `death`, `step` (step marks, else spread evenly over the walk), `idle` (every few seconds while it stands), and
  marks of the clips (`stroke` rises a tone each time, `drum`, `thud`, `shed`, `tear`, `burst`, `crown`, `lay`, `fall`).
- At most 8 layers per creature at once. Lowest ranks give way first.
- One loop for the place of the nearest creature within 110 studs, and one for the infected forest round the Redroot
  sample (lab only, `BossSounds.ZONES`).

## The four answers (same on every creature)

| Answer | Means | Sound |
|---|---|---|
| parry | block on the beat | ring of steel: 9119076916 Shing Ringy 5 |
| dodge | roll or step | low drum: 9125514674 Drum Tom Tom Single Hits Bent Drum Head Stri |
| jump | jump | rumble: 9112775165 Earthquake Rumble 1 |
| out | leave the marked ground | deep tone: 9114630466 Gong Humming Metallic Whomping Impacts 1 |

## Creatures

### drowned_toll

A cracked bronze bell under water. Place loop: `moonmere_water`.

| Warning | Answer | Own sound |
|---|---|---|
| flick | parry | 9113421363 Bell Rings 10 (x1.45) |
| clap | dodge | 9113605885 Bubble Whooshes Liquid Pass By 1 (x1.3) |
| palm | out | 9117388761 Pipe Monster 1 (x0.55) |
| drag | jump | 9125883658 Rock Scrape On Concrete Constant Dragging Dr (x0.7) |
| toll | jump | 9120881884 Wood Groan Creak Opening Wood Chest Coffin 8 (x0.6); 9113803790 Church Bells 3 (x0.55) |
| under | dodge | 9113603908 Bubble Pass By 6 (x0.65); 9116806259 Metal Scrape 11 (x0.6) |

| Cue | Layers (ids of one layer are takes that alternate) |
|---|---|
| idle | 9117388390/9117388204 |
| notice | 9113803913 + 9113603658 |
| strike | 9113605402/9120344071 |
| ground | 9125484700 + 9117823374 + 9113804401 |
| parried | 9113804401/9113804421 + 9119076916 |
| posture | 9113804421 + 9120345757 |
| phase | 9114352428 + 9113604150 + 9125484700 |
| death | 9114352428 + 9113604150 + 9117823374 |
| mark_stroke | 9113804171 + 9113603907 |

### hesta

Furnace breath, chain, and hammer on anvil. Place loop: `forge_furnace`.

| Warning | Answer | Own sound |
|---|---|---|
| anvil | dodge | 9113763820 Chain Rattles 3 (x0.8) |
| beats | parry | 9113446419 Blacksmith Anvil Hammer Hits 2 (x1.4) |
| rush | dodge | 9114446277 Fire Whoosh 6 (x0.9) |
| ring | jump | 9116805687 Metal Scrape 5 (x0.9) |
| coals | out | 9116644054 Metal Hatch Squeak Open Quickly Close 2 (x0.8) |
| vent | out | 9113074084 Air Regulator Scuba Tank 2 (x0.7) |

| Cue | Layers (ids of one layer are takes that alternate) |
|---|---|
| idle | 9116495977/9116495722/9116496074/9116496050 |
| step | 9116670099/9116669121/9116668848 + 9113760230/9113760351/9113760226 |
| notice | 9114442751 + 9113447467 + 9113764228 |
| strike | 9117034658 + 9113760085 |
| ground | 9125672562 + 9125484367 + 9114446852 |
| parried | 9113445305/9113447191/9113447116 + 9113760343 |
| posture | 9114204396 + 9116496074 + 9113764228 |
| phase | 9114554567 + 9113445644 + 9116496050 |
| death | 9117870863 + 9113073596 + 9113764228 + 9125672562 |
| mark_stroke | 9113447467/9113445829/9113447422 |

### slagback

Grinding rock and the heat inside it. Place loop: `forge_heap`.

| Warning | Answer | Own sound |
|---|---|---|
| chomp | parry | 9118609285 Rock Hits Rock On Rock Various Versions 10 (x1.3) |
| club | jump | 9119705888 Swish Spin 4 (x0.7) |
| roll | out | 9118661726 Rock Rolls Down Concrete Ramp Tumble 2 (x0.8) |
| slide | dodge | 9125879362 Rock Scrape Deep Clunky Slides Rumbling Thun (x0.8) |
| spit | out | 9120310416 Underwater Bubbles Deeper Med Short Bursts 6 (x0.55); 9112752570 Bubbles Dribble Small Bloops 1 (x0.6) |
| flare | out | 9118158795 Reverse Suck 1 (x0.8) |

| Cue | Layers (ids of one layer are takes that alternate) |
|---|---|
| idle | 9118691818/9118690959/9118691236/9118692384 |
| step | 9118587493/9118587494/9118587701 + 9113805800 |
| notice | 9118692209 + 9116298078 |
| strike | 9125876215/9118693444 |
| ground | 9119037874 + 9125484511 + 9118589474 |
| parried | 9118608146/9118608925/9118607563 + 9114221327 |
| posture | 9119042093 + 9116291366 + 9113073596 |
| phase | 9113216700 + 9116298078 + 9114554567 |
| death | 9113220677 + 9114221327 + 9113073596 |
| mark_drum | 9114079968/9114079718 |
| mark_thud | 9113805800 + 9125484367 |
| mark_shed | 9119037874 + 9114221327 |

### antler_king

A horn call through old wet wood. Place loop: `elderwood_deep`.

| Warning | Answer | Own sound |
|---|---|---|
| sweep | jump | 9119228132 Slow Whoosh Beefy Airy Pass By 5 (x0.55); 9125407250 Bow Stretches Wood Creaking Ripping Tearing  (x0.7) |
| feint | parry | 9114559697 Gavel Hit Wood Mallet Hit Wood Impacts 5 (x0.7); 9114559697 Gavel Hit Wood Mallet Hit Wood Impacts 5 (x0.55) |
| rear | parry | 9113625729 Bull Bellows 1 (x0.85) |
| kick | parry | 9113629672 Bull Breaths 3 (x1.3) |
| roots | out | 9112747578 Beanstalk Growth 2 (x0.9) |
| charge | dodge | 9114658160 Gravel Shovel And Scrape 3 (x0.8); 9114658160 Gravel Shovel And Scrape 3 (x0.8) |
| charge_turn | dodge | 9114658160 Gravel Shovel And Scrape 3 (x0.8); 9113625922 Bull Bellows 6 (x0.9) |
| leap | jump | 9116290951 Lion Growls 7 (x0.75) |
| thrash | parry | 9120967605 Wood Tear Ripping Bursts Sharp Crackling 3 (x0.8) |

| Cue | Layers (ids of one layer are takes that alternate) |
|---|---|
| idle | 9113629819/9113629992/9113630437 |
| step | 9114079968/9114079718 + 9118587493/9118587494 |
| notice | 9114820638 + 9113626283 |
| strike | 9117034658/9119705888 |
| ground | 9114036511 + 9125484367 + 9120818605 |
| parried | 9120897289 + 9117334307/9117333878 |
| posture | 9113628042 + 9120818445 + 9114036511 |
| phase | 9114820638 + 9126239755 + 9125484359 |
| death | 9119635388 + 9120838491 + 9125484511 |
| mark_shed | 9120957469 + 9119746592 |
| mark_fall | 9114036511 + 9125484700 |

### vaelith

A dry root creaking round a fine elven blade. Place loop: `elderwood`.

| Warning | Answer | Own sound |
|---|---|---|
| leaves | parry | 9119750035 Sword Swishes 2 (x0.9); 9119750035 Sword Swishes 2 (x1.05) |
| thrust | dodge | 9119748925 Sword Slide Into Scabbard 2 (x0.75) |
| slam | dodge | 9120776877 Wing Flaps 1 (x0.9) |
| leap | dodge | 9125496397 Dowel Swish Bamboo Thick Midrange Leg Kicks  (x0.55); 9120957949 Wood Scrape Dried Palm Fronds Swishing By 3 (x0.9) |
| roots | out | 9112747788 Beanstalk Growth 3 (x1) |
| sidecut | parry | 9117999877 Racquetball Racquet Swishes High Pitch 7 (x0.6) |
| backcut | parry | 9116904242 Metal Tube Swishes Single And Multiple 8 (x0.75) |
| riposte | parry | 9113454109 Blade Scrape Slide Metal Bar Against Knife 5 (x1.3) |
| grab | dodge | 9125407250 Bow Stretches Wood Creaking Ripping Tearing  (x0.55) |
| flurry | parry | 9113453540 Blade Scrape Slide Metal Bar Against Knife 1 (x1) |

| Cue | Layers (ids of one layer are takes that alternate) |
|---|---|
| idle | 9113741058/9113741313/9120881884 |
| step | 9113486067/9113486210/9113485712 + 9117334307/9117333878 |
| notice | 9119747270 + 9125406760 |
| strike | 9126013811/9126014013/9126013382 |
| ground | 9113551773 + 9119746592 + 9120818605 |
| guard | 9119746598 |
| parried | 9116618323/9116690113 + 9117333878 |
| posture | 9120967605 + 9116618323 + 9125470501 |
| phase | 9125470501 + 9120818445 |
| death | 9113741313 + 9116618323 + 9114036511 |
| mark_tear | 9113716572 + 9120818605 |
| mark_burst | 9125484367 + 9126239755 |

### aurel

Near silence, then one clean blade. Place loop: `moonmere_hall`.

| Warning | Answer | Own sound |
|---|---|---|
| measure | parry | 9116690418 Metal Impacts 7 (x1.7) |
| tides | parry | 9116618727 Metal Drops Clanking Impacts On Concrete 31 (x1.2); 9116618727 Metal Drops Clanking Impacts On Concrete 31 (x1.2); 9116618727 Metal Drops Clanking Impacts On Concrete 31 (x1.2) |
| ebb | dodge | 9120736182 Whoosh Suction 1 (x1.3) |
| undertow | parry | 9113807062 Cinder Block Slide On Stone Surface Course 2 (x1.4) |
| breakwater | parry | 9113421863 Bell Rings 6 (x0.7) |
| highwater | dodge | 9116801467 Metal Ronk Ring Stretch Of Pull Cord Wire 7 (x0.7) |
| riposte | parry | 9116690113 Metal Impacts 3 (x1.5) |
| feint | parry | 9119747270 Sword In 2 (x1.35) |

| Cue | Layers (ids of one layer are takes that alternate) |
|---|---|
| idle | 9113586144/9113585946/9113585957 |
| step | 9116654063/9116654108/9116654207 |
| notice | 9116909912 + 9114630597 |
| strike | 9114164475/9114164622/9114164739 |
| ground | 9119746598 + 9113524447 + 9125404340 |
| guard | 9116690449 |
| parried | 9116618112/9116618464 + 9116912010 |
| posture | 9113157481 + 9116690684 |
| phase | 9114630613 + 9116912010 |
| death | 9113157481 + 9116618323 + 9113585559 |
| mark_crown | 9116731694 |
| mark_lay | 9116731694 + 9116654384 |
| mark_burst | 9114630613 + 9125484359 |

### silk_matron

A great wet sac breathing under dry silk. Place loop: `hushcomb`.

| Warning | Answer | Own sound |
|---|---|---|
| stab | parry | 9113540465 Bone Cracks 31 (x1.2) |
| feint | parry | 9113540599 Bone Cracks 33 (x0.9); 9113540599 Bone Cracks 33 (x1.1) |
| silk | dodge | 9125406760 Bow Stretches Wood Creaking Ripping Tearing  (x1.3) |
| dust | out | 9114876115 Insect Wings 2 (x0.65) |
| eggs | out | 9119882039 Synth Whomps 38 (x0.7); 9119882039 Synth Whomps 38 (x0.8); 9119882039 Synth Whomps 38 (x0.9) |
| shriek | jump | 9125474229 Creature Screech Pterodactyl Vocals Screams  (x0.75) |
| roll | out | 9120776877 Wing Flaps 1 (x0.6) |

| Cue | Layers (ids of one layer are takes that alternate) |
|---|---|
| idle | 9114520014/9114520165 |
| notice | 9119302978 + 9113978349 |
| strike | 9120628908/9119122929 |
| ground | 9119228614 + 9125484511 + 9114520165 |
| parried | 9113660936/9113660780 + 9113542554 |
| posture | 9125474878 + 9119228614 |
| phase | 9125474878 + 9113836714 + 9120775287 |
| death | 9125474519 + 9119228614 + 9114520014 |
| mark_tear | 9113836714 + 9113540085 |
| mark_stroke | 9119879867 |
| mark_fall | 9119228614 + 9125484700 |

### dust_heir

Moth wings and a thin needle: a dry flutter that chimes. Place loop: `hushcomb`.

| Warning | Answer | Own sound |
|---|---|---|
| needle | parry | 9119064531 Shears Metal Snips Scrapey Zuzzy Cuts 1 (x1.2); 9119064531 Shears Metal Snips Scrapey Zuzzy Cuts 1 (x1.35) |
| blink | parry | 9114303091 Elevator Bell Synth Chimes 6 (x1.5) |
| wingcut | jump | 9113443896 Bird Flying 2 (x1.2) |
| pounce | dodge | 9125473031 Creature Mix Pterodactyl Squawks Wing Flaps  (x1.1) |
| veil | out | 9119303232 Snake Hiss 5 (x1.1) |
| challenge | parry | 9113420778 Bell Rings 5 (x0.9) |
| feint | parry | 9113977085 Creature Mix Big Flying Insects 33 (x1) |

| Cue | Layers (ids of one layer are takes that alternate) |
|---|---|
| idle | 9113979716/9113977316/9113979554 |
| step | 9113542694/9113542363/9113542208 |
| notice | 9113979818 + 9114134956 |
| strike | 9119122925/9119122918/9119123175 |
| ground | 9113551773 + 9114658416 + 9125402963 |
| parried | 9116654525/9116654063 + 9113977177 |
| posture | 9114461215 + 9113540369 |
| phase | 9125415213 + 9113979818 + 9114134093 |
| death | 9113443901 + 9114134093 + 9119228614 |
| mark_tear | 9113716572 + 9125415213 |
| mark_fall | 9113524447 |

### red_cradle

Old timber groaning round a slow heartbeat. Place loop: `redroot`.

| Warning | Answer | Own sound |
|---|---|---|
| stab | parry | 9117334307 Pick Wood Tear 6 (x1.1) |
| trap | out | 9120964148 Wood Splinter 6 (x1.1) |
| pendulum | jump | 9118719903 Rope Stretch 3 (x0.7) |
| spill | out | 9119855716 Synth Whomp Boomy Pulsing Various Versions 2 (x0.9); 9119855716 Synth Whomp Boomy Pulsing Various Versions 2 (x1); 9119855716 Synth Whomp Boomy Pulsing Various Versions 2 (x1.1) |
| lines | out | 9112747791 Beanstalk Growth 4 (x1.1) |
| brood | out | 9113734496 Celery Break 1 (x0.6) |

| Cue | Layers (ids of one layer are takes that alternate) |
|---|---|
| idle | 9119879867/9119882039 + 9119879867/9119882039 + 9113741058/9113741313 |
| step | 9120842754/9117739443/9117738766 + 9120818605 |
| notice | 9113741313 + 9120818969 |
| strike | 9117034658/9125496397 + 9120963881 |
| ground | 9118633923 + 9125484367 + 9120963881 |
| parried | 9117333878/9120967605 + 9120897289 |
| posture | 9120838491 + 9119879867 |
| phase | 9118720096 + 9120967605 + 9125484359 |
| death | 9120964098 + 9113134455 + 9119879867 |

### assayer

Stone, chains, and a balance that rings like coin. Place loop: `forge_hall`.

| Warning | Answer | Own sound |
|---|---|---|
| pan_drop | out | 9113756530 Chain Hit Metal Impacts Metal Table Leg 4 (x0.75) |
| sweep | jump | 9116810256 Metal Scrape 3 (x0.55) |
| counterweight | parry | 9116654384 Metal Hits 12 (x0.8) |
| coins | out | 9114186118 Dropping Handful Nails Into Jar 1 (x1) |
| verdict | out | 9113584861 Brass Hand Bell 2 (x0.55) |
| court | out | 9113702955 Candles Blow Out Airy Breath Exhale 2 (x0.55) |

| Cue | Layers (ids of one layer are takes that alternate) |
|---|---|
| idle | 9113756069/9113757098/9113757391 |
| notice | 9114630556 + 9113807259 |
| strike | 9119705888/9117034658 + 9113756547 |
| ground | 9120479831 + 9125484871 + 9113756543 |
| parried | 9116502193/9116502203 + 9117198923 |
| posture | 9114221752 + 9113764228 |
| phase | 9114222746 + 9114630466 + 9113807632 |
| death | 9120479831 + 9113764228 + 9114630556 |

### bristle_boar

A dry bristled pig: snorts, squeals and hooves. Place loop: `elderwood`.

| Warning | Answer | Own sound |
|---|---|---|
| gore | parry | 9114850854 Human Pig Cu Grunting Snorting 6 (x0.9) |
| charge | dodge | 9117369876 Pig Squeals 1 (x0.8) |

| Cue | Layers (ids of one layer are takes that alternate) |
|---|---|
| idle | 9114850355/9114850608/9114850588 |
| step | 9113486062/9113485720/9113485888 |
| notice | 9117370040 + 9114850877 |
| strike | 9125496397/9125496394 |
| ground | 9113524447 + 9114658416 |
| parried | 9113542554/9113542557 + 9117370251 |
| posture | 9117370072 + 9113524237 |
| death | 9117370218 + 9113524237 |

### redroot_boar

A pig with wet wood growing through it: a torn shriek and creaking. Place loop: `redroot`.

| Warning | Answer | Own sound |
|---|---|---|
| gore | parry | 9118308674 Robot Screams Pig Squeals 4 (x1) |
| charge | dodge | 9118314102 Robot Screams Pig Squeals 52 (x0.75) |

| Cue | Layers (ids of one layer are takes that alternate) |
|---|---|
| idle | 9125470997/9125470318 + 9117334307/9117333878 |
| step | 9113486062/9113485720/9113485888 + 9117334307/9117333878 |
| notice | 9118311980 + 9120967605 |
| strike | 9125496397/9125496394 |
| ground | 9113524447 + 9120964148 |
| parried | 9117333878/9117334307 + 9117370251 |
| posture | 9113734496 + 9118311980 |
| death | 9118311980 + 9120967605 |

## Places

| Place | What one should hear | Ids |
|---|---|---|
| moonmere_water | Water moving low under the shrine. | 9112889917 |
| moonmere_hall | A drowned hall: slow air, nearly nothing. | 9119643885 |
| forge_furnace | Burners and pumps of a furnace that never stopped. | 9112839813 |
| forge_heap | Slag settling and bubbling. | 9112823197 |
| forge_hall | A great metal hall creaking under the mine. | 9116553418 |
| elderwood | Wind through old leaves. | 9116258071 |
| elderwood_deep | Far birds in heavy air. | 9112832288 |
| hushcomb | A swarm working somewhere close. | 9112881890 |
| redroot | The infected forest: ringing insects and wood that is still growing. | 9112810388, 9112747580 |

## Changes to shared client files (made)

- `Sfx.luau`: `Sfx.load`, `Sfx.raw`, `Sfx.loop` added, so ids outside the sound map go through the same buses and pool.
- `MobBeats.luau`: calls `BossVoice.step` and `forget`, and keeps its own footfall and bell quiet for covered kinds.
- `MobWarn.luau`: no generic warning cue for covered kinds.
- `MobSteel.luau`: no generic swing or slam for covered kinds.

## Patch for MobView.luau (not made, the combat helper has it open)

Without it the generic `stagger` chime sounds on top of a boss's posture cue.

```lua
-- beside the other requires
local BossVoice = require(script.Parent:WaitForChild("BossVoice"))

-- in onState, replace
		elseif state == "kneel" or state == "stagger" then
			Sfx.play("stagger", { at = at })
-- with
		elseif state == "kneel" or state == "stagger" then
			for _, view in views do
				if view.id == id and not BossVoice.covers(view.body.kind) then
					Sfx.play("stagger", { at = at })
				end
			end
```

Nothing is needed in `Combat.client.luau`: `BossVoice` listens to `Blocked` itself. The generic `block_perfect` still
plays there, the creature's `parried` cue lies over it.

## Open points

- `assayer` and `red_cradle` have no clips yet. Their warnings are filed as `pan_drop, sweep, counterweight, coins,
  verdict, court` and `stab, trap, pendulum, spill, lines, brood`. The clips `attack_<name>` must use these names, or
  the file is renamed. An unknown attack only gets the `out` sound.
- `silk_matron`, `dust_heir` and `slagback` had their clips still in work: their warnings follow the attack names of
  `art/mobs/clips_<kind>.py`. The test checks every exported attack clip against the file.
- The old kind `boar` (Bristle Boar of today's fights) is not covered, only `bristle_boar` and `redroot_boar`.
- `assets/LICENSES.md` does not exist in this project; the list of ids with names and lengths is below and in the data.

## All ids

| Id | Name | Creator | Seconds |
|---|---|---|---|
| 9112747578 | Beanstalk Growth 2 | ProSoundEffects | 56 |
| 9112747580 | Beanstalk Growth 1 | ProSoundEffects | 56 |
| 9112747788 | Beanstalk Growth 3 | ProSoundEffects | 56 |
| 9112747791 | Beanstalk Growth 4 | ProSoundEffects | 97 |
| 9112752570 | Bubbles Dribble Small Bloops 1 | ProSoundEffects | 14 |
| 9112775165 | Earthquake Rumble 1 | ProSoundEffects | 36 |
| 9112810388 | Jungle Insects 3 | ProSoundEffects | 100 |
| 9112823197 | Lava Rumble 1 | ProSoundEffects | 51 |
| 9112832288 | Mountain Birds 1 | ProSoundEffects | 32 |
| 9112839813 | Oil Refinery Ambience 1 | ProSoundEffects | 32 |
| 9112881890 | Sylph 1 | ProSoundEffects | 36 |
| 9112889917 | Underwater Ambience 1 | ProSoundEffects | 59 |
| 9113073596 | Air Pressure Scuba Gear 4 | ProSoundEffects | 8 |
| 9113074084 | Air Regulator Scuba Tank 2 | ProSoundEffects | 10 |
| 9113134455 | Apartment Bumps 2 | ProSoundEffects | 5 |
| 9113157481 | Armor Metal Clanks To Ground 1 | ProSoundEffects | 2 |
| 9113216700 | Avalanche Crashing 3 | ProSoundEffects | 3 |
| 9113220677 | Avalanche Rocky Destruction 3 | ProSoundEffects | 3 |
| 9113420778 | Bell Rings 5 | ProSoundEffects | 5 |
| 9113421363 | Bell Rings 10 | ProSoundEffects | 3 |
| 9113421863 | Bell Rings 6 | ProSoundEffects | 3 |
| 9113443896 | Bird Flying 2 | ProSoundEffects | 6 |
| 9113443901 | Bird Flying 1 | ProSoundEffects | 6 |
| 9113445305 | Blacksmith Anvil Hammer Hits 1 | ProSoundEffects | 1 |
| 9113445644 | Blacksmith Anvil Hammer Hits 9 | ProSoundEffects | 2 |
| 9113445829 | Blacksmith Anvil Hammer Hits 12 | ProSoundEffects | 2 |
| 9113446419 | Blacksmith Anvil Hammer Hits 2 | ProSoundEffects | 1 |
| 9113447116 | Blacksmith Anvil Hammer Hits 11 | ProSoundEffects | 2 |
| 9113447191 | Blacksmith Anvil Hammer Hits 13 | ProSoundEffects | 2 |
| 9113447422 | Blacksmith Anvil Hammer Hits 15 | ProSoundEffects | 1 |
| 9113447467 | Blacksmith Anvil Hammer Hits 16 | ProSoundEffects | 1 |
| 9113453540 | Blade Scrape Slide Metal Bar Against Knife 1 | ProSoundEffects | 4 |
| 9113454109 | Blade Scrape Slide Metal Bar Against Knife 5 | ProSoundEffects | 6 |
| 9113485712 | Body Hit 3 | ProSoundEffects | 1 |
| 9113485720 | Body Hit 2 | ProSoundEffects | 1 |
| 9113485888 | Body Hit 5 | ProSoundEffects | 1 |
| 9113486062 | Body Hit 8 | ProSoundEffects | 1 |
| 9113486067 | Body Hit 10 | ProSoundEffects | 1 |
| 9113486210 | Body Hit 11 | ProSoundEffects | 1 |
| 9113524237 | Body Impact 2 | ProSoundEffects | 1 |
| 9113524447 | Body Impact 3 | ProSoundEffects | 1 |
| 9113540085 | Bone Cracks 24 | ProSoundEffects | 4 |
| 9113540369 | Bone Cracks 29 | ProSoundEffects | 3 |
| 9113540465 | Bone Cracks 31 | ProSoundEffects | 3 |
| 9113540599 | Bone Cracks 33 | ProSoundEffects | 3 |
| 9113542208 | Bone Cracks 8 | ProSoundEffects | 1 |
| 9113542363 | Bone Cracks 10 | ProSoundEffects | 1 |
| 9113542554 | Bone Cracks 14 | ProSoundEffects | 1 |
| 9113542557 | Bone Cracks 13 | ProSoundEffects | 1 |
| 9113542694 | Bone Cracks 16 | ProSoundEffects | 1 |
| 9113551773 | Boom Thump Rattling Impacts Light Crunch 1 | ProSoundEffects | 2 |
| 9113584861 | Brass Hand Bell 2 | ProSoundEffects | 7 |
| 9113585559 | Breath Exhale 10 | ProSoundEffects | 5 |
| 9113585946 | Breath Exhale 15 | ProSoundEffects | 3 |
| 9113585957 | Breath Exhale 16 | ProSoundEffects | 3 |
| 9113586144 | Breath Exhale 17 | ProSoundEffects | 3 |
| 9113603658 | Bubble Pass By 3 | ProSoundEffects | 10 |
| 9113603907 | Bubble Pass By 4 | ProSoundEffects | 6 |
| 9113603908 | Bubble Pass By 6 | ProSoundEffects | 12 |
| 9113604150 | Bubble Pass By 9 | ProSoundEffects | 23 |
| 9113605402 | Bubble Whooshes Liquid Pass By 1 | ProSoundEffects | 10 |
| 9113605885 | Bubble Whooshes Liquid Pass By 1 | ProSoundEffects | 9 |
| 9113625729 | Bull Bellows 1 | ProSoundEffects | 4 |
| 9113625922 | Bull Bellows 6 | ProSoundEffects | 3 |
| 9113626283 | Bull Bellows 4 | ProSoundEffects | 3 |
| 9113628042 | Bull Bellows 13 | ProSoundEffects | 2 |
| 9113629672 | Bull Breaths 3 | ProSoundEffects | 1 |
| 9113629819 | Bull Breaths 5 | ProSoundEffects | 2 |
| 9113629992 | Bull Breaths 8 | ProSoundEffects | 2 |
| 9113630437 | Bull Breaths 16 | ProSoundEffects | 1 |
| 9113660780 | Cactus Crunches 4 | ProSoundEffects | 2 |
| 9113660936 | Cactus Crunches 5 | ProSoundEffects | 3 |
| 9113702955 | Candles Blow Out Airy Breath Exhale 2 | ProSoundEffects | 1 |
| 9113716572 | Canvas Rip Big Thick Canvas Tears 2 | ProSoundEffects | 1 |
| 9113734496 | Celery Break 1 | ProSoundEffects | 3 |
| 9113741058 | Cello Groans 4 | ProSoundEffects | 8 |
| 9113741313 | Cello Groans 10 | ProSoundEffects | 5 |
| 9113756069 | Chain Hit Metal Impacts Metal Table Leg 2 | ProSoundEffects | 3 |
| 9113756530 | Chain Hit Metal Impacts Metal Table Leg 4 | ProSoundEffects | 4 |
| 9113756543 | Chain Hit Metal Impacts Metal Table Leg 5 | ProSoundEffects | 3 |
| 9113756547 | Chain Hit Metal Impacts Metal Table Leg 6 | ProSoundEffects | 2 |
| 9113757098 | Chain Hit Metal Impacts Metal Table Leg 1 | ProSoundEffects | 2 |
| 9113757391 | Chain Hit Metal Impacts Metal Table Leg 8 | ProSoundEffects | 2 |
| 9113760085 | Chain Movement 1 | ProSoundEffects | 1 |
| 9113760226 | Chain Movement 4 | ProSoundEffects | 1 |
| 9113760230 | Chain Movement 2 | ProSoundEffects | 2 |
| 9113760343 | Chain Movement 6 | ProSoundEffects | 2 |
| 9113760351 | Chain Movement 5 | ProSoundEffects | 2 |
| 9113763820 | Chain Rattles 3 | ProSoundEffects | 3 |
| 9113764228 | Chains And Metal Impacts 1 | ProSoundEffects | 4 |
| 9113803790 | Church Bells 3 | ProSoundEffects | 4 |
| 9113803913 | Church Bell Single Hits Double At Head 1 | ProSoundEffects | 12 |
| 9113804171 | Church Bell Single Hits Double At Head 4 | ProSoundEffects | 5 |
| 9113804401 | Church Bell Soft Clanking Hits 2 | ProSoundEffects | 4 |
| 9113804421 | Church Bell Soft Clanking Hits 1 | ProSoundEffects | 6 |
| 9113805800 | Cinder Block Impact Falling To Dirt 9 | ProSoundEffects | 3 |
| 9113807062 | Cinder Block Slide On Stone Surface Course 2 | ProSoundEffects | 5 |
| 9113807259 | Cinder Block Slide On Stone Surface Course 1 | ProSoundEffects | 20 |
| 9113807632 | Cinder Block Slide On Stone Surface Course 3 | ProSoundEffects | 12 |
| 9113836714 | Cloth Rip Zippy 8 | ProSoundEffects | 1 |
| 9113977085 | Creature Mix Big Flying Insects 33 | ProSoundEffects | 2 |
| 9113977177 | Creature Mix Big Flying Insects 1 | ProSoundEffects | 1 |
| 9113977316 | Creature Mix Big Flying Insects 4 | ProSoundEffects | 1 |
| 9113978349 | Creature Mix Big Flying Insects 25 | ProSoundEffects | 2 |
| 9113979554 | Creature Mix Big Flying Insects 9 | ProSoundEffects | 1 |
| 9113979716 | Creature Mix Big Flying Insects 12 | ProSoundEffects | 1 |
| 9113979818 | Creature Mix Flying Insects Flutter Vocal 1 | ProSoundEffects | 2 |
| 9114036511 | Deep Impacts 7 | ProSoundEffects | 1 |
| 9114079718 | Dinosaur Footsteps Boomy Thumps 2 | ProSoundEffects | 2 |
| 9114079968 | Dinosaur Footsteps Boomy Thumps 6 | ProSoundEffects | 2 |
| 9114134093 | Door Chime Various Two Three Note Melodies 2 | ProSoundEffects | 4 |
| 9114134956 | Door Chime Various Two Three Note Melodies 6 | ProSoundEffects | 6 |
| 9114164475 | Dowel Swishes Thin Singles Many Versions 1 | ProSoundEffects | 0 |
| 9114164622 | Dowel Swishes Thin Singles Many Versions 5 | ProSoundEffects | 0 |
| 9114164739 | Dowel Swishes Thin Singles Many Versions 6 | ProSoundEffects | 0 |
| 9114186118 | Dropping Handful Nails Into Jar 1 | ProSoundEffects | 10 |
| 9114204396 | Dumpster Bangs 7 | ProSoundEffects | 5 |
| 9114221327 | Earthquake Debris 4 | ProSoundEffects | 4 |
| 9114221752 | Earthquake Debris 2 | ProSoundEffects | 12 |
| 9114222746 | Earthquake Deep Subterranean Booms 4 | ProSoundEffects | 63 |
| 9114303091 | Elevator Bell Synth Chimes 6 | ProSoundEffects | 3 |
| 9114352428 | Evil Church Bell Twisted Bent Average 1 | ProSoundEffects | 8 |
| 9114442751 | Fire Whoosh 2 | ProSoundEffects | 1 |
| 9114446277 | Fire Whoosh 6 | ProSoundEffects | 2 |
| 9114446852 | Fire Whoosh 15 | ProSoundEffects | 1 |
| 9114461215 | Flag Flapping 1 | ProSoundEffects | 7 |
| 9114520014 | Food Valley 11 | ProSoundEffects | 2 |
| 9114520165 | Food Valley 15 | ProSoundEffects | 2 |
| 9114554567 | Gas Fire Explosion 3 | ProSoundEffects | 4 |
| 9114559697 | Gavel Hit Wood Mallet Hit Wood Impacts 5 | ProSoundEffects | 0 |
| 9114630466 | Gong Humming Metallic Whomping Impacts 1 | ProSoundEffects | 16 |
| 9114630556 | Gong Humming Metallic Whomping Impacts 2 | ProSoundEffects | 12 |
| 9114630597 | Gong No Hit 1 | ProSoundEffects | 11 |
| 9114630613 | Gong No Hit 2 | ProSoundEffects | 7 |
| 9114658160 | Gravel Shovel And Scrape 3 | ProSoundEffects | 1 |
| 9114658416 | Gravel Slide 1 | ProSoundEffects | 2 |
| 9114820638 | Horn Blow 2 | ProSoundEffects | 4 |
| 9114850355 | Human Pig Cu Grunting Snorting 1 | ProSoundEffects | 1 |
| 9114850588 | Human Pig Cu Grunting Snorting 5 | ProSoundEffects | 3 |
| 9114850608 | Human Pig Cu Grunting Snorting 4 | ProSoundEffects | 1 |
| 9114850854 | Human Pig Cu Grunting Snorting 6 | ProSoundEffects | 4 |
| 9114850877 | Human Pig Cu Grunting Snorting 7 | ProSoundEffects | 6 |
| 9114876115 | Insect Wings 2 | ProSoundEffects | 2 |
| 9116258071 | Leaves Rustle Wind Blowing Through Trees 1 | ProSoundEffects | 76 |
| 9116290951 | Lion Growls 7 | ProSoundEffects | 3 |
| 9116291366 | Lion Growls 14 | ProSoundEffects | 1 |
| 9116298078 | Lion Roar Cu 4 | ProSoundEffects | 1 |
| 9116495722 | Medium Pressure Air Release 2 | ProSoundEffects | 5 |
| 9116495977 | Medium Pressure Air Release 4 | ProSoundEffects | 5 |
| 9116496050 | Medium Pressure Air Release 7 | ProSoundEffects | 5 |
| 9116496074 | Medium Pressure Air Release 6 | ProSoundEffects | 5 |
| 9116502193 | Metal 50 Gallon Drum 4 | ProSoundEffects | 4 |
| 9116502203 | Metal 50 Gallon Drum 5 | ProSoundEffects | 3 |
| 9116553418 | Metal Creaks Interior Warehouse 1 | ProSoundEffects | 40 |
| 9116618112 | Metal Drops Clanking Impacts On Concrete 24 | ProSoundEffects | 2 |
| 9116618323 | Metal Drops Clanking Impacts On Concrete 26 | ProSoundEffects | 2 |
| 9116618464 | Metal Drops Clanking Impacts On Concrete 28 | ProSoundEffects | 3 |
| 9116618727 | Metal Drops Clanking Impacts On Concrete 31 | ProSoundEffects | 3 |
| 9116644054 | Metal Hatch Squeak Open Quickly Close 2 | ProSoundEffects | 2 |
| 9116654063 | Metal Hits 7 | ProSoundEffects | 5 |
| 9116654108 | Metal Hits 8 | ProSoundEffects | 4 |
| 9116654207 | Metal Hits 9 | ProSoundEffects | 4 |
| 9116654384 | Metal Hits 12 | ProSoundEffects | 3 |
| 9116654525 | Metal Hits 13 | ProSoundEffects | 2 |
| 9116668848 | Metal Impact 1 | ProSoundEffects | 1 |
| 9116669121 | Metal Impact 4 | ProSoundEffects | 1 |
| 9116670099 | Metal Impact 7 | ProSoundEffects | 1 |
| 9116690113 | Metal Impacts 3 | ProSoundEffects | 3 |
| 9116690418 | Metal Impacts 7 | ProSoundEffects | 3 |
| 9116690449 | Metal Impacts 6 | ProSoundEffects | 4 |
| 9116690684 | Metal Impacts 10 | ProSoundEffects | 5 |
| 9116731694 | Metallic Drop 2 | ProSoundEffects | 2 |
| 9116801467 | Metal Ronk Ring Stretch Of Pull Cord Wire 7 | ProSoundEffects | 4 |
| 9116805687 | Metal Scrape 5 | ProSoundEffects | 15 |
| 9116806259 | Metal Scrape 11 | ProSoundEffects | 18 |
| 9116810256 | Metal Scrape 3 | ProSoundEffects | 49 |
| 9116904242 | Metal Tube Swishes Single And Multiple 8 | ProSoundEffects | 0 |
| 9116909912 | Metal Zing By Bright Scrape Ringy Pass By 1 | ProSoundEffects | 1 |
| 9116912010 | Metal Zing By Bright Scrape Ringy Pass By 2 | ProSoundEffects | 1 |
| 9117034658 | Mrtwister Huge Beefy Swishes Whipping By 12 | ProSoundEffects | 3 |
| 9117198923 | Pan Hits With Knuckles Heads 1 | ProSoundEffects | 11 |
| 9117333878 | Pick Wood Tear 1 | ProSoundEffects | 2 |
| 9117334307 | Pick Wood Tear 6 | ProSoundEffects | 1 |
| 9117369876 | Pig Squeals 1 | ProSoundEffects | 3 |
| 9117370040 | Pig Squeals 2 | ProSoundEffects | 2 |
| 9117370072 | Pig Squeals 3 | ProSoundEffects | 2 |
| 9117370218 | Pig Squeals 5 | ProSoundEffects | 1 |
| 9117370251 | Pig Squeals 7 | ProSoundEffects | 1 |
| 9117388204 | Pipe Monster 3 | ProSoundEffects | 2 |
| 9117388390 | Pipe Monster 5 | ProSoundEffects | 3 |
| 9117388761 | Pipe Monster 1 | ProSoundEffects | 3 |
| 9117738766 | Pole Plant 8 | ProSoundEffects | 1 |
| 9117739443 | Pole Plant 14 | ProSoundEffects | 1 |
| 9117823374 | Pool Jumps Splashes Water Impact Swimming 4 | ProSoundEffects | 2 |
| 9117870863 | Power Down 4 | ProSoundEffects | 1 |
| 9117999877 | Racquetball Racquet Swishes High Pitch 7 | ProSoundEffects | 0 |
| 9118158795 | Reverse Suck 1 | ProSoundEffects | 2 |
| 9118308674 | Robot Screams Pig Squeals 4 | ProSoundEffects | 4 |
| 9118311980 | Robot Screams Pig Squeals 36 | ProSoundEffects | 3 |
| 9118314102 | Robot Screams Pig Squeals 52 | ProSoundEffects | 2 |
| 9118587493 | Rock Drop On Concrete Drops Breaks 1 | ProSoundEffects | 1 |
| 9118587494 | Rock Drop On Concrete Drops Breaks 2 | ProSoundEffects | 1 |
| 9118587701 | Rock Drop On Concrete Drops Breaks 4 | ProSoundEffects | 2 |
| 9118589474 | Rock Drops 10 Ft High Onto Rocks Dirt 5 | ProSoundEffects | 4 |
| 9118607563 | Rock Hits Rock On Rock Various Versions 1 | ProSoundEffects | 1 |
| 9118608146 | Rock Hits Rock On Rock Various Versions 8 | ProSoundEffects | 1 |
| 9118608925 | Rock Hits Rock On Rock Various Versions 8 | ProSoundEffects | 1 |
| 9118609285 | Rock Hits Rock On Rock Various Versions 10 | ProSoundEffects | 1 |
| 9118633923 | Rock Impacts Deep Crunchy Hits 12 | ProSoundEffects | 3 |
| 9118661726 | Rock Rolls Down Concrete Ramp Tumble 2 | ProSoundEffects | 7 |
| 9118690959 | Rocks Movement 1 | ProSoundEffects | 3 |
| 9118691236 | Rocks Movement 3 | ProSoundEffects | 3 |
| 9118691818 | Rocks Movement 2 | ProSoundEffects | 2 |
| 9118692209 | Rocks Movement 3 | ProSoundEffects | 39 |
| 9118692384 | Rocks Movement 5 | ProSoundEffects | 2 |
| 9118693444 | Rocks Tumble 1 | ProSoundEffects | 3 |
| 9118719903 | Rope Stretch 3 | ProSoundEffects | 12 |
| 9118720096 | Rope Stretch 4 | ProSoundEffects | 20 |
| 9119037874 | Shale Break 15 | ProSoundEffects | 1 |
| 9119042093 | Shale Break 12 | ProSoundEffects | 2 |
| 9119064531 | Shears Metal Snips Scrapey Zuzzy Cuts 1 | ProSoundEffects | 1 |
| 9119076916 | Shing Ringy 5 | ProSoundEffects | 2 |
| 9119122918 | Shrapnel Whiz 5 | ProSoundEffects | 1 |
| 9119122925 | Shrapnel Whiz 4 | ProSoundEffects | 1 |
| 9119122929 | Shrapnel Whiz 3 | ProSoundEffects | 1 |
| 9119123175 | Shrapnel Whiz 6 | ProSoundEffects | 1 |
| 9119228132 | Slow Whoosh Beefy Airy Pass By 5 | ProSoundEffects | 1 |
| 9119228614 | Slug Body Fall 5 | ProSoundEffects | 2 |
| 9119302978 | Snake Hiss 2 | ProSoundEffects | 7 |
| 9119303232 | Snake Hiss 5 | ProSoundEffects | 6 |
| 9119635388 | Steer Bellows 8 | ProSoundEffects | 5 |
| 9119643885 | Storm Drain Presence 2 | ProSoundEffects | 48 |
| 9119705888 | Swish Spin 4 | ProSoundEffects | 3 |
| 9119746592 | Sword Hit 2 | ProSoundEffects | 1 |
| 9119746598 | Sword Hit 1 | ProSoundEffects | 1 |
| 9119747270 | Sword In 2 | ProSoundEffects | 1 |
| 9119748925 | Sword Slide Into Scabbard 2 | ProSoundEffects | 2 |
| 9119750035 | Sword Swishes 2 | ProSoundEffects | 1 |
| 9119855716 | Synth Whomp Boomy Pulsing Various Versions 2 | ProSoundEffects | 3 |
| 9119879867 | Synth Whomps 9 | ProSoundEffects | 1 |
| 9119882039 | Synth Whomps 38 | ProSoundEffects | 1 |
| 9120310416 | Underwater Bubbles Deeper Med Short Bursts 6 | ProSoundEffects | 1 |
| 9120344071 | Underwater Movement 303 | ProSoundEffects | 5 |
| 9120345757 | Underwater Movement 902 | ProSoundEffects | 5 |
| 9120479831 | Wall Crash 2 | ProSoundEffects | 6 |
| 9120628908 | Web Shoot Juicy Releases Spurts 2 | ProSoundEffects | 1 |
| 9120736182 | Whoosh Suction 1 | ProSoundEffects | 4 |
| 9120775287 | Wing Flaps 14 | ProSoundEffects | 2 |
| 9120776877 | Wing Flaps 1 | ProSoundEffects | 2 |
| 9120818445 | Wood Crack 1 | ProSoundEffects | 19 |
| 9120818605 | Wood Crack 2 | ProSoundEffects | 8 |
| 9120818969 | Wood Crack Busy Clunky Splintering 3 | ProSoundEffects | 75 |
| 9120838491 | Wood Destruction 1 | ProSoundEffects | 14 |
| 9120842754 | Wood Drag Log Drop 3 | ProSoundEffects | 2 |
| 9120881884 | Wood Groan Creak Opening Wood Chest Coffin 8 | ProSoundEffects | 2 |
| 9120897289 | Wood Impact 10 | ProSoundEffects | 1 |
| 9120957469 | Wood Roof Crash 2 | ProSoundEffects | 4 |
| 9120957949 | Wood Scrape Dried Palm Fronds Swishing By 3 | ProSoundEffects | 2 |
| 9120963881 | Wood Splinter 1 | ProSoundEffects | 4 |
| 9120964098 | Wood Splinter 4 | ProSoundEffects | 10 |
| 9120964148 | Wood Splinter 6 | ProSoundEffects | 9 |
| 9120967605 | Wood Tear Ripping Bursts Sharp Crackling 3 | ProSoundEffects | 3 |
| 9125402963 | Boom Impact Deep Distant Thumping Hits Boomi | ProSoundEffects | 3 |
| 9125404340 | Boom Impact Deep Distant Thumping Hits Boomi | ProSoundEffects | 3 |
| 9125406760 | Bow Stretches Wood Creaking Ripping Tearing  | ProSoundEffects | 1 |
| 9125407250 | Bow Stretches Wood Creaking Ripping Tearing  | ProSoundEffects | 1 |
| 9125415213 | Burlap Rip Short Cu Tears Fast Many Versions | ProSoundEffects | 1 |
| 9125470318 | Creature Growls Lion Deep Guttural Rumbling  | ProSoundEffects | 2 |
| 9125470501 | Creature Growls Lion Deep Guttural Rumbling  | ProSoundEffects | 2 |
| 9125470997 | Creature Growls Lion Deep Guttural Rumbling  | ProSoundEffects | 2 |
| 9125473031 | Creature Mix Pterodactyl Squawks Wing Flaps  | ProSoundEffects | 1 |
| 9125474229 | Creature Screech Pterodactyl Vocals Screams  | ProSoundEffects | 1 |
| 9125474519 | Creature Screech Pterodactyl Vocals Screams  | ProSoundEffects | 1 |
| 9125474878 | Creature Screech Pterodactyl Vocals Screams  | ProSoundEffects | 1 |
| 9125484359 | Deep Hits Big Reverberant Booms Rumbling Tai | ProSoundEffects | 4 |
| 9125484367 | Deep Hits Big Reverberant Booms Rumbling Tai | ProSoundEffects | 4 |
| 9125484511 | Deep Hits Big Reverberant Booms Rumbling Tai | ProSoundEffects | 6 |
| 9125484700 | Deep Hits Big Reverberant Booms Rumbling Tai | ProSoundEffects | 4 |
| 9125484871 | Deep Hits Big Reverberant Booms Rumbling Tai | ProSoundEffects | 5 |
| 9125496394 | Dowel Swish Bamboo Thick Midrange Leg Kicks  | ProSoundEffects | 0 |
| 9125496397 | Dowel Swish Bamboo Thick Midrange Leg Kicks  | ProSoundEffects | 1 |
| 9125514674 | Drum Tom Tom Single Hits Bent Drum Head Stri | ProSoundEffects | 3 |
| 9125672562 | Metal Impact Sledge Hammer Hits On 5 Ft I- B | ProSoundEffects | 2 |
| 9125876215 | Rock Scrape Deep Bouncy Drags Rumbling Clunk | ProSoundEffects | 2 |
| 9125879362 | Rock Scrape Deep Clunky Slides Rumbling Thun | ProSoundEffects | 1 |
| 9125883658 | Rock Scrape On Concrete Constant Dragging Dr | ProSoundEffects | 3 |
| 9126013382 | Swish Med High End Sharp Swords Fast Punches | ProSoundEffects | 0 |
| 9126013811 | Swish Med High End Sharp Swords Fast Punches | ProSoundEffects | 1 |
| 9126014013 | Swish Med High End Sharp Swords Fast Punches | ProSoundEffects | 1 |
| 9126239755 | Wood Crack Thick Splintering Bursts Creaking | ProSoundEffects | 6 |
