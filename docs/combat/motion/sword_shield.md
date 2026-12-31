# Sword and shield: measured reference and move proposal (Terran, earth)

Source: `E:\Roblox Games\anime-refs\2026-12-31\3jH3xcOfQGs.mp4`, 1920x1080, 60 fps, 5:31. An Elden Ring mod showcase, rear camera.
Strips: `art/out/work/night31/motion/sword_shield/`.

## How far to trust this
- Frame numbers were read by eye off strips (30 fps strips, 60 fps at contacts). Expect +-2 frames on starts and ends, +-1 on contacts.
- Angles are by eye from a moving rear camera: expect +-20 degrees. Travel was not measured.
- The demo mostly swings at air, so **hit stop could not be measured**. Every freeze number below is a proposal.
- Links between hits include the player's press delay: they are the longest the link can be, not the shortest.
- `tools/motion` was run on hits 1-2 (`tool_r1/`): no strike events found, long gaps from 0.75 to 1.5 s, turn curves jump 180. Only its
  strip and first hit were useful (it agrees: contact at 30.3 s + 53 frames).
- **Not in the video, as far as the sheets showed:** a plain jump attack, a sprint attack, a shield bash. The overviews skipped parts
  (from 3:08 to 4:10 only 2 s tiles), so this is not certain.

Angle words: azimuth from his facing, + = his right (90 = straight right, 180 = behind). Elevation + = up.
Sword is in the **right** hand, round shield on the **left** forearm, in every move. One hand on the sword throughout.

## Measured: light combo, 0:30.3 to 0:36.7 (`r1_1..4.jpg`, `r1_contacts.jpg`, `r1_keys.jpg`)
Frames count from 30.3 s.

| Hit | Wind-up | Strike | Contact | Follow / hold | Contact to next contact | Tip path |
|---|---|---|---|---|---|---|
| 1 overhead diagonal | 21-47 (26) | 47-53 (6) | 53 | 53-110, low | 84 | from low right (az 70, el -20) out to the side, up to overhead (az 120, el +80), down across to low left (az -45, el -30) |
| 2 flat backhand | 110-133 (23) | 133-139 (6) | 137 | 139-162 | 58 | drawn round to the left (az -100, el 0), flat at chest height to the right (az +100, el -15) |
| 3 high flat cut | 164-190 (26, holds about 14) | 190-196 (6) | 195 | 196-214 | 39 | blade laid flat above the head pointing back right (az 130, el +40), round and forward to the left |
| 4 hidden down cut | 214-231 (17) | 231-236 (5) | 234 | 236-276 (40) | 56 | hidden behind the turned body, comes out high right to low left (end az -70, el -25) |
| 5 charging rising cut | 270-287 (about 16) | 287-292 (5) | 290 | 292-342, sinks to a deep crouch | 60 | trails low behind scraping the ground (az 160, el -35), rips up to high right (az 45, el +55) |
| 6 low sweep | 340-346 (6) | 346-352 (6) | 350 | 352-366, recover to 382+ | - | flat and low, sweeps out to the right and stops extended (az 90, el -10) |

Body, per hit:
- **1.** Arm goes out sideways first, then up: a big round path, not a straight lift. Right leg picks up at about 44 and steps in with the
  cut. Shoulders open about 45 right, then drive to about 70 left. The shield counter-swings so far back that its face shows to the rear
  camera. Line of action at apex: rear heel to sword tip, one long bow. At contact: folded forward over the front leg.
- **2.** Wind-up is just hit 1's follow-through continued: the blade keeps travelling left, no reset. Shoulders unwind about 140 in 6 frames.
- **3.** Back to camera, front knee bent, rear leg long, sword like a roof over the head. Release throws him sideways in a long lunge.
- **4.** Turns the back to the target, shield covers, blade invisible until the last 3 frames. Longest hold of the string.
- **5.** Shield leads, sword drags. The hips drop, travel, then the legs straighten into the cut. Line: front foot through chest to tip, a rising diagonal.
- **6.** **Shield punches straight up overhead while the sword sweeps low**: the two arms make an X-to-I split, head to floor. Best pose in the video.

