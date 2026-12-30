# Beasts and many-legged monsters: why they look stiff and what to change

Study of 2026-12-30. Read only: nothing in the game was changed. Feedback: Ridge Wolf 3, Mire Slime 3, Antler King 4, Silk Matron 5, Dust Heir 5, Slagback 5, Thorn Golem 5, Red Cradle 6.

Marks used below: **M** measured (by me from our files, or by a cited study), **S** stated by a source (guide, wiki, article), **O** my opinion or design proposal, **U** from my general knowledge, not verified this run.

Our numbers come from decoding `src/shared/Data/MobClips`, `MobRigs`, `BossFights.luau` and `Mobs.luau`. Body lengths (BL) are the model's long axis without antlers or tail, from `art/mobs/work/*.points.json`: wolf 5, boar 6.5, antler king 14, slagback 20, matron 32. Films were checked as contact sheets in `art/out/work/study_beast/`.

## 1. Verdict

The clips are not the main fault. Spines bend, heads whip, poses have anticipation. The bodies **stay where they are**, **turn without moving their legs**, **carry no momentum**, and nothing at run time reacts to how they move. Rigs are a second fault for the wolf, stag and slime only.

## 2. Causes, ranked

### 1. Four of five beast bosses stand still while they wait
- `waits = { back = 0, side = 0 }` in `src/shared/Data/BossFights.luau:355` (Antler King), `:1137` (Silk Matron), `:1745` (Red Cradle), `:2037` (Slagback).
- `src/shared/Rules/BossFight.luau:310-311` then returns `"stand", 0`, and `Rules/Enemy.luau:1102` turns that into no movement. Within `hold + 2` studs they only rotate.
- Only the Dust Heir circles (`back 3.5, side 4`, near `BossFights.luau:922`), at 4 studs a second.

### 2. Attacks do not travel (M)

| Boss | Attacks that move the body | Share of attack time spent travelling | Longest move |
|---|---|---|---|
| Antler King | 3 of 9 (charge, leap, charge_turn) | 15% | 80 studs, 5.7 BL |
| Dust Heir | 6 of 8 (five of them 3 to 7 studs) | 7% | pounce 12 studs, blink 14 |
| Slagback | 1 of 8 (slide) | 3% | 30 studs, 1.5 BL |
| Silk Matron | 0 of 7 | 0% | 0 (`SILK_MATRON.md`: "She never travels in an attack") |
| Red Cradle | 0 of 6 | 0% | 0 |

With the breath between attacks (0.8 to 1.15 s) the root of the stag is planted about 9 seconds in 10, the others more (estimate from the tables, walking to a far player not counted).

Small ones for comparison: wolf lunge 17 studs (3.4 BL), bite 2.5, double 4. Boar charge 46 (7 BL), gore 2. The boar charge is the best travel we have. Thorn Golem: no attack travels at all (`Mobs.luau:1409` onward).

### 3. Turning is either frozen or instant, and never animated
- Antler King `turn = 0.7` rad/s (40 degrees a second, `BossFights.luau:345`): 4.5 s to face a player behind him. Matron 0.52 (30 degrees).
- Ordinary mobs use `TURN = 9` rad/s (`Enemy.luau:168`): the wolf spins 515 degrees a second like a turret.
- `turn_left` and `turn_right` clips exist for stag, matron, slagback and cradle, but `Rules/MobClip.luau:85-155` never asks for them (`ANTLER_KING.md` and `SLAGBACK.md` say so). Feet skate or hover while the body rotates.

### 4. No momentum and no runtime layer
- `Enemy.luau:953-964`: speed is set in one tick. No acceleration, braking, skid or turning arc.
- `client/MobView.luau:445-470`: position and yaw are exponential smoothing. Nothing leans into a turn, bends the spine along the path, looks at the player with the head, or lets the tail lag. The only live layer is the hit recoil (`MobView.luau:903`). Springs are baked into clips, so they cannot react to real movement.
- Attack clips blend in over 0.06 s (`MobView.luau:592`): from a walk the pose pops.
- `client/MobBody.luau` draws rigid parts on joints and has no IK.

