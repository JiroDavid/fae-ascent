# Rapier: measured reference motion (GeeuI6xZmh0.mp4) and a faster, anime set for Zephyrin

## How this was measured
- Source is 1920x1080 at 29.93 fps. Every source frame was stepped by eye in strips `art/out/work/night31/motion/rapier/s_a..s_t.jpg`
  (`strip.py` beside them; tile labels are source frame and seconds). `overview_1..6.jpg` cover the whole film at 3 fps.
- Counts below are 60 fps frames = source frames x 2, so about plus or minus 2. The motion tool was not run (dark film, back view).
- The camera is behind him. Anything going straight away (the thrusts) is hidden by his body, so thrust direction is inferred.
  Hip and shoulder turn are eye estimates, plus or minus 20 degrees.
- No target is ever hit, so there is **no freeze to measure**. "Hold" is the still pose after a strike.
- Film content: Elden Ring moveset show. Right hand holds the rapier, left hand empty (fist or thrown out as counterweight) up to
  about 0:42. From 0:43 to 0:54 he holds two thrusting swords (dual set). No spinning jump attack seen anywhere.
- Angles: yaw 0 = at the target, +90 = his right. Pitch +90 = straight up.

## Single rapier, ground string
| # | Video s | Wind | Strike | Hold | Recover / link | Tip path | Body |
|---|---|---|---|---|---|---|---|
| G1 step thrust | 5.31-6.0 | 22 | 4-6 | 14 | 12, flows into G2 | from low at his side up to vertical (pitch -60 to +85), then drops to level and goes forward (inferred) | one step in; shoulders from square to about 60 side-on, sword shoulder back then through |
| G2 jab | 6.0-6.4 | 12 | 4 | 8 | 8 | short draw to yaw +45 at chest height, straight forward | feet planted, only shoulder and arm drive |
| G3 wheel cut | 6.4-7.3 | 22 | 8 | 16 | 10 | hand goes overhead, blade circles flat above the helmet, then drops to low left (yaw -70, pitch -25) and rips up to high right (yaw +60, pitch +40) | deep lunge, knee near 90, free arm flung the opposite way; turn about 90 |
| G4 backhand | 7.3-7.7 | 10 | 8 | 12 (guard, blade vertical) | 0 | low right, behind, across to left, up to vertical | hips turn left about 60, arms cross the chest |
| G5 high drop | 7.75-8.5 | 24 | 6 | 18 | 6 | raised back over the head, stabs or cuts forward and down | rises, then drives weight onto front foot |
| G6 coiled finisher | 8.55-9.6 | 10 to sink + 14 coiled | 4-6 | 4 | 40 | from vertical beside the head, forward at chest height | the lowest pose of the set: folded at the waist, head below shoulder line, then springs |

## Heavier moves
| Move | Video s | Wind | Strike | Hold | Tip path and body |
|---|---|---|---|---|---|
| Charged rising wheel (seen twice) | 10.0-11.4, 29.7-31.0 | 28 sinking | 22 | 22-26 | blade level beside the head pointing left, one circle over the head, ends straight up (pitch +85) on a fully stretched arm, free arm down and back. Line of action: back toes to tip in one diagonal. Best pose in the film |
| Moulinet to high left | 12.2-12.9, 14.4-15.2 | 36 guard | 16 | 28 | overhead circle, right to behind to up-left (yaw -40, pitch +35), arm locked out |
| Leap-turn flat cut then two-hand sweep | 27.2-29.3 | 16, then 28 | 12, then 10 | 18, then 22 | crouch coil, hopping step with a level cut; then both hands on the grip overhead and a flat sweep of about 180 degrees ending yaw +80 |
| Impaling thrust (skill name on HUD) | 31.3-32.7 | about 40, dead still, ball-shaped crouch, hilt at the ribs | 12 | 36 | he bursts about two body lengths low, the point rises from low right to high forward. Stillness then speed is what sells it |

## Running, roll, jump
| Move | Video s | Frames | What happens |
|---|---|---|---|
| Run thrust | 17.4-17.75 | plant to level blade 8-10, hold 8 | drops from run into a low lunge, hilt drawn to chest, point level |
| Follow-up rise | 17.8-18.6 | 8 strike, 32 hold | rising cut to straight up |
| Dive roll | 18.9-19.4 (also 38.4-38.9, 49.75-50.2) | about 34 in all | shoulder roll, body inverted mid-way, sword kept out to the side. This is a dodge, not an attack |
| Rise out of roll | 19.4-20.4 | 24 crouched with tip trailing right, strike 6, hold 28 | huge rising diagonal, low right to high left, the largest smear in the film |
| Running leap cut | 35.55-36.6 | 28 wind (airborne from about frame 6 of it, hand behind head), strike 8-10, hold 26+ | flat cut high right to low left, lands on it in a wide low stance, tip almost on the floor |
| Running drop and rise | 37.2-38.3 | 12 into a kneel, 6 strike, 36 hold | kneeling slide, then rising stab |
| Running low sweep | 24.85-25.3 | 14, 8 | tip skims low right, then snaps to high left |