Hip turn follows the shoulders, roughly half as far (by eye, weak).

What makes it read well: the strike is always 5-6 frames after a 16-26 frame wind-up; each follow-through is the next wind-up; heights
alternate (high, chest, head, high to low, low to high, ankle); the shield always moves opposite the sword.

## Measured: charged heavy pair, 1:09.9 to 1:14.1 (`r2a_1..2.jpg`, `leapspin_1.jpg`)
Frames from 69.9 s.

**Heavy 1, stomp and chop.** 4-18 sword goes level, then vertical overhead while the front knee lifts high. 18-40 balanced on one leg (22).
40-44 foot slams, dust and light burst. 44-72 planted, sword high, still (28). 72-88 cocks further back. 90-96 chop, contact 95. 96-132 low
hold (36). Tip: straight up through 12 o'clock and down the centre line, about 140 degrees of arc. Weight comes from the one-legged balance,
the stomp before the blade moves, and nearly half a second of stillness.

**Heavy 2, leaping spin.** 132-168 sword drawn behind and low on the left, shield forward (36). 172-178 rising sweep off the floor, contact
about 175, which throws him into the air. **Airborne about 178-202 (24 frames)**: legs tucked and kicked to one side, body leaning back,
sword level at shoulder height then carried up over the head, body turning about one turn (read from the shield moving side; not certain).
Lands about 204, down cut 206-212 (contact 211) from high left to low right, then a deep two-footed crouch 216-250.

## Measured: defence, roll, skills
| Move | Time | Frames (from the time given) | Notes |
|---|---|---|---|
| Guard | from 5:15.0 (`guard_1.jpg`) | up 30-35 (6), held 36-60, down 60-66 (6) | shield snaps to the centre, knees sink, head tucks behind the rim, sword pulled back low right, ready |
| Roll into rising cut | from 5:21.0 (`roll_1.jpg`) | dip 28-34, low tuck 36-70, cut 70-76, contact 74, follow 78-94 | shield covers the back in the tuck, sword trails flat on the floor; comes out ripping upward, shield flung high behind. 46 frames from start to hit |
| Twirl ward (weapon art) | from 2:19.2 (`aow_1.jpg`) | raise 0-18, sword windmills overhead 18-132 (a turn every 24-30, estimate), vertical and burst 132-141 | shield stays in front the whole time, only the wrist and forearm work |
| Coil and spin (weapon art) | from 1:51.0 (`spinE_1.jpg`) | step 6-12, coil low 24-46, spin out 48-94 | long compression, then one release; effects hide the body |
| Buffed leap string | from 2:41.6 (`jumpA_1.jpg`) | wheel slash 0-16, hold 22-46, run in 46-56, rising cut 58-64, big cut 68-76 | effects heavy, body not reliable |

## Proposal for Terran (original, built on the mechanics above)
Kit kept: earth, a foot planted before every blow, sword and shield take turns, the ground does the rest. Names from
`src/shared/Data/Kits/terran.luau`. Six stiff blocks: no elbows or knees, so the "knee lift" is the whole leg swung forward-up, and crouches
are torso drop plus splayed legs. All frames at 60 fps: wind / strike / freeze / cancel after contact / total. Travel in studs.

### Combo
| # | Name | Frames | Choreography |
|---|---|---|---|
| 1 | Hew | 16 / 5 / 4 / 14 / 50 | Sword out to the side, then overhead (no straight lift). Lead leg lifts and STAMPS 3 frames before contact. Cut to low left, shoulders +60 to -75, shield flung back behind him. Step 2.5 |
| 2 | Gate (shield) | 12 / 4 / 5 / 14 / 48 | From Hew's twist the shield is already cocked: unwind into a flat rim hook at head height, right to left stops dead at centre with a half-step. Sword swings back and low as counter weight. Shoulders -75 to +50. Step 2 |
| 3 | Delve | 18 / 5 / 5 / 16 / 56 | Back half turned, blade hidden behind him (ref hit 4), tiny 6 frame stillness, then a long low lunge thrust: rear leg fully straight, shield arm swept straight back, tip at chest height. Travel 6. Ground furrow from the tip |
| 4 | Breach | 14 / 5 / 3, then 10 / 5 / 7 / 18 / 70 | a) sword drags the floor behind, rips up to high right, stones follow (ref hit 5). b) no reset: rolls over the head into a flat high cut to the left (ref hit 3). Travel 3 + 2 |
| 5 | Millstone | 24 / 6 / 10 / 22 / 80 | Sink, leap 3 studs high, full 360 turn with the sword level and far out (frames 8-22), shield punched to the sky at the top, land and drive the blade round at ankle height while the shield stays high (ref hit 6 split). Ring of stone. Dust, not glow |

