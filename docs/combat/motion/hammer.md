# War hammer, two-handed: measured motion (Forgekin), 2026-12-31

All frame numbers are 60 fps. Strips and grip crops: `art/out/work/night31/motion/hammer/`.

## Sources and how far to trust them
| Source | What | Limits |
|---|---|---|
| E = `i-GoYqVXyag.mp4` (Elden Ring, 1080p60) | Two-handed only from about 0:23.5 to 0:47.5 | Read by eye from 30 and 60 fps strips. No target is hit, so **no real hit stop was seen**: "hold" is the still pose after contact. Camera moves. Left/right is uncertain under the armour |
| M = `/mnt/e/hammer mocap.mp4` ("2Handed_Hammer_Set", 640x360, 30 fps) | Named clips, fixed camera | Frames are +-2. Each window starts at a preview loop restart, not at the clip's frame 0. Contacts from hammer head pixel speed plus the strips |

- E 0:06-0:22.8 is **one-handed** (left arm free at 12.85 and 19.4, `igo_hands.jpg`). Not used. `motion/igo_overhead` made earlier (17.2-20.4) is from that part.
- M `attack_1H_around` and `attack_1H_around2` (3:21-3:48) are one-handed. Not used.
- No roll attack was found in either film. Around E 0:44.5-0:45.2 the camera swings during a crouch; a roll there is not verified.

## Grip and carry
- M guard: feet wider than the shoulders, knees bent, haft level across the hips, head out to **his right**. **Right hand up the haft (about a third to half way), left hand at the butt.** Both stay on through every move; the hands slide closer together near the butt for long swings.
- E two-handed: both hands on the lower third, haft slanted over the shoulder, head behind and high (25.2, 40.6). Idle: haft upright beside the head.
- M hammer length is about 1.0 body height, head about as big as the torso.
- M run and walk: haft resting on the right shoulder, head behind.

## E: two-handed moves
Frames count from the start of each block; video time = start + f/60.

| Move (video) | Wind-up | Strike | Hold after contact | Recovery and link | Head path |
|---|---|---|---|---|---|
| E1 overhead (28.6-29.8) | f14-36 = 22: drop to low behind (10), sit there (12) | f36-50 = 14, fast part 6. Contact 29.23 | 26 | drag out from f78; next contact +62 | upright at side, down and back to the floor, up behind, straight over the top to the floor in front: about 300 deg in the side plane |
| E2 overhead (29.8-31.0) | 20: pull from behind, head goes up and back | 8. Contact 30.27 | 30 | drag to the side 20; next contact +64 | floor behind, over the head, floor |
| E3 overhead (31.0-32.0) | carried on from E2's drag | about 8. Contact 31.33 | 24 | pull 20, chamber 12; next contact +70 | same vertical circle |
| E4 ground scrape uppercut (32.2-32.8) | 22: head dragged low, hands cross the body | 10. Contact 32.47 | none, rises to overhead | ends the string | head scrapes the floor (sparks), rises front to overhead, about 160 deg |
| Charged heavy (34.8-37.2) | about 55 held crouch, head on floor behind, then 16 rise | 18 (f22-40 from 35.6). Contact 36.27 | 45+ | long | floor behind, high, floor far in front: over 270 deg |
| Rising swing (37.2-38.6) | 12 crouch + 14 rise and twist | 10. Contact about 37.8 | stops dead, 40+ | longest of the set | floor, wide rising diagonal to shoulder height on the other side, about 180 deg of yaw |
| Running jump attack (41.4-43.4) | kneel 15, launch 15, sprint; take-off 42.35, apex about f16 after it, arms-wide coil f13-25 of the air time | 14. Contact 43.03 | hold, then stands | about 39 in the air | two-hand carry, out flat to one side in the air, whips over to the floor in front |
| Hop slam (45.4-47.0) | chamber low 20, take-off f22 | 15 airborne (f22-37). Contact 46.02 | 35 | pull out 12; next contact +66 (47.13) | low, straight up over the head, down |

