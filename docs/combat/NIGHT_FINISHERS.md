# Night finishers 2026-12-31: research, faults, new designs

Research and design only, no code changed. No blood: sparks, chips, dust, wind, the race's material.

## Footage
Cuts in `art/out/work/night31/finishers/cuts/`, frame sheets in `../sheets/` (`*_30_*` = 30 fps, tile number = frame). Our strips in `../ours/`.

| Cut | Source (YouTube id, start) | What |
|---|---|---|
| er_straightsword | cqpOTLS_Yjw, 0:43.6 | Elden Ring riposte, straight sword |
| er_spear | cqpOTLS_Yjw, 2:45 | Elden Ring riposte, spear |
| nr_greatsword | ZS8MJs98cxY, 2:19 | Nightreign critical, greatsword |
| nr_greathammer | ZS8MJs98cxY, 3:20 | Nightreign critical, great axe (hammer class) |
| sek_genichiro | -FTy_AEd3bw, 2:36 | Sekiro deathblow, person boss |
| sek_ape | -FTy_AEd3bw, 5:10 | Sekiro deathblow, giant ape |
| lop_parademaster | f_r8f3DZiWY, 1:56 | Lies of P fatal attack, big boss |
| wwm_spear | i7VzycQ3Fls, 0:18 | Where Winds Meet execution, spear |
| wwm_katana | i7VzycQ3Fls, 0:06 | same, long sabre |
| wwm_umbrella | i7VzycQ3Fls, 0:30.6 | same, umbrella on a big enemy |
| wwm_fan_execute | oQnob4YW6EU, 0:17 | execution, fan |
| wwm_dual_execute | oQnob4YW6EU, 0:25 | execution, dual blades |

## Measured (frames at 30 fps, read by eye from tiles, about 2 frames either way)

| Cut | Approach / wind | Drive in | Held (creeping) | Out | After |
|---|---|---|---|---|---|
| er_straightsword | step 0-8 | 9-12 (4) | 13-27 (15) | 28-31 (4) | victim reels 32-52 |
| er_spear | draw back 66-78 (12) | 79-82 (4) | 83-96 pushes on, 97-112 still (30) | 113-120 (8) | victim drifts off |
| nr_greatsword | low wait 16-31, wind 32-42 | 43-47 (5) | 48-70 (23) | 71-80 (10) | rewind 81-90, second blow 91-95 (5), follow-through 1 s |
| nr_greathammer | lift 8-20 (13) | 21-24 (4) | 25-34 press (10) | 35-43 lever up (9) | swing clear 44-47, stand 48-63 |
| sek_genichiro | dive and seize 0-16, raise 17-19 | 20-23 (4) | 24-46 (23) | 47-50 (4) | camera whip 51-56, apart 57-63 |
| lop_parademaster | walk in 0-23, charge 24-68 (45) | 69-72 | 73-105, twisting from 84 (33) | ring flash 106-107, burst 108 | boss thrown upright 109-116, player slides back |
| wwm_spear | leap in 8-13, level 14-19, coil 20-25 | 26-27 (2) | 28-45 low crouch (18) | - | rise |
| wwm_umbrella | opens and spins 13-22, shuts 23-25 | 26 | 29-47 drilling (19) | blast 48-49 (2) | boss folds 50-58 |
| wwm_fan_execute | step in 64-67 | 68 (flash) | 69-78 victim carried away | - | flourish held 79-100 (22) |
| wwm_dual_execute | leap and spin 9-33 | 34-36 cut on landing | 37-54 kneel held (18) | - | victim down |
| wwm_katana | close camera from 85 | 85 | 86-99 (14) | draw 100-105, slash out 106 | walk off, victim drops late |

sek_ape, read at 5 fps only (seconds): boss down and still about 1 s, climb 0.6, camera cuts close, plunge 0.4, twist held 1.6, burst 0.4,
second dig and drag 2.4, flip off 0.6, land 0.8, boss rises. About 6 s: too long for us.

## The anatomy, as frames to build (60 fps)

