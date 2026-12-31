# Dual blades: measured reference motion and proposed move set (2026-12-31)

All frames are 60 fps. Strips: `art/out/work/night31/motion/dual_blades/`.

| Name here | Film | Frame numbers mean | Strips |
|---|---|---|---|
| AY | `ay1kzR9n5CA.mp4` (R6-like block body, fixed low front camera) | frame of the file (seconds = f/60) | `ay_over_*`, `ay30_*`, `ayA60_*`, `ayB60_*` |
| INF | `2bNTWL6jE6U.mp4` 2:28-2:53 Infernal Twinblades | frames since 2:28.000 | `inf_over_*`, `infA/B/C/R/S_*` |

## How it was measured, and what was not
- By eye on ffmpeg strips, plus a per frame count of bright effect pixels on AY for the effect onsets. `tools/motion` pose tracking was not run.
- **AY was read at 60 fps for frames 340-465 and 496-615**, every 2nd frame elsewhere. **INF only every 2nd or 3rd frame**: its counts are +/- 3 frames.
- Turn angles and tip angles are eye estimates, +/- 30 degrees. Depth travel is **not verified** on any move (front camera). Sound is not verified.
- On a block body hips and shoulders are one part, so one turn figure is given. INF's hip against shoulder twist is **not verified** (figure about 180 px tall).
- No target is hit in either film, so there is no hit stop. "Hold" below means a posed stillness, not a freeze on contact.
- Directions are the fighter's own right and left. In AY the **right hand holds the broad ornate blade, the left hand the slim blade**.
- Clock angles are as the fighter sees the arc in front: 12 overhead, 3 right, 6 ground, 9 left.

## AY: what is in the film
| Frames | Content |
|---|---|
| 0-244 | Weapon display, no motion to use |
| 246-343 | Run loop (read as a run from the leg cycle) |
| 344-495 | **Combo A, four hits ending in a cross** (the one asked for) |
| 496-661 | **Combo B, a second four hit string**: flat spins, ends in a huge cross |
| 662-935 | Both repeated from a far camera (A contacts at 733, 760, 797/804, 833) |
| 936-1213 | A repeated close (contacts near 952, 1004, 1074/1093, 1150), confirms A |

### Run loop (246-343)
Period about 42 frames for two strides. Knees come up high, torso pitched forward about 25 degrees. The arms make a loose figure eight: at one
beat both blades stand up and out wide (246, 290, 330), half a cycle later they cross low behind and across the body (266, 310). The blades never just trail.

### Combo A
Contacts at **355, 381, 425, 454**: gaps **26, 44, 29**. Combo B repeats the rhythm (508, 534, 578, 607: gaps 26, 44, 29).
So the rhythm is quick, quick, wait, BIG, quick: hit 3 is the slow one.

| | A1 open cut | A2 double sweep | A3 spin and drop | A4 cross |
|---|---|---|---|---|
| Video | 5.70-6.30 | 6.27-6.57 | 6.57-7.45 | 7.45-8.30 |
| Wind-up | 342-353 (**12f**), coiled from 349 | 375-379 (**5f**) | 396-414 (**19f**) turn away, arms cross | 446-452 (**7f**) deeper crouch |
| Strike | 354-357 (**4f**), contact 355 | 380-382 (**3f**), contact 381 | ring 415-424 (**10f**), down cut 425-427, contact 425 | 453-456 (**4f**), cuts at 454 and 456 |
| Overshoot, settle | 358-367 (10f) | 383-389 (7f) | 427-428 (2f, lands dead) | 457-464 (8f) |
| Hold | 368-374 (**7f**) | 390-395 (**6f**) | 428-445 (**18f**, perfectly still) | 465-477 (**13f**) |
| Recovery / link | into A2 wind 375, contact to contact 26f | into A3 wind 396 | into A4 wind 446 | 478-495 (**18f**) back up to guard |
| Effect on screen | one thin high crescent 355-364 (10f) | two parallel crescents 381-390 (10f) | ground ring 415-423, then a huge crescent 425-434 | crescent 454, second line 456, X stands until about 465 (12f) |