Body in E: every slam ends with the chest folded over the front knee, hips at about half standing height, head below the hands. The wind-up lifts one foot; the strike lands it (one short step per hit, about half a body length). The back leg is straight at contact. The pose does not move at all for 25 to 45 frames. That stillness is most of the weight.

## M: two-handed clips
Video time is `start + f/60`. Strips: `mocap_<id>.jpg`. Turns and travel are judged by eye.

| Clip (start s) | Wind-up | Strike / contact f | Hold | Path, body, travel |
|---|---|---|---|---|
| attack01, overhead (92.9) | guard, coil to the right and low 34, swing up 20, held at the top about 30, small hop-step | f36-48, 12. Contact 46 | 84 | back and up, straight down in front. Big step in, deep lunge, back bent over. Recover about 100 |
| attack02, full spin (108.6) | turn away and coil low 36, held 36 | f72-96, 24. Fastest 90 | 32 wrapped on the left shoulder | waist-high circle, over 360 deg of hips and shoulders, one crossing step |
| attack03, leap slam (127.2) | low run-up with the head dragging and gather 54, take-off f366 of the clip window, hang about 55 | drop 16, contact 34-36 | about 140 | travels about 3 body heights; hammer hangs under him in the air, legs tucked |
| attack04, golf swing (146.6) | head low behind the left, about 34 | f14-44, 30. Contact 34 | 64 at the chest, then a second lift to vertical | low on one side, scoops the floor, ends high on the other; hips about 120 deg |
| attack05, lunge sweep (161.9) | lift 50, sink 28 | f30-38, contact 36 | 56 with head behind the neck | long low lunge (front shin vertical, back leg flat), flat sweep then up to the shoulder |
| attack06, scoop to back-slam (178.3) | flat feint 4, drag behind 24 | f44-70, fastest 68 | 32 | floor, up over the head, down behind the left side |
| attack07, jump smash (194.5) | crouch 10 (f128-138), rise 22 | fall 12, contact about f20 of the next loop | 40 | haft level over the head at the apex, knees tucked, about 50 in the air. **No spin** |
| combo01, spin chain (259.8) | lift over the shoulder 32 (f220-252), lunge 16 | contacts about 16, 48, 76, 108: **one revolution every 32** | 80 | head flat at hip to shoulder height, arms long, a step per turn, travels forward |
| combo02, sweep, uppercut, charged slam (278.9) | low kneeling sweep, then rise | uppercut f40-70; slam contact 146 | held overhead 80-136 (56), after slam 90 | the held overhead is the big "tell": feet wide, arms straight up, chest open |
| Combo03 (303.8), 4 hits | each 30 to 60 | contacts 18, 70, 170, 278 | 26, 58, 40, 50 | slam; rising spin; low dragging lunge with the head far behind and a spin; giant overhead. Links 52, 100, 108 |
| Combo04 (366.5), 4 hits | each 20 to 60 | contacts about 80, 136, 276, with over-the-back transfers at 200 | 24, 50, 50 | rising, slam, slam, behind-the-back pass into a spinning overhead |

Lengths of the linked pieces (f60): Combo03_1..4 = 248, 174, 144, 226. Combo04_1..4 = 208, 198, 162, 218.

## What makes it read heavy
1. The head leaves last. Hips and shoulders turn while the head is still on the floor or behind (M attack02, E heavy), so the haft lags 60 to 90 deg (by eye).
2. Long wind, very short strike (6 to 16 f), very long stop.
3. One circle per hit and no retracing: the next hit starts where the head landed, dragging it out (E1 to E4, Combo03).
4. Line of action: wind-up is a C from the back heel to the head of the hammer, arched back; contact is the reverse C, hips low, chest over the front knee, arms and haft one straight line.
5. Feet: wide at contact, one step per hit, back leg straight.
6. Spins stay elegant because the arms stay long, the head stays on one flat or tilted plane and the speed is even.

## Proposal (original, built on the numbers above, anime-exaggerated)
"Contact" is the frame from the start of the move. "Stop" is hit stop (kit `stop`, frames at 60). "Link" is the earliest frame the next hit may start. Both hands on the haft in every frame unless stated.

