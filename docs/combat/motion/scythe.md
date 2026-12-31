# Scythe (Noxling, two-handed): measured reference motion and a proposed set

Source: `/mnt/e/scythe mocap.mp4` (640x360, 29.97 fps, 10:50). It is a Unity animation set preview ("Grim Reaper"): clips are
named in a list, each loops about three times, one fixed 3/4 camera, no target, no effects.

## How this was measured
- Strips, every source frame (the film's native rate) of one loop per clip: `art/out/work/night31/motion/scythe/<clip>_N.jpg`
  (tile number = source frame from that loop's start). Scripts beside them (`clips.py`, `clips.json`); `overview_*.jpg` cover
  the whole film, `reach.jpg` the reach poses. The motion tool was not run (small white figure, 360p); all by eye.
- All counts below are **60 fps frames** (source x 2, so plus or minus 2 to 4), counted from the first moving frame.
- Angles: yaw 0 = the direction of the attack, +90 = his right; pitch +90 = up. From one camera, so plus or minus 30 degrees.
  "H" = his standing height (plus or minus 20 percent).
- **No freeze or hit stop exists in the film** (nothing is hit). "Hold" is the still or drifting pose after the strike.
- Every clip starts and ends at idle, so **links between hits are not in the film**. Link frames below are ours.
- Idle: right hand on the haft, butt up beside the shoulder, blade resting on the ground by the right foot.

## Reach (to exaggerate)
| Thing | Measured |
|---|---|
| Haft | about 0.8 H |
| Blade | about 0.5 H chord, deep crescent |
| Highest tip (G02 end) | about 1.5 H from rear foot to tip |
| Widest line (G09 split leap) | about 1.3 H from left fist to blade tip; feet 1.0 H apart |
| One diagonal (G05 hold) | about 1.4 H from free left hand to tip |
| Air spin line (Fly_Spin) | about 1.45 H from toes to tip |
| Wide stance (G07 hold) | feet 0.7 H apart, hips down about 0.2 H |

How he gets that reach: the **left hand lets go** near full extension, the right hand slides toward the butt, the free arm flies
the opposite way, and the torso leans with the swing so shoulder, arm and haft make one line.

## Ground attacks (video time = one clean loop)
"wind" includes any coil held still. "strike" is the fast part, "c" the contact frame as judged from the blade crossing the front.

| Clip | Video s | wind | strike (c) | hold | recover | total |
|---|---|---|---|---|---|---|
| G01 | 252.12-254.19 | 34 | 14 (38) | 54 | 24 | 124 |
| G02 | 259.69-261.36 | 36 | 10-12 (42) | 42 (carry) | 12 | 100 |
| G03 | 266.97-268.84 | 34 | 10 (36) | 50 | 18 | 112 |
| G04 | 274.34-276.18 | 24 | 8 (28) | 48 | 30 | 110 |
| G05 | 282.88-284.62 | 22 | 12 (28) | 38 | 32 | 104 |
| G06 | 289.76-291.29 | 20 | 4-6 (22) | 46 | 22 | 92 |
| G07 | 294.43-296.30 | 32 | 14 (36) | 38 | 28 | 112 |
| G08 | 302.80-304.14 | 24 | 16 (30) | 24 | 18 | 80 |
| G09 | 306.97-308.74 | 46 (coil 18, leap 20) | 10 (50) | 28 | 22 | 106 |
| G10 | 313.45-314.71 | 18 | 8 (22) | 16 slide | 34 | 76 |
| G11 | 318.55-319.85 | 20 | 38 (20, 40, 58) | 0 | 20 | 78 |
| G12 | 326.49-328.56 | 28 | 6 (30), then 8 (62) | 32 | 26 | 124 |
| G13 | 331.83-333.70 | 24 | 24 (26, 34, 46) | 36 | 28 | 112 |
| F07 | 187.59-189.59 | 32 | 14 (40), 8 (68) | 40 | 30 | 140 |

### Each one
- **G01 hop coil into scoop.** Steps back to front, drags the blade up off the ground, hops to one leg with the haft diagonal over
  the right shoulder, blade hidden behind (about 20 f nearly still). Tip: high behind (yaw 180, pitch +50), down the front to the
  ground (pitch -30), flat across to the other side, then up to high front (pitch +45) and it keeps creeping up through the hold.
  Turn about 180. Line: rear toe, back, arm, haft. Heavy: still coil, very low contact, long rising finish.
- **G02 great uppercut.** Wide step, haft stood upright in front, then 16 f sinking with the blade laid on the ground behind.
  Tip: low behind (yaw 150, pitch -30), skims the floor forward, up to high front (yaw 0, pitch +60) at full two-arm stretch,
  then stands vertical on the carry. Hips open first about 90, shoulders about 150. Heavy: the sink; elegant: the tall finish.
- **G03 overhead reap.** Low carry step, heave up with a back arch, small knee-up hop (6 f), then straight down and through to the
  floor and back past his left side. Ends folded, haft across the shoulders, blade far behind. Pitch +90 down to -40 in 10 f.
- **G04 one-arm leap chop.** Right hand alone raises it high behind, left arm thrown forward as counterweight, small leap. Tip:
  behind and above to low front in 8 f. Lands in a wide low stance, haft drawn to the hip and held, then flicks out and up.
- **G05 jumping wheel.** Low crouch with the blade behind (bent double), then a full vertical-plane circle under and over while
  leaving the ground. Ends on one leg, right hand low on the haft, blade low front, left arm flung up and back: the best line.
- **G06 plant.** Hop, twirl the blade behind the head with an arched back and one leg kicked (12 f), tip over, chop. 4 to 6 f of
  fall into a folded pose, head at hip height, blade buried, **46 f without moving**. The weight move of the set.
- **G07 high coil into flat reap.** Blade lifted high forward, then 16 f sinking into a lunge with it high behind. Flat sweep from
  the right (yaw +120) across the front at shoulder-to-knee height to the left rear (yaw -150), about 270 degrees. Lands in a
  horse stance, haft a long diagonal out behind. Hips turn first, about 90; shoulders about 180; head stays toward the front.
- **G08 double arc.** Twirl behind, left arm aimed forward, then down through the floor behind and up the other side (two arcs in
  16 f), ends blade high behind with the right knee raised.
- **G09 split leap, longest sweep.** 18 f curled and still (knee forward, head low, blade under the body), bursts into a mid-air
  split with left arm up, turns, flat sweep low at landing (flash frames), then holds arm plus haft in one horizontal line behind,
  torso leaning away. About 360 degrees of turn. Fast because the coil is so small and the opening so large.
- **G10 low slide cut.** Blade upright in front 12 f, drops, then the body goes flat and horizontal and slides with the haft along
  it. A dash attack in all but name.
- **G11 propeller.** Wide crouch, blade trailing far back, then one-hand windmill in a vertical plane in front, standing on one
  leg, left arm out. **One revolution 18 to 20 f**, a little over two.
- **G12 sweep then hanging chop.** Low lunge sweep, a leap hanging from the raised right arm (16 f, legs loose), chop down into a
  low hold.
- **G13 triple reap.** Turn-in coil low, then spins: one revolution each 16 to 18 f, three cuts at different heights (second one
  flat and fully stretched, body near horizontal), ends in a deep lunge.
- **F07 two sweeps.** Coil, flat reap, a second shorter coil (12 f) from the other side, second reap, long wide hold.

## Air, spin, dash and cast clips
| Clip | Video s | Frames | What happens |
|---|---|---|---|
| G_air_spin | 233.83-236.47 | coil 20 (one arm holds it upright, wide squat), low sweep c 22, airborne 24-94, land 96, hold to 138, total 158 | rising spin, blade passes every **18-20 f**; leaves the top of the frame, height not measurable |
| air_spin_01 (and _Z0) | 79.75-82.12 | coil 18, sweep c 20, spins 24-60, hang 62-88, land 96, total 142 | full body yaw turns in the air, **20 f each**, two to three; arm and haft horizontal at the widest, knees loosely tucked |
| air_spin_02 | 94.99-97.60 | coil 18, sweep c 22, air spins to 100, tumbling dive 102-122, land 124, total 156 | dive turns are head-over-heels, **10 f each**, two; blade a full circle round a balled body |
| Fly_Down (plunge) | 117.62-120.02 | flip 2-14, hang 16-34, load 36-44, chop 46-52 (c 50), hold 52-106, rise to 144 | forward somersault up, hangs, arches right back, falls with the chop into a low plant on the blade |
| Fly_Spin | 133.17-136.04 | draw 0-16, launch 18-22, whirl 24-76, strike 78-80, glide 82-146 | body laid 45 degrees, **three revolutions of 20 f** |
| Fly_DashAttack | 110.64-112.58 | coil 2-16, launch 18-22, sweep c 24, flight 26-84, land 86-106 | body dead flat, blade trailing over the back: the most stretched dash |
| Fly_HandyShock (cast) | 127.23-128.50 | off hand thrust 2-10, hold 10-64, total 76 | scythe trails low behind in the right hand, left claw drives forward |
| move_Ground_run_Front_2fast | about 564-566 | stride cycle 32 | torso pitched about 60, right arm straight back with the haft level behind |

No ground roll with the weapon and no roll attack was found in the named clips (not every non-attack clip was stepped through).

## What makes it read heavy, fast, elegant
- Heavy: the hips drop before the blade moves; the coil is nearly still; the finish is very low or very long and **held 25 to 45 f**;
  the blade lags the hands on the way down.
- Fast: the strike is 4 to 16 f against 20 to 45 of wind, so the blade is only a smear.
- Elegant: the circle never stops mid-swing, the free arm mirrors the blade, one leg often leaves the ground, and every finish is
  one straight line or one C curve from toe to tip.

## Proposed set for Noxling (our own compositions, exaggerated)
Keeps the kit's element (dark), names and ideas (`src/shared/Data/Kits/noxling.luau`: poison, grave pull, hex, soul drink, eclipse).

Rig notes (six stiff blocks): no knees or waist, so "sink" is the whole body dropping with legs splayed, "arch" is torso pitch,
and reach comes from leaning the torso, sliding the right hand to the butt, letting the left hand go and throwing it opposite.
Proposed model: haft 1.35 H, blade 0.7 H (about 1.6 times the film's). Stretching the weapon on smear frames: not verified that
the clip format can.

### Five hit combo (60 fps; c = contact; freeze is game hit stop, not part of the clip's motion)
| Hit | From | wind | strike | freeze | settle | link window | c | What |
|---|---|---|---|---|---|---|---|---|
| 1 Beckon | G07 | 14 | 6 | 4 | 10 | from 30 | 18 | Blade whipped up high right-rear (yaw +150, pitch +40), body sinks; flat reap to left-rear, 280 degrees, pulling in. Big step with the left, horse stance. Ends haft trailing behind left: that is hit 2's wind |
| 2 Exhume | G02 | 10 | 6 | 4 | 10 | from 28 | 13 | Tip scrapes the floor from left-rear through the front and rips up to pitch +80 high right, both hands, body from folded to fully tall, back toes leave the ground. Ends overhead: hit 3's wind |
| 3 Harrow | G04 + G06 | 14 | 5 | 6 | 10, then yank 8 | from 44 | 18, 40 | Left hand lets go and points forward, scythe cocked behind at arm's length, hop; chop so the point lands 1.6 H out; folded hold; hit2 yanks it back through them, body snapping upright |
| 4 Widow's Turn | G13 | 12 | 22 | 5 | 12 | from 40 | 20, 34 | Coil from the yank, one and a half turns: first low (ankle height), second at chest with torso near flat and left arm straight opposite. 16 f per turn. Kit has one hit now; a second is optional |
| 5 Last Rites | G09 + G06 | 30 (14 curled still, 16 leap) | 7 | 9 | 24 | from 66, end 96 | 38 | Curl into a ball, blade under him; burst to a split 1.5 H up with the haft overhead; both hands bring it down in a full vertical circle; lands folded, blade buried, held 20 f, then rips it out over the shoulder |

### Air (both spin)
| Move | Frames | What |
|---|---|---|
| air1 Hanging Moon | wind 6, spin 32 (two turns of 16), c 14 and 30, hang 8, link from 40, end 52 | Full 360 degree body yaw twice, scythe in the right hand at full length, pitch from -20 to +20 between turns so the ring tilts like a moon; left arm out, legs tucked then trailing |
| air2 Gravefall | flip 18 (two head-over-heels of 9), hang 8 (arched back, blade below the heels), fall 8, c 34, freeze 9, hold 20, rise 16, end 90 | From air_spin_02 and Fly_Down. Lands folded on the planted blade, point 1.4 H ahead. Fall time must stretch with height: the hang pose loops |

### Running attack: Pale Gallop (from Fly_DashAttack and G10)
Draw from the back as the body dives (6), flat dive with the haft along the back (10), reap under the chest as the feet swing
forward into a slide (strike 6, c 20), freeze 5, slide 14 with the blade a long line behind, rise 14. Total 55, cancel from 36.

### Abilities
| Key | Frames (60) | Composition |
|---|---|---|
| Q Widow's Crescent | windmill 18 (one full vertical wheel, G11), plant feet and coil 8, fling 6 (c 30), freeze 5, hold 16, end 72 | Wheel once, then a G07 flat reap at full one-arm length that lets the crescent leave the blade |
| E Gravepull | plant 12 (c 16, G06 fold), claw drive 10 (HandyShock) c 34, fist closes and the scythe is ripped back 8 (c 58), lean-back hold 18, end 96 | Buries the point, reaches down and out with the left, then drags both toward his hip |
| R Withering Hex | butt stake 14 (c 16), walk one full circle round the haft with the claw on the floor 30, coil 8, pull up 6 (c 62), hold 18, end 100 | The haft is the pivot; body almost flat on the circle, then snaps tall with the left fist high (G02 line) |
| C Soul Sip | curl 14 (still, G09), split step 10, widest sweep 8 (c 30), freeze 7, hold the one straight line 16, lean back and drink 20 (scythe laid across the shoulders), end 92 | Arm, haft and blade in a single horizontal line: the reach showcase |
| X Black Eclipse | rise 24 (somersault, Fly_Down), ring 36 (three turns of 12 in the air, c1 56), arch and hook 20, wrench 6 (c2 92), hang 16, fall with a double tumble 18 (two of 9), impact c3 134, freeze 11, hold 30, rise 30, end 200 | The kit's three hits are at 76, 118, 150 f: move its `hit`/`again` or stretch the hangs to match |

Contact frames differ from the kit's current `hit` times (for example m1_1 is 26 f there, 18 here): whoever animates updates the kit.

## Not verified
- Tip paths behind the body or out of frame, hip against shoulder turn, and jump heights (single camera, top of frame cut off).
- Which hand is which in overlapping frames of the fast spins.
- G11 to G13, F07 and the air clips were read once from the strips; phase edges there are the loosest (plus or minus 4 f).
- Clips F01 to F06 and F08 to F13 (flying string) have strips but were mostly not studied.
- Nothing proposed here has been animated or seen on the block body.