Easing: wind-up eases out into a 4-6 frame near-still (never fully frozen, drift 2-3 degrees), strike is linear-fast, follow-through
overshoots 10-15 degrees and settles over 8 frames.

### Air
| Move | Frames | Choreography |
|---|---|---|
| air1 Scarp | 10 / 12 / 4 / 6 / 42, contacts 16 and 22 | Real spin: whole body yaws 360 in 12 frames (30 per frame), leaning back 20, legs tucked to one side (ref heavy 2), sword rigid at arm's length flat, shield tight to the chest, then shield flung open on the stop. Small float |
| air2 Rockfall | 14 / 16 / 9 / 20 / 75, contact 30 | 1-8 rises, curls, shield and sword crossed. 9-22 forward somersault, 360 in pitch, sword leading the wheel. 23-29 opens: sword overhead, shield thrust DOWN beneath the feet. 30 lands shield first, sword slams beside it, deep crouch held 16 frames. Stone ring |

### Running attack: Landslide (new, not in the kit yet)
8 dip, 18 low slide on the lead leg with the shield covering head and shoulder and the sword trailing flat on the floor (travel 10), 6 strike
rising from the floor to high left, contact 30, freeze 6, a hop 2 studs with the shield flung back, land. Total 64. From the ref roll exit.

### Abilities (contact frames kept from the kit's `hit` values)
| Key | Name | Frames | Choreography |
|---|---|---|---|
| Q | Shield Bash | total 70, contact 20 | 0-6 snap to guard (measured speed). 7-13 sink, shield drawn back, sword straight behind. 14-19 dash 11 flat, body at 35 forward, one line from rear heel to rim. 20 freeze 7. Then shield uppercuts and he skids, sword catches up in a late flourish |
| E | Mountain's Oath | total 112, contact 40 | Keeps the double knock. Sword windmills twice overhead (20-34, one turn per 8, anime speed of the twirl ward), leg lifts, sword vertical, 36-39 both stamp and pommel drive down behind the planted shield. Freeze 5, stone shells rise |
| R | Earthquake | total 112, contact 38 | From heavy 1: leg swung high to the side, balance held 16-30 with a slight lean and tremble, shield and sword spread wide for balance, 33-37 everything drops at once: foot, shield rim, sword. Freeze 8. Low hold 30 frames while the ground rolls |
| C | Raise the Ramparts | total 116, contact 36 | 0-14 rim bites the floor at his left. 15-30 charge 6 studs dragging it, sparks and furrow, sword trailing opposite. 31-35 rips up in an S from floor to overhead, shield ends straight up (ref hit 6 pose, mirrored), sword low behind. Walls burst |
| X | Fall of the Mountain | total 226, contacts 76 and 156 | 0-30 stamp, plant sword and grip the earth with shield arm. 31-75 heave: coil low, then full-body 360 spin standing up, hill tearing free. 76 freeze 6, hill overhead on the shield. 80-130 heavy walk of 2 steps, legs sinking. 131-155 leap with one full turn (heavy 2), 156 shield drives the hill down, freeze 11. Kneel behind the planted shield, stone closes, rise |

## Checks for whoever animates
- Strikes stay 4-6 frames. If a swing looks weak, lengthen the wind-up hold or the low hold, not the strike.
- Shield opposite the sword on every hit; never parked at the hip.
- No two hits in a row at the same height.
- None of this has been animated or seen in our game. Choreography and frame targets are proposals.