### Combo
| # | Name | Wind | Strike | Contact | Stop | Recovery | Link | Motion |
|---|---|---|---|---|---|---|---|---|
| 1 | Anvil | 22 | 7 | 29 | 8 | 30 | 44 | head drops behind and scrapes, goes over in one circle; back arched then folded, long front step (E1 + attack01) |
| 2 | Ricochet | 10 | 10 | 20 | 6 | 24 | 34 | the head bounces off the floor; he rides it, twists and scoops low to high across the body, rear foot drags (attack04) |
| 3 | Bellows | 10 | 22 | 32 | 7 | 22 | 44 | a full 360 at waist height off the momentum of 2, arms at full length, one crossing step (combo01, one rev = 32) |
| 4 | Ting, Tang | 12 / 14 | 8 / 8 | 20 and 42 | 5 / 9 | 24 | 58 | "Ting": floor scrape uppercut with sparks (E4). "Tang": no reset, hands slide to the butt and it comes straight down (E2) |
| 5 | Kicker | 40 | 8 | 54 (ignite at 30) | 12 | 44 | end | sink to one knee, spring, one and a half turns rising with the head trailing, the head's thruster fires at the top, vertical slam, hammer bounces once, he hauls it to the shoulder |

### Air (real spins)
- **air1 "Rivet Wheel"**: coil 10 (haft behind left hip, knees up), two flat revolutions of 360 each in 30 (hips lead, head lags 90 deg, legs tucked in the first, opened in the second), contact 24 and 40, recover 20. Total about 60.
- **air2 "Drop Forge"**: lift 14 (haft level overhead, attack07 apex), **two forward somersaults** 24 with the hammer as the rim, stretch out fully at the top for 6, plunge 8, contact 52, stop 12, landing crouch held 36. Total about 100.

### Running attack "Shoulder Charge Swing"
Hammer on the right shoulder. Hop off the left foot 12, arms-wide coil with one 360 yaw in the air 24, over the top 12, contact 48, stop 10, skid on the front foot 2 to 3 studs while the head drags, hold 30. (E running jump 41.4-43.4 plus the spin.)

### Abilities (ids, element spark and ideas kept from `forgekin.luau`)
| Key | Build | Frames |
|---|---|---|
| Q Anvil Drop | the free hand floor slap becomes a two-hand butt strike on the floor that launches him; tucked front flip; hang; slam, bounce, land the bounce on the shoulder (attack03) | spring 24, air 50 (flip 20, hang 12, drop 8), contact 74, hold 40 |
| E Spark Turret | toss the core, hit it into the floor with an overhead, then hook the head on the crank and wind it with two half turns of the hips | toss 14, contact 40, hold 14, crank 2 x 14 |
| R Magnet Core | wide stance, haft held upright overhead and turned like a switch (combo02 held overhead, 30), pull; flip the haft end for end; three spins gathering speed (32, 26, 20) and the last one throws everything out | contact 28 (pull), contact 140 (repel) |
| C Iron Plating | plant the hammer head down, then rip it up in a scoop so plates fly to him; end with two-hand chest bump of the haft | scoop 20, plates 24, clang 48, hold 24 |
| X Worldsplitter | 1: low dragging lunge and scoop-slam that drops two turrets (c3 hit 3). 2: hold the hammer straight up, the house-sized hammer forms on top of it, both hands shake under the weight, step, leap, one slow full somersault with it, contact, the longest freeze in the kit | contact 1 = 46; reach 60-100; leap 110; contact 2 = 150, stop 20, hold 60 |

For the current kit times (contact 0.37 to 0.87 s) combo hits 1 to 4 get quicker to contact; timing and damage need retuning by whoever owns the kit (not checked here).

## One thing to fix in our kit
`src/shared/Data/Kits/forgekin.luau` stance puts the left fist at the tool belt and rests on the hammer one-handed. Jiro's rule is two-handed only: the ready pose should be the M guard above.