### 5. The gallop plays in slow motion or does not exist
- Chasing uses `walk * 1.5` when the gap is small (`Enemy.luau:1123`) and `MobClip.luau:150` picks `run` above 6.5 studs/s. Wolf: 7.5 studs/s plays a gallop drawn for 19, so at 0.39 of its rate. That reads as floating and stiff.
- The stag has no gallop. `run` is a trot at 10.4 studs/s (`art/mobs/clips_antler_king.py:248`), 0.74 BL a second.
- Slagback has no `run` clip and runs at 5 (0.25 BL/s). Matron walk 1.6, run 1.8 (0.06 BL/s).
- Circling wolves move at 3.5 studs/s (`Enemy.luau:1130`).

### 6. Wolf anatomy
- Footfall in `art/mobs/clips_ridge_wolf.py:55` is BL 0, BR 0.10, FL 0.45, FR 0.56: a transverse (horse) gallop. Dogs and wolves use a rotary gallop (BL, BR, FR, FL).
- One spine hinge, one neck joint (`art/mobs/ridge_wolf.py:189-202`). The 58 degrees of spine bend in the run is a good amount, but all of it folds at one point, so it reads as a hinged toy. No shoulder blade, so the front leg swings from a fixed socket.

### 7. Thorn Golem has no weight
Every clip of `MobClips/thorn_golem_new*.luau` has a root track of zero, including walk, run, stomp and hammer: the hips never rise, drop or shift. Waist bends up to 80 degrees over feet and pelvis that stay put. Idle is 91% motionless.

### 8. Mire Slime is small and nearly static
3.5 by 1.9 studs, 4 joints (Puddle, Skirt, Body, Lantern). Idle never passes my motion threshold (100% still), walk has no vertical travel, attack clips are still for 52 to 69% of their length.

### Minor
Red Cradle idle is motionless for 77% of its loop. Ordinary packs take turns (`Rules/Turns.luau`: one light and one heavy attacker per player, blows 0.4 s apart) and the rest circle at a walk with no flanking rule.

## 3. Our numbers against the real animal

| | Ours (M) | Reference |
|---|---|---|
| Wolf "walk" | diagonal pairs (a trot) at duty 0.48, stride 3.7, 0.67 s clip | a walk is LH, LF, RH, RF with three feet down, duty above 0.5; a trot is diagonal pairs (S). Fine as a trot, but there is no true stalking walk |
| Wolf run | stride 9.6 studs (1.9 BL), 0.5 s, 2 Hz, duty 0.23, spine 58 degrees at one joint | rotary gallop, two flights: gathered and extended, full back flexion and extension (S). 2.5 to 3 Hz flat out (U) |
| Wolf travel | walk 5, run 19 studs/s (3.8 BL/s) | travel trot 8.7 km/h (M, Mech 1994). Running 55 to 70 km/h (S, weak) |
| Stag | trot only, spine 10 degrees | large antlered deer prefer a fast trot; white-tail and mule deer bound with extended suspension (S) |
| Matron walk | 3.6 s cycle, stride 6 | spiders walk on two alternating leg sets, duty 0.63 to 0.68 in a tarantula (M); fast species run near 10 Hz with flights (M) |
| Turning | 30 to 515 degrees a second, no lean | dogs lose speed as the turn tightens (M): slow, plant, then go |

## 4. What the good games do