| Beat | Frames | Rule |
|---|---|---|
| Approach | 0-12 | One committed step or slide onto the mark. Camera eases in. Victim already broken: head down, open chest |
| Plant | 12-20 | Front foot stamps, hips drop, weapon goes to the far end of its path. Torso turned 60 to 90 degrees away. Dust ring at the foot |
| Coil | 20-34 | Still creeping back, never static. Victim lifts the head and sees it (the anticipation on his side) |
| Drive | 4-8 frames | The whole body goes: hips first, then arm, weapon last. 1 to 2 studs of travel. No in-between near the target |
| Freeze | 6-8 | Both bodies stop on the contact pose, weapon plus or minus 0.05 stud shudder. Impact frame, shove, loud sound |
| Sink | 20-30 | Slow push 0.3 stud deeper. Victim folds over the weapon, arms rise late. This is weight, not a pause |
| Twist | 8-12 | Wrists and hips turn 60 to 90 degrees, a second small jolt in the victim, second spark burst, second sound |
| Rip out | 4-8 | The fastest motion in the clip, along a different line from the way in. Camera whips with it |
| Victim | 30-50 | Parry version: jerks upright, three heavy steps back or drops to a hand, gets up. Killing: hang (6-10 frames, nothing moves but cloth), knees, then fall with one bounce |
| Recover | 30-45 | Player holds the follow-through 0.5 s (the pose people screenshot), then a flick and a stow |

Lengths: after three parries 2.0 to 2.4 s (120 to 144 frames). Killing 2.6 to 3.2 s (156 to 192).
Camera: behind and to the side from low for the coil; cut or snap 30% closer on contact; whip with the rip; pull back and rise for the fall. Never more than one cut each way.
Elden Ring keeps the gameplay camera and sells it with pose, hold and sound; Sekiro and Where Winds Meet add one close cut.

## Why ours look scuffed
Seen on `ours/cindren_boss(.jpg, _game.jpg)`, `umbral_boss.jpg`, `forgekin_boss.jpg`, `cindren_giant.jpg` (finish6 box renders, every 5th frame of 60) and
`finish6.py --check`. Not seen in the running game.

1. **The hold is a still picture.** Cindren boss f50-80: the tiles are the same. Weapon tip moves 0.0 to 0.2 studs a frame for 34 frames. No push, twist or victim answer you can see.
2. **No plant and no coil.** Cindren floats slowly up to the drop (tip under 0.3 a frame for f0-42) with no crouch or take-off. Nothing loads, so the strike comes from nowhere.
3. **The wound is hidden.** The attacker sinks into the enemy's blocks: Cindren boss f45-80, golem f45-75 (nearly all of him gone, side view), Umbral boss f40-75 is one knot of blocks with no blade to see.
4. **No rip out.** Way out peaks at 2.8 studs a frame against 9.9 in (Cindren); it reads as lifting the sword off.
5. **The victim barely acts.** Witch holds the same kneel f0-35, leans, and ends in the kneel. No flinch ripple, no hang, no collapse.
6. **Forgekin does not hit.** f30-70 he stands leaning the hammer at her; no raised head, no blow in the strip. It reads as poking.
7. **Numbers that are wrong now:** Umbral 0.55 in the floor at f10, legs 0.46 off, root 3.8 to a side; Cindren left arm 0.51 too short, feet 0.57 off the skirt.
8. **One idea for everyone:** walk, stick, wait, pull out. Weapon weight does not change the story.
9. The blade is fixed "through the chest" by the rule, so the drive has no travel of its own on big enemies and the point never visibly enters.

## Sizes
- **P** person sized boss (under 6.6 studs): feet on the ground, face to face. Needs its own class: `Finisher.class` has only `boss` under 12.
- **B** big boss (6.6 to 12): boss on a knee or hands; step on thigh or forearm to reach chest or neck.
- **G** giant (12 and up): knocked down by the third hand parry, hand flat on the floor. Every G starts by running up that arm (0.4 s, camera side on) and strikes head or chest, then comes off with a flip.
  Keep the whole body outside the boxes: stand ON top surfaces, strike from above or in front.

## Designs
Each line: after three parries (boss lives, 12%) // killing. All end with the hands back in the race's guard.

### Greatsword, heavy, two hands: "Anvil and Lever"
- P: drags the tip round behind, stamps, rising thrust through the middle that lifts the boss to his toes; turns the flat and kicks him off it // same lift, hoists him overhead, one full half-circle and slams him down off the blade into a crater.
- B: baseball swing into the knee so the head comes down, thrust up under the breastplate, shoulder under the grip and lever // leap, plunge through the collar, ride the boss down as it topples forward, drag the sword out backwards in one long arc.
- G: run up the arm dragging sparks, two-hand plunge into the brow, saw it back once, spring off // plunge to the hilt, hang on the grip and fall down the face with the sword carving a light seam, land, shoulder the sword as the head drops.