Tip paths:
- **A1**: wind-up takes both blades to one side at head height, hilts crossing the face, tips flat (349-352). Then the arms burst open
  (354: right arm straight out to 3 o'clock, left blade vertical) and the right blade whips across the front from about 2 o'clock to 8 o'clock,
  ending point up before the chest (358), then slides back out low right (364-374) which is already half of A2's wind-up.
- **A2**: from low right both blades sweep together up and across, right to left, about 4 to 10 o'clock, tips stay parallel.
  Ends with both arms thrown high and open, one blade vertical behind the shoulder (390-395).
- **A3**: blades drop and spread down and out behind (408-414, a wide V). Full 360 turn: the right blade drags a flat circle at shin height
  (415-424), then comes over the top and down, about 12 to 4 o'clock (425). Lands with right blade low outside the right leg, left arm
  across the belly with its blade pointing out flat to the left.
- **A4**: both blades burst from that low pose to high and outside, then cross through each other: one line 11 to 5, the other 1 to 7.
  Arms finish crossed then carried through, body turned fully away from the camera.

Body:
| | Turn | Legs and travel | Line of action at the key pose |
|---|---|---|---|
| A1 | coil about 90 to the right, unwind about 150 | short step in, weight drops onto the front leg at 356-358 | wind: a tight C, elbows in. Contact: chest open, one long diagonal from left foot to right hand |
| A2 | about 90 | push off and a small hop (381-383), lands wide | a rising S, chest lifted, both arms above the shoulders |
| A3 | a full 360 | knee up through the spin, feet cross, lands in a low split with the back leg long | spin: a vertical corkscrew, compact. Land: head, spine and back leg in one forward-leaning line |
| A4 | about 180 | back leg kicks out wider (448-458), ends in a square wide stance | a big X: arms and legs both opened on diagonals, matching the effect |

### Combo B (worth using for jump, skills and heavy)
| Hit | Wind-up | Strike, contact | Hold | Shape |
|---|---|---|---|---|
| B1 | 496-507 (12f), arms spread flat then up | 508 (2f) | 510-523, a slow drift while the pose holds | flat ring at head height, one leg lifted, body about 180 |
| B2 | 524-533 (10f), right blade drops and passes behind | 534-535 (2f) | 544-549 (6f) | two stacked flat rings, a full turn |
| B3 | 550-566 (17f), arms wrap, deep crouch, still 561-566 | ring 568, rising cut 578 (about 10f of spin) | 580-596 (17f) | ground ring, then one thin rising diagonal 7 to 2 o'clock |
| B4 | 597-606 (10f), one knee lifts high | 607-610 (4f), contact 607 then 609 | 620-660 (**about 40f**) | the biggest X of the film, far larger than the body; ends in a low lunge, both blades levelled forward at chest height |

### What gives AY its feel
- **3 or 4 frames of strike between 6 to 19 frames of wind-up**. No in-betweens you can count: the blade is here, then there.
- **Dead holds after the cut** (6, 7, 18, 13 frames; 40 at the end of B). The eye reads the hit during the hold.
- Big poses on diagonals. Every wind-up closes the body (arms across face or chest), every contact opens it.
- Effect timing: the crescent appears **whole, on the contact frame, not before**, white-gold core with deep red edge, 2 to 4 body heights
  across (much larger than the blade reaches), thins from the tail and is gone in 10 to 12 frames, with a few small slivers lasting about
  10 frames more. The blades burn all the time; the arcs exist only on a cut. No shake or impact frame is visible (nothing is hit).

## INF: moves worth using (WWM, 2x or 3x frame steps)
Both hands hold a long curved blade, a spare is strapped across the back.

| Move | Frames (time) | Wind / strike / hold / link | Tip path, body, travel | Feel |
|---|---|---|---|---|
| I1 kneeling double chop | 194-222 (2:31.2-31.7) | 194-210 (16f, blades go overhead, hips sink back) / 210-212 (2-3f) / 212-219 (8f) / link 224 | both from 12 o'clock, behind the head, straight down and past the hips; long step, back knee to the ground | **heavy**: slow raise, instant drop, whole body falls with it |
| I2 wing lunge | 224-238 (31.7-32.0) | 224-228 (5f gather, arms crossed) / 228-231 (3f) / 232-237 (6f) | arms fly apart to 3 and 9 o'clock in a very wide side lunge | elegant: longest line in the set |
| I3 low crescent | 238-249 (32.0-32.1) | 2f / 3f / 4f | flat cut while kneeling, about 3 to 9 | link filler |
| I4 hopping overhead | 250-284 (32.2-32.7) | 250-262 (12f, one knee up, one blade high behind) / 262-266 (4f) / lands 266-272, second crescent 272-277 / 278-283 | blade comes from behind the head forward and down; a hop of about a body length, lands in a deep lunge | heavy: the rise sells the fall |
| I5 twin thrust | 284-297 (32.7-33.0) | 284-288 (5f) / 289-293 (4f) / about 60f held low (33.0-34.0) | both points shot straight forward, torso almost flat, deepest lunge | fast, then a long proud hold |
| Dash cut | 446-498 (35.4-36.3); again 1139-1185 | 446-450 (5f leap back) / 450-480 (about **30f** flight) / 480-486 (6f skid) / settle 486-498 | body flies flat like a thrown spear, blades leading, about **5 body heights**, lost in distortion and a dark red smoke trail | speed: the body vanishes, only the trail stays |
| Vault flip with thrown blade | 568-634 (37.5-38.6); again 1235-1260 | 568-573 (6f step) / 574-596 (**22f** full forward flip, inverted 582-586, leg whips out 588-592) / land 596-610 / 612-624 point / 626 flash | one blade leaves the hand and flies on its own, returns to the pointed arm with a white flash | elegant: open legs in the air, still landing |
| Blood rise (buff) | 976-1003 (44.3-44.7) | 976-984 kneel to arched back, burst at 983-985, held to 1000 (15f) | chest to the sky, blades down behind; the whole scene turns red | weight from stillness |
| Red spin and crescent throw | 1003-1057 (44.7-45.6) | spin 1003-1012 (10f) / gather 1015-1027 / hop 1027-1039 (12f) / throw 1042-1046, held to 1054 | a turning slash, then a thrust that sends a red crescent ahead | |
| Final ground cut | about 1300-1420 (2:49.6-2:51.7) | arrives already cut, then holds **about 100f** | one knee down, one arm stretched out behind at shoulder height, blade low | the signature still pose |

Wind-up of the final ground cut is **not verified** (only read at 6 fps).

## Proposed move set (original, built on the above, exaggerated)
Frames at 60 fps. "Contact" is the frame from the clip start where `hit` sits; "cancel" opens the next input. R is the right blade, L the left.
Keep AY's shape: strike in 2 to 4 frames, key the hold, spawn the crescent on the contact frame, fade 10 to 12f. Crescent radius 2 to 2.5x blade reach, tight glow.
Basic hits use the plain or elemental trail of the weapon itself; abilities are always elemental (shared weapon, so take the element the game gives the player; the arc colour is not fixed to red).

### Combo (five hits)
| Hit (kit name) | Wind | Contact | Hold | Cancel | Length | Body and path |
|---|---|---|---|---|---|---|
| m1_1 Left Cut | 7 | 9 | 6 | 18 | 34 | coil 90 left, L whips 10 to 4 while R trails back; front knee drops one stud. Ends with R already cocked low |
| m1_2 Right Cut | 5 | 7 | 6 | 16 | 32 | R rips 4 to 10 with L parallel above it (A2's twin lines), hop-step 1.5 studs, chest lifts |
| m1_3 Wheel | 12 | 15 (ring), 19 | 8 | 28 | 46 | full 360 in 10f, knee up: low ring then over the top, both blades; lands dead in the low split |
| m1_4 Twin Bite | 9 | 11 and 17 | 6 | 26 | 44 | I1 then I5: overhead double chop to one knee (11), both points stab out with the torso nearly flat (17), 2 studs forward |
| m1_5 Cross Guard Breaker | 18 | 22 | 18 | 46 | 70 | spring up, both blades wrapped round the body so far they point backward, one knee high; 3f burst, the biggest X (two arcs 2f apart), 4 studs forward, land wide with arms fully thrown open, back to the enemy, then a dead hold |

Running attack (**Comet Cross**): 0-6 drop to a skimming lean from the run loop; 6-20 flat flight 8 studs, blades spread behind like wings, afterimages;
20-28 one barrel roll (two ring arcs); contact 29 with an X opening forward; 30-44 skid on one knee, hold; length 58, cancel 40.

### Air (the spin is back)
| Move | Frames | Detail |
|---|---|---|
| air1 **Crosswind** (jump1) | tuck 0-6; spin 6-24; contacts 11 and 21; hang 24-32; length 38 | two full turns (720) on a tilted axis, about 25 degrees, both arms straight out, R high and L low so the blades draw two offset rings; knees tucked on turn one, legs scissor open on turn two; small upward bob at each contact |
| air2 **Twin Fall** (jump2) | gather 0-10 rising, back arched, blades overhead crossed; front somersault 10-30 (INF flip, 20f); dive 30-36; contact 38 on the ground; hold 38-58; length 68 | the somersault draws a vertical wheel with both blades, then both drive down; lands on one knee, blades thrown out to 4 and 8 o'clock, ground ring and X scar |

The existing `daggers_air1/2` swing parts should be replaced by new clips for this weapon.

### Abilities (keep the kit names and jobs; hit times close to the borrowed marks)
| Key | Composition | Frames |
|---|---|---|
| Q **Passing Star** | sink with blades crossed behind the hip (A4 crouch); vanish into a flat flight through the foe leaving one straight light line; reappear behind on one knee, back turned, arm stretched out (INF final pose); the wounds open as a star of 4 short arcs | gather 0-12, gone 12-22, contact 17, land pose 22-42 (still), delayed burst 42, length 74, cancel 50 |
| E **Flying Edges** | fan 1: B2's flat double turn, contact throws 3 flying crescents. Fan 2: hop, both blades overhead, X chop that launches one big X down the lane | turn 0-12, contact 13, hop 22-32, contact 36, hold to 52, length 72, cancel 54 |
| R **Ring of Steel** | B3 then A3: deep wrap and 17f stillness cut to 10f; 720 turn low to high, blades out at full reach, ground ring then head-high ring, stop dead in a wide stance with a flash as the stun lands | wind 0-10, spin 10-26, contact 14 and 24, hold 26-44, length 58 |
| C **Starburst** | 6 cuts inside 36 frames, each 3f strike and 3f key, alternating sides while circling the target spot (A1, A2, B1 mirrored); then both blades rip upward from 6 to 12 o'clock and the body leaves the ground, corkscrewing 360 | cuts at 8, 14, 20, 26, 32, 38; launch contact 48; air hang 48-62; land 70; length 84, cancel 62 |
| X **Sixteen Stars** | opening: INF blood rise (arched back, blades flare, 20f still). Burst 1: dash in, A1 and A2 at double speed. Burst 2: two corkscrew turns. Burst 3: throw both blades up, vault flip after them, catch in the air (flash). Burst 4: falling X into the ground, the slam; the sixteen arcs hang and close at once on the last hold | rise 0-40 (hits begin), burst contacts 70, 91, 106, 138; catch 120; slam contact 138; hold 138-175; length 196, cancel 160 |

X's four contacts sit on the borrowed marks (70, 91, 106, 138 frames = 1.167, 1.517, 1.767, 2.3 s).

## Traps to avoid
- Do not ease evenly into each pose: the strike must jump.
- Do not shorten the holds after m1_3, m1_5 and Q: they are where the weight is.
- Do not let both blades always move as one. AY mostly leads with one and counter-poses with the other; parallel pairs are saved for A2 and the crosses.
- Do not put the crescent ahead of the blade or leave it longer than 12 frames.