- **Attack shape (S, Dark Souls 3 breakdown):** readable opening pose, signal plus strike at least 340 ms, hitbox live only 2 to 4 frames, end pose at least 170 to 240 ms, the return is the longest part and the player's window.
- **Elden Ring, Red Wolf (S):** leaping bite that lands behind you and pivots 180; sideways dash that leaves blades behind; jump with a projectile; sword plunge with long recovery. It is almost never in front of you twice.
- **Bloodborne, Cleric Beast (S):** grab, multi-swing combo ending in a slam, high forward leap, jumps away from thrown items. Safe spot is behind, so the player is made to move round it.
- **Sekiro, Blazing Bull (S):** head drops, charge, can chain into an uppercut, poor cornering, quick hip check for anyone at its flank, crash into a wall stuns it.
- **Sekiro, Guardian Ape (S):** flurries, swipe grab (jump), body slam grab (dodge), big leap with a thrown attack and long recovery, jumps back to roar. It changes distance on its own all the time.
- **Monster Hunter (S):** temporary animations are tested for play first and polished later; the aim is an animal that behaves like an animal, and the wind-up alone tells what comes.
- **Hollow Knight (S):** picks attacks by the player's distance. I found no published frame data.
- **Shadow of the Colossus:** I found no usable measured or first-hand source on its movement this run. The weight lesson below (hips lead, extremities follow) is O.
- **Packs (M, simulation, Muro 2011):** two rules are enough to encircle: close to a safe distance, then move away from other wolves at that distance.

No frame data for the FromSoftware beasts was found. All timings in section 6 are proposals (O).

## 5. Rules with numbers (O unless marked)

1. **Never planted.** In reach and not attacking: strafe, pace or stalk at 0.5 to 1 BL/s. No stop longer than 0.6 s except a posed tell.
2. **Travel.** At least 2 of 3 attacks move the body 1 BL or more. Every boss has a gap closer of 3 BL or more and one exit (leap back or through). Peak speed in a strike: 8 BL/s for wolf size, 3 BL/s for huge.
3. **Timing.** Warn 0.45 to 0.9 s (1.2 for the delayed one), travel 0.15 to 0.4, hit live 0.07 to 0.13, final recovery 1.0 to 1.6. Between chained hits 0.2 to 0.45.
4. **Chains.** 2 to 4 links, re-aim up to 50 degrees between links (`Enemy.REAIM` already does it), vary the gap so the rhythm cannot be memorised in one go.
5. **Recovery moves.** A charge ends in a skid of 0.5 to 1 BL over 0.35 to 0.5 s with feet braced, then a turn hop, then sometimes a shake-off (0.6 s). The body never just halts.
6. **Acceleration.** 0.2 to 0.35 s to full speed (wolf), 0.6 s (stag, slagback). Braking the same, with chest dip.
7. **Turning.** Under 45 degrees: head, neck, spine bend first, feet follow. 45 to 135: step turn clip. Over 135: hop turn, 0.3 to 0.45 s. Bosses at least 2 rad/s when walking, with legs. Never rotate a body whose feet are not stepping.
8. **Runtime layer** (MobView, all beasts): roll into a turn up to 15 degrees; spine yaw toward the turn up to 20; tail swings opposite with 0.1 s lag; head and neck look at the player up to 60; pitch down 8 on braking, up 8 on starting; drop hips on landing by 10% of leg length with a spring.
9. **Gait choice by stride, not fixed speed.** Keep each clip between 0.75 and 1.3 of its drawn rate. Walk duty 0.6 to 0.7, trot 0.4 to 0.5, gallop 0.2 to 0.3.
10. **Gallop.** Rotary for wolf (phases BL 0, BR 0.1, FR 0.5, FL 0.6, mirrored for the other lead), transverse for stag, boar, slagback. Spine 45 to 60 degrees shared over two joints (wolf), 15 to 25 (stag). Gathered and extended flights. Stride 2 to 2.5 BL for the wolf.
11. **Overlap.** Hips lead, then chest, neck, head, tail, 2 to 4 frames apart at 60.
12. **Pack.** Ring of radius 12 to 16, wolves at least 360/n degrees apart, one feints in front, one behind lunges, howl starts the run. Never all at one speed: offset phase and speed by 10%.
13. **Weight for big ones.** Hips travel in every step and blow: 0.3 to 0.8 studs of bob, shift over the planted foot before lifting the other.