### Greatsword, light, one hand: "Courtesy Cut"
- P: free hand grabs the collar, short draw back past the hip, straight run through, pulls him close face to face, shoves away with the palm // run through, let go, walk past, reach back without looking, draw it out spinning; he folds behind.
- B: slash behind the knee, hop off the thigh, one-hand downward stab by the neck, backflip off with it // two crossing cuts up the front in a rising spin, stab at the top, drop with the blade trailing a line down the trunk.
- G: cartwheel cuts up the arm (three), stab between the eyes, back-step off // same, then throw the sword up, catch it point down falling, drive it in with both feet on the pommel guard.

### Dual blades: "Starfall Sixteen"
- P: both blades in as an X under the ribs, freeze, tear them apart sideways, spin and heel kick // eight cuts in 0.9 s circling him (each a key pose, 3 frames between), stop behind back to back, flick both, the eight lines burst at once.
- B: two spinning leaps up the front (helicopter, as wwm_dual), cross stab at chest, push off with both feet // spiral all the way up, cross stab at the neck, fall ripping both down the back, kneel landing held.
- G: sprint up the arm with blades dragging on both sides, double plunge at the temple // run round the neck in a full ring of sparks, both blades into the brow, open them like doors and drop through the flash.

### Spear: "Moon Pole"
- P: spins it overhead once, plants low, lunge with rear hand sliding to the butt (longest reach in the game), heaves him up and tosses him over the shoulder // lunge, run him backwards 6 studs, plant the butt in the ground, vault over the shaft and kick the point home.
- B: sweep the supporting knee, pole vault up, thrust down into the chest, hang and swing off // vault high, throw the spear down through the chest, land, catch the butt, rip it out with a full body turn.
- G: run the arm, vault off the shaft, thrust into the eye line, somersault back // hurl the spear into the brow from the air, fall, land on its butt and ride it down the face as it cuts.

### Umbrella: "Closing Rain"
- P: parasol opens in his face and spins (hides the player), snaps shut, the tip is already through; twist opens it a notch and blows him off // opens, hooks his neck with the handle, flips over him floating under the canopy, closes and drops point first.
- B: umbrella spinning as a buzz shield up the thigh, shut and drill into the chest, open inside the burst and glide back // throw it open and spinning to saw up the front, jump, catch it closed at the top, plunge, open: petals of the race's material fly, float down.
- G: opens it and rides the updraft past the face, shuts, falls like a nail into the brow // same, then stands on the head, opens it calmly over her shoulder while everything bursts under it, steps off and floats.

### Fan: "Last Verse"
- P: taps his chin up with the shut fan, pivots behind, thrust to the back of the heart, snaps it open: the burst lifts him // three-step dance round him, a cut at each, stops with back turned, snaps fan shut: all three fire, he drops.
- B: fan flicks open under the jaw, heel up the thigh, sweeping uppercut cut to chin, land in a bow // throws the open fan circling the neck like a saw, dances below, catches it, shuts it, the boss collapses on the click.
- G: walk up the arm as on a stage, one huge two-arm sweep that snaps the head back // calligraphy: three strokes across the brow that stay glowing, jumps off, closes fan on landing, the strokes detonate.

### Katana, one hand: "Still Water"
- P: sheathed, hand on grip, coil; one draw cut past him (2 frames), freeze back to back, slow resheath, the click knocks him down to one knee // draw cut, turn, reverse grip stab back under his ribs, hold, draw out, chiburi flick, sheath; on the click he falls.
- B: draw cut across the knee, run up, thrust to the hilt at the neck, palm on the pommel to drive, pull as she somersaults off // vanishing step through it three times (three lines of light), lands sheathing, the three open in order 0.15 s apart, then it falls.
- G: run up the arm in a low sprint, one long draw cut across both eyes // jump above the head, one vertical cut all the way down the face while falling, land, sheathe with the back to it, the seam opens top to bottom.