## Dual section (0:43-0:54), mechanics only
| Move | Video s | Frames | What to take |
|---|---|---|---|
| Cut into body turn | 44.2-44.8 | about 24 for the turn | a downward cut carries him round, the second blade follows level. Half or full turn, not verified |
| Crossed wind, double open | 45.0-45.4 | 16 crossed, 8 strike | arms cross at the chest, then fly apart |
| Twin diagonal | 45.9-46.3 | 10, 6, then about 20 hold | both blades high, cut down together |
| Running double jump cut | 52.2-52.7 | 14 raise, airborne about 16, strike 6 | knees tucked, horizontal arc at head height |

## Where it feels fast, elegant or weighty
- Fast: the strike is 2 to 5 source frames and reads only as a smear. All the time is in wind and hold.
- Elegant: one hand works, the free arm always throws the opposite way; side-on body; narrow blade ends on a long straight line
  from shoulder to tip.
- Weight: sinking before big hits, the front knee taking the landing, the head dipping. There is little travel on the ground string.

## Where to cut time for ours
- Holds (8 to 36 f) are the biggest fat: keep 3-4 f freeze on contact plus 4-6 f settle, the rest cancellable.
- Basic winds 22-24 f become 5-8 f. Start each hit on the last pose of the one before (G3 and G4 already do this).
- Coils of 28-40 f become 14-20 f, kept only on skills, with wind gathering so the stillness still reads.
- Recovery 40 f (G6) becomes 16 f.
- Keep strikes at 3 f or less and add the travel the film lacks (dash in on G1, G3, G5).

## Proposed set (original, wind element, names kept from src/shared/Data/Kits/zephyrin.luau)
Frames at 60 fps: wind / strike / freeze / recovery, "link" = earliest next input, counted from move start.

### Combo
| Hit | wind/strike/freeze/rec | link | Composition |
|---|---|---|---|
| 1 First Touch | 6/2/3/14 | 15 | hilt snaps to the right ribs, long lunge thrust, 4 studs travel. Line: back heel to point dead straight, free arm thrown back level |
| 2 Crosswind | 4/3/3/14 | 16 | from the extended point, wrist circle and a flat cut yaw -70 to +80; shoulders unwind 90 while the feet stay |
| 3 Passata | 7/3/4/16 | 20 | drop under, head below shoulders (G6 fold), slide 5 studs, thrust rising pitch -10 to +35 |
| 4 Two for One | 5/2+2/3+3/16 | 28 | two jabs from the hip, high then low, hips 30 then 60; blade fully withdrawn between so both read |
| 5 Arabesque | 16/4/6/24 | 46 | full 360 spin on the front foot with the blade level (10 of the wind), then the G3 rip from low left to vertical; she rises onto her toes, back leg lifted, one diagonal from toe to tip |

### Air (both spin)
| Move | Frames | Composition |
|---|---|---|
| air1 Twin Swallow | wind 6, spin 1 = 8, spin 2 = 8, freeze 3 each, rec 12; hits at 9 and 18; link 24 | two full 360 turns about the vertical axis, knees tucked, arm straight out: first level, second rising 30 degrees. Body tilts 20 into the spin, small hop on each hit |
| air2 Downdraft | rise flip 12, hang 6, dive 8, land freeze 6, rec 24; hit at 26 | forward somersault (the 18.9 roll done in air) into a point-down dive that corkscrews one turn and a half; lands kneeling, front knee deep, wind ring |

### Running attack
Gale Slide: 8 wind / 3 strike / 4 freeze / 20 rec. Knee slide 8 studs with hilt at chest (37.3 pose), then spring up with one spin into a rising stab (19.8 diagonal).

### Abilities
| Key | Frames (wind, hits, rec) | Composition |
|---|---|---|
| Q Skylark Thrust | coil 16 still, dash 6 (16 studs), hit 22, freeze 8, rec 24 | the Impaling crouch, gone in one smear, ends past the foe back turned, arm and blade in one line, free hand high |
| E Hundred Petals | 10; five thrusts at 12, 18, 24, 30, 36; spin wind 14; wide cut at 56; rec 24 | thrusts fan high, low, left, right, centre, each 2 f strike with full withdrawal; then a 360 flat cut at waist height |
| R Gathering Gale | 18; pull at 26; bow release at 46; rec 22 | two turns, blade out, tip drawing a falling spiral; snaps into a deep fencer's bow and the wind bursts |
| C Cyclone | 20 sink; 22 strike; send at 33; rec 27 | the charged rising wheel (best pose): blade level by the head, circles overhead twice, ends straight up on a stretched arm, then flicks forward to send the tornado |
| X Heaven's Edge | salute 24, spinning leap 30, hang 18, dive hit 94, cross cuts 116 and 132, stillness 24, final thrust 166, rec 48 | keeps the kit's story and hit times (1.567, 1.933, 2.2, 2.767 s). Leap with two spins; plunge; two running flat sweeps in an X; dead-still coil; one thrust with 10 f freeze |

## Not verified
Thrust directions (hidden by the back view), turn angles, contact and hit stop (no target), the amount of turn at 44.4, and
segments not stripped frame by frame: 15.2-17.3, 21.4-22.9, 39.3-43.8, 50.5-51.9, 53.1-56.8 (seen only at 3 fps). Nothing above
has been animated or played.