## 6. Move lists (all O)

Travel is studs. Answers: P parry, B block, D dodge, J jump. Times in seconds: warn / strike travel / recovery. "Re-aim" means the server turns it between links. `BossFight.go` steps are straight `ahead` and `right` runs with `turn`, `aim` and `blink`, so arcs below are two or three short steps.

### Ridge Wolf (run 22, chase always gallops, circle at trot 9)
| Move | Travel | Floor shape | Timing | Answer |
|---|---|---|---|---|
| Lunge through (rework) | 22, ends behind you, skid and pivot | strip 22 x 3 | 0.55 / 0.35 / 0.9 | D sideways, P |
| Flank dart | 8 sideways then 10 in | cone 7 | 0.35 hop + 0.4 / 0.25 / 0.8 | D, B |
| Snap chain (3) | 4 + 4 + 6 | cones 7, re-aimed | 0.45, gaps 0.25 and 0.45 / 0.12 / 1.2 | P each |
| Hamstring run-by | 26 in an arc past your side | strip 26 x 4 | 0.5 / 0.7 / 0.7 | J, D away |
| Pounce pin | 18 in the air | circle 4 at landing | 0.9 flat crouch / 0.4 / 1.4 miss | D late |
| Retreat hop | 10 back, 0.3 | none | opener | chase it |
| Howl and close | pack runs to new ring points | none | 0.8 | interrupt |

Pack: two wolves lunge from opposite sides 0.6 apart.

### Antler King (turn 2 when walking; add a true gallop at 26, stride 18)
| Move | Travel | Floor shape | Timing | Answer |
|---|---|---|---|---|
| Stalking circle (waiting) | walk 5 sideways, crown toward you | none | loop | |
| Gallop charge with skid turn | 56, skids 8, hop turns, 40 back | strip lane 8, twice | 1.0 / 1.3 / 1.6 | D sideways |
| Chain charge (phase 2) | 3 x 36 | three lanes, shown one at a time | 0.9, 0.5, 0.7 / 0.8 each / 2.0 panting | D, third is late |
| Sweep, stepping (rework) | 10 forward through the swing | cone 14, 80 half | 0.8 / 0.3 / 1.1 | J, D back |
| Back kick into wheel | 6 back, turns 180 | circle 5 behind then cone 12 | 0.55 + 0.4 / 0.2 / 1.2 | P, P |
| Rear and three stamps | 3 x 6 walking on hind legs | circles 6.5, one by one | 1.0, gaps 0.4 and 0.55 / 0.12 / 1.3 | roll out each |
| Leap (rework) | 40, lands with a slide of 8 | circle 9 + ring | 0.85 / 0.7 / 1.5 | J the ring |
| Bounding retreat into Root Call | 30 back in two bounds | rings 6 to 20 | 0.4 + 0.95 / 0.6 / 1.4 | gap or J |
| Shake off (when players hug him) | pivots 90 | circle 9 | 0.5 / 0.3 / 0.6 | D out |

### Silk Matron (stays heavy, but the front half travels and she can leave the floor on silk)
Walk 6, turn 1.6 with leg stepping in two alternating sets, waiting: side-steps at 4 with the abdomen lagging.
| Move | Travel | Floor shape | Timing | Answer |
|---|---|---|---|---|
| Scuttle rush | 30 in 0.8, legs at 4 Hz | strip 30 x 10 | 0.9 reared / 0.8 / 1.4 skid | D sideways |
| Blade pair with step | 8 + 8 | two circles r 4, re-aimed | 0.62, gap 0.4 / 0.2 / 1.2 | P, P |
| Silk zip | yanks herself 40 to a wall anchor | thread line, then circle 10 | 0.7 / 0.45 / 1.2 | D off the landing |
| Drop from above | climbs out of reach 2 s, drops | shadow circle 12 follows, locks 0.6 before | 2.0 / 0.25 / 1.8 | run, then D |
| Backward spring | 24 back, leaves web patch | circle 10 where she was | 0.45 / 0.4 / 0.8 | do not chase in |
| Leg fan | turns 120 while raking | sector radius 20, 150 degrees | 0.8 / 0.5 / 1.3 | J or D through |
| Abdomen slam (rework of roll) | hops 14 sideways | circle 11 | 1.0 / 0.3 / 1.6 | D out |
| Silk reel | drags the player, then rushes 12 | strip 45 x 2 | 0.95 + 0.3 | cut or D |