### War hammer, two hands only: "Bell Toll"
- P: full 360 wind, golf swing under the chin lifts him, second overhead smash drives him into the floor, hammer rests on his chest, lever it off // golf swing, launch him, leap after, both hands, smash him down from the top of the arc; crater, ring, stand with a boot on the head of the hammer.
- B: smash the knee sideways, head comes down, huge overhead onto the skull, drag the head off // knee, chest, then a somersaulting overhead onto the crown: the boss goes face first, one bounce.
- G: run up the arm with hammer trailing, spin twice, strike the temple so the whole head swings away // drives a glowing wedge into the brow with a short blow, steps back, full spin, hits the wedge; crack travels, everything falls.

### Sword and shield: "Gatebreaker"
- P: shield rim up into the jaw, step, sword in under the shield line, shield punches the pommel to drive it, kick out // bash, shield lifts him off balance, run through, spin him round on the blade, throw him off with the shield.
- B: shield charge into the knee, step up on it, stab down past the collar, stamp the shield onto the guard // shield wedged under chin to hold the head, three stabs getting slower, the last with both hands and the shield as hammer.
- G: shield surf down then up the arm, rim strike between the eyes, stab // plant sword in the brow, leap, come down shield first on the pommel like a pile driver.

### Rapier: "Needle Constellation"
- P: salute (8 frames), lunge longer than a body, freeze, flick the wrist, step back with a second lunge through the same point // five thrusts in 0.4 s drawing a star, flourish, turn away, snap the blade down, the five points burst.
- B: lunge at the knee, spring, lunge upward into the chest from below, backflip // fleche straight up the front and through, appears behind above, lands on one knee, a single line of light then the burst.
- G: skip up the arm on the toes, lunge through the eye line // a ring of thrusts in the air round the head (afterimages), final lunge through the centre from 10 studs out.

### Scythe, two hands: "Harvest Moon" (stretch exaggerated: rear arm and weapon fully out, torso laid flat)
- P: blade hooks behind him, player sinks almost to the floor, yanks him through forward and off his feet, turns, butt of the haft into the chest // hook, swing him a full circle round the player, plant, reap the other way; he spins and falls in two beats.
- B: hook the neck from the ground, run up the haft pulling, stand on the shoulders, drag the blade round // vault on the planted haft, hook over the far shoulder, drop behind with the whole weight: the boss is pulled over backwards.
- G: run up the arm, hook under the chin, swing round the head on it like a pendulum // hook the brow, fall down the face dragging the blade, stop at the chin, one last heave that brings the whole head to the floor.

### Claws: "Pounce"
- P: slide between the legs, both claws up the back, hang, rake down and kick off // leap to the shoulders, legs round the neck, backflip throw, land astride, one drive with both.
- B: climb in three claw holds (each a jolt), double rake across the chest, spring off // climb, blur of alternating rakes (six), both in, rip apart, ride it down.
- G: all fours up the arm, double rake across the face // spin down from above like a drill into the brow, burrow, burst out backwards.

### Plain blade: "Honest End"
- P: knee stamp, two-hand grip, straight thrust, shoulder in, foot on him to draw it // thrust, twist, draw, spin, level cut; he falls.
- B: step on the thigh, two-hand stab down, hop off // climb, stab, hang on the grip and slide down the front.
- G: run the arm, two-hand stab at the brow, pull, flip off // same, then a second stab with the whole fall behind it.

## Build notes
- New: the parry version and the killing version are two clips. `report()` in `finish6.py` and FINISHERS.md cap length at 156 frames and hold at 27-36, and want cut within 7 of hold:
  raise for the killing clips and allow two or more `blows` with a second drive. Meet stays 12 or less.
- Nine clips already nearly fill 200000 characters a race; two versions and a third size need a file per weapon and per version.
- R6 has no elbows or knees: sell the coil with torso turn (60 to 90), hip drop, root travel and weapon slide, not limb bend.
- Do one first and film it: heavy greatsword, B, parry version. Judge it against `nr_greatsword` and `sek_genichiro` before the other 77.

## Not verified
- No Elden Ring base-game critical on a giant or big boss was found; big and giant timing comes from Sekiro, Lies of P and Where Winds Meet.
- No backstab was stepped through on its own. Nightreign cuts are labelled "crit/backstab" by the uploader.
- Where Winds Meet, sheets 2 and 3 of several cuts were not all read. Its executions there are mostly on ordinary enemies.
- Camera moves were read from the footage only where stated; Elden Ring videos use the player's own camera.