Keep dust, eggs and shriek, but fire them while stepping.

### Dust Heir (winged insect duellist, checked: biped with wings and needles, not a scaled beast)
`DUST_HEIR.md` chose stillness then speed. The owner reads that as standing around. Keep stillness only as a 0.3 to 0.6 tell.
Waiting: hover-strafe at 8, short wing hops every 1 to 2 s.
| Move | Travel | Floor shape | Timing | Answer |
|---|---|---|---|---|
| Dash needle | 24 in 0.18, afterimage | strip 24 x 3 | 0.5 / 0.18 / 0.7 | P, D sideways |
| Zigzag | three dashes of 14 at 60 degrees | three strips, drawn in turn | 0.45, gaps 0.3 / 0.15 / 1.2 | D each, third delayed 0.6 |
| Air dive | rises 14, dives 30 | circle 6 | 0.8 / 0.25 / 1.4 | D late |
| Strafing run | flies a 35 arc dropping dust | chain of circles r 4 | 0.6 / 1.4 / 1.0 | cross behind |
| Wing gust backflip | 16 back | cone 14 push | 0.4 / 0.3 / 0.6 | J or B |
| Blink chain | 2 or 3 blinks of 14, one strike | cone at the last | 0.3 each / 0.1 / 1.3 | P the real one |

### Slagback (give it a run of 16 and a real gallop, transverse, heavy)
| Move | Travel | Floor shape | Timing | Answer |
|---|---|---|---|---|
| Bulldoze with drift | 44, ends in a sideways skid of 12 | strip lane 12, then tail cone | 1.0 / 1.4 / 1.8 | D, then J the tail |
| Belly flop leap | 24 in the air | circle 13 + ring 30 | 1.1 / 0.6 / 2.0 | J |
| Cannonball roll | rolls 40, bounces back 20 | lane 14, twice | 1.0 / 1.2 / 2.2 | D twice |
| Chomp chain | 6 + 6 + 10 | cones 14, re-aimed | 0.7, gaps 0.45 / 0.15 / 1.3 | P, P, D |
| Tail spin | 360 turn while sliding 8 | ring 4 to 16 | 0.9 / 0.5 / 1.5 | J |
| Rear and slam | 8 forward | three crack strips 30 x 3 | 1.1 / 0.2 / 1.6 | stand between |
| Spit while backing off | 12 back | lobbed circles r 4 | 0.9 | keep moving |

### Red Cradle (scored best; keep it slow to walk, violent to strike)
| Move | Travel | Floor shape | Timing | Answer |
|---|---|---|---|---|
| Stilt rush | 3 long strides, 30 | strip 30 x 8 | 1.0 / 1.0 / 1.4 | D sideways |
| Vault | plants both legs, swings the frame 22 over | circle 10 | 0.95 / 0.6 / 1.6 | D, or run under |
| Stab walk | 4 stabs, 6 per step | circles r 3 in a line | 0.7, gaps 0.4 / 0.1 / 1.4 | P, J |
| Cord flail | turns 360 | ring radius 18 | 1.1 / 0.6 / 1.5 | J |
| Pendulum rush (rework) | 16 while swinging twice | strip 16 x 10 | 0.95 / 0.9 / 1.5 | J, J |
| Cage drop | hops 14 and slams the ribs shut | circle 9 | 1.1 / 0.35 / 2.0 | D out |
| Root lines, double (rework) | stamps twice 8 apart | 6 strips, then 6 offset 30 degrees | 0.9 + 0.7 | move to gap twice |

### Thorn Golem (huge: long reach, slow windup, then everything falls)
Add hip travel to every clip first (rule 13). Walk 8 with visible bob and ground thuds, step turns.
| Move | Travel | Floor shape | Timing | Answer |
|---|---|---|---|---|
| Shoulder charge | 36 | lane 10 | 1.1 / 1.1 / 1.8 | D sideways |
| Stomp march | 3 stomps, 8 each | circles r 9 | 1.0, gaps 0.6 / 0.15 / 1.5 | J or D each |
| Leap slam | 30 | circle 14 + ring | 1.3 / 0.7 / 2.2 | J |
| Backhand combo | steps 6 + 6 | cones 18, left then right | 0.9, gap 0.5 / 0.2 / 1.4 | D, D |
| Grab and throw | lunges 14 | circle 6 | 0.8 / 0.3 / 1.6 | D only |
| Briar drag | fist in the ground, runs 24 | strip 24 x 6 rising behind | 1.0 / 1.0 / 1.4 | D across |

### Mire Slime (make Great ones 1.6 times bigger; move by hopping)
Walk is a hop: squash 0.2 s, air 0.3 s, splat, 6 studs. Body keeps wobbling 0.4 s after (runtime spring on scale).
| Move | Travel | Floor shape | Timing | Answer |
|---|---|---|---|---|
| Triple hop | 7 + 7 + 9 | circles r 4 | 0.6, gaps 0.25 and 0.45 / 0.3 / 1.0 | D, D |
| Stretch lash | body stretches 10, stays rooted | strip 10 x 3 | 0.7 / 0.12 / 0.9 | P, D |
| Puddle dive | sinks, slides 18, erupts | moving ripple, circle 5 | 0.6 + 1.0 / 0.2 / 1.2 | D when it stops |
| Split | two halves hop apart 8 | none | on heavy hit | |
| Merge slam | two leap into one | circle 8 | 1.3 / 0.4 / 1.8 | walk out |
| Spit, hopping back | 8 back | circle r 2 | 0.7 | D |

### Bristle and Redroot Boar (closest to right: keep the charge)
| Move | Travel | Floor shape | Timing | Answer |
|---|---|---|---|---|
| Charge with wall and skid | 46, skid 6, hop turn 0.4 | lane 6.4 | 1.0 / 0.9 / 0.7 | D sideways |
| Double charge (Redroot) | 46 + 30 | two lanes | 1.0, 0.45 / 0.9 and 0.6 / 1.6 | D twice |
| Curving rush | three steps bending 30 degrees | arc lane | 0.9 / 1.0 / 1.2 | D inward |
| Gore with hop in | 7 | cone 7 | 0.55 / 0.15 / 0.8 | P |
| Thrash, walking | 4 + 4 + 4 | cones 7.5 alternating | 0.75, gaps 0.4 / 0.12 / 1.2 | P, P, D |
| Hind kick | 0 | circle 5 behind | 0.45 / 0.1 / 0.7 | B, D |
| Shake off | 0 | circle 4 | after being hit 4 times | back away |

## 7. Do the rigs have to change?

| Creature | Joints (M) | Spine / neck / tail | Verdict |
|---|---|---|---|
| Ridge Wolf | 19 | 1 / 1 / 2 | **Yes.** Add a loin joint, second neck joint, 4 tail joints, shoulder blades. Best candidate for a skinned mesh |
| Antler King | 20 | 1 / 1 / 1 | **Yes.** Same additions. Skinned mesh for the hide, antlers stay rigid |
| Boars | 18 to 20 | 1 / 1 / 1 | No. A boar is stiff-backed |
| Silk Matron | 39 | thorax plus 4 abdomen | No. Enough joints; the fault is travel and turning |
| Dust Heir | 25 | waist only | No |
| Slagback | 28 | 1 / 1 / 4 | No |
| Red Cradle | 33 | 5 spine | No |
| Thorn Golem (new) | 18 | waist only | Not for now. Fix the hip tracks; later add clavicles and a chest joint |
| Mire Slime | 4 | none | **Yes** for a soft body: skinned blob with 8 to 12 bones, or at least a ring of skirt parts |

Do causes 1 to 5 first. They need no new model and they are most of the stiffness (O).

### Skinned meshes on Roblox today (S, official docs checked 2026-12-30)
- 20,000 triangles per mesh, at most 4 bone influences per vertex; bones frozen (scale 1, rotation 0), unweighted root at the origin. No bone count limit is published. The Antler King's 24k budget needs two meshes. [specifications](https://create.roblox.com/docs/art/modeling/specifications)
- Imported rigs become `Bone` instances; skinning changes looks only, not collision. [rigging](https://create.roblox.com/docs/art/modeling/rigging)
- `Bone.Transform` can be set by script and is not replicated, which suits our client-only drawing. [Bone](https://create.roblox.com/docs/reference/engine/classes/Bone)
- Moving skinned MeshParts in a model without a Humanoid can force cluster rebuilds; test the cost with a pack of wolves. [performance](https://create.roblox.com/docs/performance-optimization/improve)
- O: keep our clip format and feed the same joint turns to bones in `MobBody.place`. The export (armature and weights from Blender) and bone rest axes are the work to prove on one wolf first.

## 8. Order of work (O)
1. Waiting movement, turn speeds with turn clips, chase gait thresholds (data and a few lines of rules).
2. Runtime layer in `MobView` (rule 8) and momentum (rule 6). This lifts every creature at once.
3. Travel for existing attacks, then the new moves.
4. Wolf: rotary gallop and new joints or skinned mesh as the pilot. Film it from the side.
5. Golem hip tracks, slime hop, stag gallop.

## Sources
- Canine footfall and suspension: https://en.wikipedia.org/wiki/Canine_gait
- Rotary and transverse gallop definitions: https://arxiv.org/pdf/2503.13716
- Spine motion and gallop flights (cheetah model): https://www.nature.com/articles/s41598-021-88879-0
- Wolf travel speed (Mech 1994): https://pubs.usgs.gov/publication/5222641
- Wolf hunting and running speed: https://en.wikipedia.org/wiki/Hunting_behavior_of_gray_wolves
- Dog gaits across speeds (Maes 2008, abstract level only): https://hal.archives-ouvertes.fr/hal-00263951
- Turning in dogs (JEB 225, jeb244435, seen as a search summary): https://zendy.io/title/10.1242/jeb.244435
- Deer and other ruminant gaits: https://uwspace.uwaterloo.ca/handle/10012/14529
- Spider running: https://doi.org/10.1636/b10-45.1
- Tarantula gait (search summary): https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6766366
- Pack rules: https://phys.org/news/2011-10-wolf-strategy-simple.html
- Enemy attack anatomy: https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3
- Red Wolf: https://eldenring.wiki.fextralife.com/Red+Wolf+of+Radagon
- Cleric Beast: https://bloodborne.wiki.fextralife.com/Cleric+Beast
- Blazing Bull: https://sekiroshadowsdietwice.wiki.fextralife.com/Blazing+Bull
- Guardian Ape: https://sekiroshadowsdietwice.wiki.fextralife.com/Guardian+Ape
- Monster animation (Capcom): https://news.capcomusa.com/2023/04/07/animating-the-monsters-of-sunbreak/
- Hollow Knight attack choice: https://www.gamesradar.com/games/platformer/compared-to-hollow-knight-silksong-reworked-how-the-bosses-pick-their-attacks-and-suddenly-i-realize-why-i-got-crushed-so-often
