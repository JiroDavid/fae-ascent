# Animation Bible - Fae Ascent combat
**Players and human NPCs are now six stiff blocks (`docs/START_HERE.md`): everything here about R15, elbows, knees and 15 joints is old. Timing and posing rules still hold.**
Researched 2026-12-22. For R15 characters animated in Blender. Audience: animators, VFX builders and the reviewer agent.

**Evidence labels.** [S1]... = a source in section 13. [T] = recorded in the installed Roblox skill notes (their tests and demos, not run in this game). [R] = read from this repo.
[J] = judgment: a starting value nobody has measured. Tune [J] numbers by eye; do not quote them as fact.
**Units.** Frames are at **60 fps** unless marked (f30). Seconds = frames / 60. "Hit" = first frame the blow lands.

## 1. The ten rules
1. **Timing carries a move, posing sells it.** Write the beat table (seconds, beat, pose words, HIT marked) before any key. In one test, builds given an image without beat times came last [T].
2. **Fast, then held.** Few frames in the strike, many in the wind-up hold and follow-through. Even spacing looks robotic [S5].
3. **The body goes first.** Hips, then chest, then shoulder, elbow, wrist, blade. The weapon arrives last.
4. **First frame answers the button.** A visibly different pose by 2-3 frames after input. Fade in 0-0.03 s, not the 0.1 s default [T].
5. **The hit pose is a poster.** Clear in solid black, twisted, off balance on purpose, slightly past contact, held through hit stop.
6. **Follow-through is the longest part.** It gives weight without costing response [S3][S4]. Never return along the outgoing path [T].
7. **Too much is about right.** The camera is far away and in-betweens soften everything [S9].
8. **Each combo hit changes** direction, height, body level and timing. No mirrored copy-paste.
9. **Weapons differ in timing and footwork**, not only in the mesh.
10. **Control returns before the clip ends.** Mark the frame; the tail plays only if there is no input [S4].

## 2. Phases and markers

| Phase | Job | Curve |
|---|---|---|
| Snap (0-3) | jump most of the way to wind-up so the press is felt | fast out |
| Wind-up hold | store energy; keep drifting 3-8 degrees deeper, never frozen | slow drift |
| Pre-strike (last 2-4) | hips and chest already turning, blade still back | accelerate |
| Strike | cross the target in very few frames | fastest spacing just before contact |
| Contact | hit pose, hit stop | held |
| Overshoot (3-6) | carry 10-20 degrees past, then settle | fast out, soft settle |
| Follow-through hold | readable strong pose, small drift | nearly flat |
| Recovery | new path back to guard, ends exactly in the guard pose | ease in and out |

Markers to export with every clip: `Whoosh`, `TrailOn`, `Hit` (one per hit), `TrailOff`, `Cancel`, `Step` (each foot plant).
Client effects listen through `GetMarkerReachedSignal` [S14]. The **server keeps its own hit time** from `Moves` data; markers only drive looks.

## 3. Frame budgets (60 fps)

| Move | Wind-up to hit | Strike crossing | Active | Follow-through + recovery | Total | Cancel opens |
|---|---|---|---|---|---|---|
| Flurry jab | 5-8 | 1-2 | 2 | 10-14 | 18-24 | hit + 4 |
| Light M1 | 9-16 | 2-4 | 2-4 | 16-26 | 28-45 | hit + 7 to 10 |
| Combo finisher | 18-28 | 3-5 | 3-5 | 30-45 | 50-75 | hit + 16 to 20 |
| Heavy M1 | 28-42 | 4-6 | 4-6 | 45-65 | 75-110 | hit + 20 to 28 |
| Quick skill | 10-18 | 2-4 | 3-6 | 25-40 | 40-65 | hit + 15 |
| Heavy skill | 28-48 | 4-8 | 4-8 | 45-70 | 80-125 | hit + 25 |
| Ultimate | 60-110 | 4-8 each | varies | 50-80 | 130-240 | near the end |

All rows are [J], fitted between these anchors:
- Sheik forward tilt hits on 5-8, free on 25. Marth forward smash hits on 10-13, free on 52. Ike forward smash hits on 31-35, free on 84 [S10]. Same game, three weights: **6x range in time to hit**.
- Light attacks total 20-35 (f30), heavy 45-80 (f30); light coil 0.1-0.2 s; heavy recovery 0.8-1.5 s [S11].
- Dark Souls 3 enemy hitboxes: 2-4 frames; end pose held at least 0.17-0.24 s [S12]. A dev breakdown says a 4-8 frame swing, frame rate not stated [S6].
- A blow landing in the first **quarter to third** of the move feels right; a fifth for a jab [T, relayed from Sakurai].
- Enemy attacks need wind-up plus strike of at least **0.34 s**, longer when new to the player [S12]. That is a floor for mobs and bosses, not players.

Ultimates here run on **cooldown, mana and stamina, with no ultimate meter** (Jiro's decision). `Attacks.luau` comments still say they charge [R].

### Where the game is now [R]

| Weapon | Hit / open / total of M1 #1 | Hit at | Note |
|---|---|---|---|
| Daggers | 8 / 12 / 22 | 36% | good |
| Rapier | 10 / 17 / 29 | 35% | good |
| Claws | 11 / 17 / 28 | 39% | good |
| Blade (katana) | 16 / 23 / 37 | 44% | try hit at 12-13 |
| Lute | 18 / 25 / 41 | 44% | try 14 |
| Sword and shield | 19 / 28 / 45 | 41% | try 15-16 |
| Staff | 23 / 33 / 51 | 45% | try 17-19 |
| Scythe | 34 / 51 / 75 | 46% | try 26-28 |
| Greatsword | 44 / 69 / 102 | 43% | try 32-36 |
| War hammer | 51 / 78 / 114 | 45% | try 38-42 |

Most hits land late compared with the quarter-to-third rule. Moving the hit earlier and giving the frames to follow-through should feel snappier **and** heavier at the same total length [J]. Any retime must change `Moves`/`ComboTimings` and the clip together. Until that is agreed, clips must land on the current times.

## 4. Posing
- **Line of action.** One C-curve from back foot to weapon tip. Wind-up curve and strike curve must be **opposites**; a straight line only at full extension of a thrust.
- **Silhouette.** Solid black from the play camera (behind the right shoulder) **and** the side. Weapon outside the body outline, daylight between arms and torso, elbows off the ribs. A hit hidden behind the back in the game camera fails.
- **Rotation amounts [J].** Hips 25-45 degrees from guard, chest 45-80, so 20-40 between them. Heavy: hips to 60, chest to 100. In fast flurries keep chest within about 20 degrees each way or it reads as shaking [T].
- **Weight.** Wind-up on the back foot, hit on the front foot. Hips drop 0.2-0.3 studs on down cuts [T], up to 0.6 on hammer slams [J]. The planted foot never slides.
- **Step.** Every hit gets a step, pivot or knee drive. Big hits lunge about 1.45 studs with a 0.45 stud foot lift, landing **as the stroke starts** [T].
- **Separation or compensation** [S13]. Strong blow: legs and body build speed, nearly stop, then the weapon releases. Fast blow: body turns against the weapon at the same time.
- **Free arm** goes back when the weapon crosses the body, forward when it opens [T]. It never hangs.
- **Head** stays on the target through the wind-up, may lag 2-3 frames in a spin, snaps round first.
- **Asymmetry.** Twist the hands, feet and shoulders off parallel. Twinned limbs look like a mannequin.
- **R15 limits.** Limbs are rigid blocks with visible joints: bend knees and elbows at least 10-15 degrees outside full extension, spread twist over Root, Waist and Neck. ArcSys used about 500 bones and scale tricks [S1]; we have 15 joints and no limb scaling in clips, so exaggerate through pose, root travel, weapon and VFX.

## 5. Overlap and arcs
Offsets from the hips' first movement (60 fps, [J] except where marked):

| Part | Light | Heavy |
|---|---|---|
| Hips | 0 | 0 |
| Chest | +1 to 2 | +3 to 4 |
| Upper arm | +3 to 4 (0.065 s in one demo [T]) | +6 to 8 |
| Elbow and wrist | +4 to 5 | +8 to 10 |
| Blade tip | +5 to 6 | +10 to 13 |

- The blade **trails** the arm by about 35 degrees as the cut starts and **passes** it by about 25 at the end [T: 0.6 and 0.45 rad].
- The elbow opens mid-swing: hand close at both ends, near full reach in the middle [T].
- Settle in reverse: feet stop first, weapon last, 3-8 frames later.
- Draw the tip path in Blender every time. It must be a smooth arc or clean ellipse; thrusts are the straight exception. A kink is a bug, unless it is a chosen snap.
- Two-handed grips: the off hand stays on the handle through every frame (IK, then bake).

## 6. Easing and in-betweens
- **Wind-up:** expo or quint out: 70-80% of the pose in the first 3-5 frames, then drift.
- **Strike:** ease **in** hard, no ease out before contact. The biggest gap between frames is the one just before the hit. Slowing into the target is the most common reason a hit feels soft.
- **Stop:** hit pose reached in one frame, then overshoot 2-4 degrees and settle in 4-6.
- **Recovery:** cubic in and out; last key equals the guard pose.
- Lights: at most 1-3 in-betweens in the strike. Heavies: 3-5.
- Give the start and end two near-duplicate frames, then a big gap in the middle: smoother and faster with no added poses [S5].
- **Limited animation.** Guilty Gear Xrd switched interpolation off and posed every frame, because smooth in-betweens looked 3D and held poses read clearer. They kept the camera smooth, since a stepped camera looked bad [S1][S2].
- **How we use it [J]:** normal combat stays interpolated, but strikes snap. Use stepped keys (held 2-3 frames) only for ultimate impact poses and cut-ins. Never step locomotion or the camera.
- **Moving holds.** Nothing is frozen for more than 4 frames outside hit stop; drift 1-3 degrees or breathe.
- **Export.** Bake at 60 fps so strike frames survive. Imports put a key on every frame [S15], so finish curves in Blender. In Studio-made clips use `CubicV2`; old `Cubic` has a direction bug [T].

## 7. Smears, trails, impact frames
- **Smear:** 1-2 frames, only on the fastest frames, never on the hit pose. In Roblox: a stretched blade mesh or crescent shown for those frames, not a bent character.
- **Trail:** on 1 frame before the strike, off 2-3 after contact. Lifetime 0.10-0.15 s light, 0.2-0.3 s heavy (0.2-0.3 is the usual advice [S16]). Tapered, white-hot edge, race colour body.
- **Slash crescent:** reads more anime than a trail. A commercial set steps shapes at 12 a second, holds a cut 2-4 frames (f24), flashes white for 1 frame, then **breaks into shards instead of fading** [S17].
- **Order in one hit:** flash and rays at 0, crescent +1 to 4, smoke +3, stars +10; 4-6 layer kinds at the peak [T]. Bright layers under 0.35 s, aftermath 0.6-1 s [T].
- **Impact frame:** 1-2 frames of two-tone contrast, ultimates and boss kills only.
- **Safety:** at most 2 full-screen flashes a second, opacity 0.5 or less (0.15 over dark scenes) [T]. Keep glow tight, no bloom spill between lights (Jiro's rule).
- **Colour:** race palette only. Fire, water and dark differ in **shape** too: licking tongues, round sheets, torn spikes.

## 8. Hit stop, camera, FOV

| Tier | Hit stop | Trauma (0-1) | FOV | Use |
|---|---|---|---|---|
| Flurry tick | 1-2 f | 0.10 | 0 | daggers, claws; last tick gets the next tier |
| Light | 3-4 f (0.05-0.07 s) | 0.25-0.30 | 0 | M1 |
| Finisher or crit | 5-7 f | 0.45 | +2 | last M1, quick skill |
| Heavy | 7-9 f | 0.55-0.60 | +3 to 4 | greatsword, hammer, heavy skill |
| Ultimate blow | 10-12 f (0.2 s cap) | 0.8-0.9 | -6 in wind-up, then +7 | once per cast |

- Table values are [J] built on tested ranges [T].
- **Budget:** at most 0.25 s of freeze in any second [T]. Multi-hit moves freeze mostly on the last hit.
- **Scale with damage:** a Studio-tested curve is 0.04 s + 0.004 s per damage point, cap 0.2 s [T]. Smash Ultimate uses damage x 0.65 + 6 frames, cap 30, electric x1.5 [S10], too long for groups of mobs.
- **Per-weapon multiplier:** Marth's sweet spot freezes 1.5x, his weak hit 0.7x, Sheik's tilt 0.5x [S10]. Tune by weapon and by clip.
- **Sakurai's eight** [S7][S8]: shake the victim more than the attacker; hitbox stays put; shake sideways on the ground, vertically in the air; shake decays; control the length; blend about 4 frames into the damage pose; attacker creeps slightly; scale shake with camera distance.
- Projectiles freeze less than blades [S8]. Freeze only the two fighters locally, never the server or other players.
- **Do not freeze the hit effect.** Side by side, the burst peaked inside the stop only when left playing [T].
- **Victim** starts an extreme twisted pain pose with a 0.05-0.07 s fade just before the freeze [T]. Variants: high, middle, low times light, heavy, launch.
- **Shake:** rotation only, trauma squared, smooth noise, linear decay, about 3 degrees maximum, combined by **max not sum**, after the camera update [T]. Kick along the swing direction. Only the player's own hits shake their camera.
- **FOV:** punch in 2-3 f, return in 12-18 f, one owner, 10 degree clamp [T]. `Movement.client` already drives FOV up to 83 while rushing [R], so combat must go through the same owner.
- **Reduced motion** (setting or `GuiService.ReducedMotionEnabled`): no shake, kicks, FOV or flashes; keep sound, colour and numbers [T].
- **Sound** lands on the contact frame, whoosh 2-4 f earlier. Lower and longer for heavier weapons.

## 9. Combos
- Core poses for each hit: idle, wind-up, hit, recoil, exaggerated, with separate silhouettes [S18]. Export each hit as its own clip.
- **Chain:** hit N+1 winds up from where hit N ended. The follow-through **is** the next wind-up. Blend 0.03-0.05 s.
- **Vary at least three** of: cut direction, height, hand, body level, footwork, spin, thrust or cut, rhythm.
- **Shape of a string [J]:** 1 quick diagonal down; 2 reverse cut, rising; 3 thrust or low sweep (change of plane); 4 double beat (two hits 6-9 f apart); 5 hold 6-10 f longer than expected, then the finisher.
- **Rising weight:** each wind-up slightly longer than the last [S6]; finisher 1.5-1.8x the first hit's time to hit, biggest step, longest hold.
- **Buffer** input from about 8 f before `Cancel`. Opening at about 70% of recovery is a common default [S11]; ours open sooner, which suits the snappy target.
- **Cancels:** dodge or block out of wind-up and after the hit, never during the strike. God of War allows most pre-hit cancels on basic attacks, Devil May Cry post-hit [S19].
- Whiffs keep the full recovery and get no hit stop, so a real hit feels different. The string must not look like one looping clip: check the full string on a filmstrip.

## 10. Weapons and races
Ratios are time to hit against the katana. Table is [J]; spear, bow and grimoire are not in `WeaponTypes` yet [R].

| Weapon (race) | Ratio | Feel | Signature motion | Do not |
|---|---|---|---|---|
| Greatsword (Cindren) | 2.7x | heavy, molten | dragged low behind, hips haul it, blade lags; spins use its momentum; ground stop shakes | swing it from the wrist |
| Katana (Cindren, Umbral) | 1.0x | elegant, sudden | long still hold, 2-frame cut, long calm follow-through (zanshin); draw cuts, cut appears a beat late | constant motion |
| Twin daggers (Umbral) | 0.5x | snappy, cruel | low crouch, crossed arms, alternating hands, hits 6-7 f apart, vanish step behind; idle hand guards | swing both hands in mirror |
| Rapier (Zephyrin) | 0.6x | elegant, precise | upright, side-on, point leads; **arm extends, then the front foot goes**; back arm flicks behind; quick withdraw | wide slashes as default |
| Bow (Zephyrin, Felyn) | 1.3x | airy, tense | anchor at the cheek, back muscles open the chest, 6+ f still before loosing, hand flies back; slide or flip shots | release without recoil |
| Claws (Felyn) | 0.7x | feral, bouncy | on the balls of the feet, spine leads, raking X cuts, pounces from all fours | punch like a boxer |
| Tide staff (Undra) | 1.4x | flowing | figure eights, never stops, both ends used, water follows one beat late; soft open hands | hard stops |
| Grimoire (magic races) | 1.2x | calm, commanding | book floats, off hand; casting hand draws, flicks, **slams** the page; body still, pages and cloth move | wave both arms |
| Scythe (Noxling) | 2.1x | eerie, heavy | wide hooks that **pull in**, turning around the haft, body hangs off the weight, slow then vicious | use it like a sword |
| Lute (Melodin) | 1.1x | musical, showy | strikes on a beat (equal 12-15 f gaps), strum launches the wave, twirls, hip pops; one neck-grip smash | break rhythm |
| Sword and shield (Terran) | 1.2x | grounded, sure | shield leads, sword answers behind it; bash with the whole shoulder; feet wide, short arcs | leave the shield hanging |
| Spear (Terran, Forgekin) | 1.1x | disciplined, long | rear hand drives, front hand guides and slides; thrust, thrust, sweep; retract as fast as the thrust | swing with fixed hands |
| War hammer (Forgekin) | 3.2x | brutal | weight pulls the body along; overhead drop with both feet leaving the floor; **bounces** off the ground, needs a heave to lift | stop it cleanly in the air |

- **Idles tell the weapon before it moves:** greatsword tip near the floor; rapier point forward; hammer on the shoulder [S11]; daggers low; katana at the hip.
- **Same skill, other race:** change tempo, level and shape. Undra curves, Cindren erupts, Noxling pulls, Terran plants, Zephyrin glides.
- **Test:** grey rig, no VFX, weapon hidden. A reviewer should name the weapon type from motion alone.

## 11. Common mistakes and fixes

| Mistake | Fix |
|---|---|
| Only the arm moves | key hips and chest first, mute the arm, make it read, then add the arm |
| Even speed, floaty | delete strike in-betweens, hold the wind-up, remove ease-out before contact |
| Wind-up missing, or slow to begin | snap to it in 3 frames, then hold |
| Clip cuts off after the hit | add overshoot, held pose, new path home |
| Feet skate or stay glued | pin the planted foot, add a step per hit |
| Everything peaks on one frame | offset joints as in section 5 |
| Combo is one swing mirrored | section 9, vary three things |
| Weapon clips body, off hand leaves grip | check each strike frame from four sides |
| Looks fine in Blender, weak in game | judge at play distance and speed, push poses 20-30% [J] |
| VFX hides bad motion | review grey, without effects, first |
| Shake and flash on every hit | tiers in section 8 |
| Pop at start or end | first and last key equal guard; blend 0.03-0.05 s |
| Euler flips in spins | key at 0, 120, 240, 360 degrees; check from above |

## 12. Review rubric
**Reviewer gets:** (a) filmstrip from the game camera **and** the side, grey rig, no VFX, at each beat plus every frame from hit - 4 to hit + 4; (b) a black silhouette of the hit pose; (c) tip path image; (d) timing data: fps, total, hit(s), cancel, marker times, tip speed per frame, foot positions; (e) the move's brief: weapon, race, tier. If any of these is missing, ask for it; do not guess a score.

Score each 1-10. **3** = beginner, **5** = works but generic, **7** = good shipped Roblox game, **9** = you would show it in a trailer, **10** = nothing to change.

| # | Criterion | What to check | Automatic cap |
|---|---|---|---|
| 1 | Beat timing | section 3 budget for its tier; hit marker within 1 f of the brief | off by more than 2 f: max 4 |
| 2 | Anticipation | new pose by f3, opposite line to the strike, moving hold | no opposite pose: max 4 |
| 3 | Strike speed | peak tip speed within 2 f before contact, at least 4x the wind-up average [J] | even speed or slows before contact: max 4 |
| 4 | Hit pose and silhouette | reads in black from the game camera, C-curve, twist, weapon clear of body | unreadable in black: max 4 |
| 5 | Body mechanics | hips lead, weight goes back foot to front foot, hip-chest twist 20+ degrees | hips still: max 3 |
| 6 | Overlap and arcs | joints peak in sequence, smooth tip path, blade lags then passes | all peak on one frame: max 4 |
| 7 | Follow-through and recovery | overshoot, held pose, new path home, clean return to guard | cuts off or pops: max 4 |
| 8 | Contact and cleanliness | planted foot drift under 0.05 studs, no clipping, grips hold, no flips | visible clip or slide on the hit: max 4 |
| 9 | Weapon and race identity | nameable from motion alone, tempo fits section 10 | could be any weapon: max 5 |
| 10 | Appeal and variety | memorable image, differs from other hits in the string and other skills | mirrored reuse: max 4 |

**Pass:** average 8.0 or more, nothing under 7, and criteria 3, 4 and 5 at 8 or more. Signature skills and ultimates: average 8.5.
**Then a second pass with VFX on:** hit still readable, flash limits kept, hit stop and shake in tier, effect on the contact frame.

**Report format:** `criterion: score - evidence (frame number) - one fix`. Rules for the reviewer:
- Cite a frame or a number for every score. No evidence, no score above 5.
- Give the **three fixes that matter most**, as changes ("rotate hips 20 degrees further at f12, delete keys f14-f15").
- A filmstrip cannot prove smoothness or feel. Say so, and leave final feel to a play test.
- Score fresh each round without seeing earlier scores. After three rounds with less than 0.3 gain, re-block the poses.

## 13. Sources (read directly unless marked; "transcript" = YouTube captions)
- [S1] Motomura, *Guilty Gear Xrd's Art Style*, GDC 2015 (transcript, searched): https://www.youtube.com/watch?v=yhGjCzxJV3E
- [S2] New Frame Plus, *The Animation of Guilty Gear Xrd & Dragon Ball FighterZ* (transcript): https://www.youtube.com/watch?v=kZsboyfs-L4
- [S3] New Frame Plus, *Anticipation* (transcript): https://www.youtube.com/watch?v=28s1Hv3Zqlo
- [S4] J. Cooper, *The 12 principles of animation in video games*: https://www.gamedeveloper.com/production/the-12-principles-of-animation-in-video-games
- [S5] Kuzillon, *Create smoother animation with fewer frames* (transcript): https://www.youtube.com/watch?v=HOkQYYJsJig
- [S6] Inner Chaos Games, *How To Improve Attack Animations* (transcript): https://www.youtube.com/watch?v=aipti2jj6ek
- [S7] Sakurai, *Eight Hit Stop Techniques*, by a written summary only: https://nintendowire.com/news/2022/12/12/this-week-in-sakurai-12-5-12-11-fine-tuning-hit-stop-and-cheating-the-system/
- [S8] Sakurai's Famitsu column on hitstop, translated: https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/
- [S9] Sakurai, *Too Much is Just Right* (video description only): https://www.youtube.com/watch?v=zNBKzLzDKtM
- [S10] SmashWiki: https://www.ssbwiki.com/Hitlag , https://www.ssbwiki.com/Ike_(SSBU)/Forward_smash , https://www.ssbwiki.com/Marth_(SSBU)/Forward_smash , https://www.ssbwiki.com/Sheik_(SSBU)/Forward_tilt
- [S11] MoCap Online, sword and melee guide (vendor blog): https://mocaponline.com/blogs/mocap-news/sword-melee-animation-guide
- [S12] *Anatomy of an Enemy Attack in Dark Souls 3*: https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3
- [S13] 80.lv, *Separation-Compensation Principle in Strikes*: https://80.lv/articles/separation-compensation-principle-in-strikes-animation?amp=1
- [S14] Roblox docs, animation events (search summary): https://create.roblox.com/docs/animation/events
- [S15] DevForum, excess keyframes on Blender import (search summary): https://devforum.roblox.com/t/animations-imported-from-blender-into-studio-produces-excess-keyframes-in-the-animationeditor/3076460
- [S16] Roblox VFX tutorial site: https://robloxvfxtutorial.pages.dev/
- [S17] Mythforge anime slash pack notes (Unreal, seller's text): https://forums.unrealengine.com/t/mythforge-games-anime-sword-slashes-vfx/2880205.md
- [S18] doc7090, *Roblox Animation for Beginners, M1 Comboes* (transcript): https://www.youtube.com/watch?v=2FwaIG87LYo
- [S19] *Combat Canceled: God of War*: https://www.gamedeveloper.com/game-platforms/combat-canceled-i-god-of-war-i-action-game-design
- Also: distovi, Blender attack tutorial for Roblox (transcript, arm delay and straight sword arcs): https://www.youtube.com/watch?v=bzS9B3-iVH0 ; DevForum feedback threads (fast middle of about 4 frames, step in, freeze and recoil, overshoot): https://devforum.roblox.com/t/anime-attacks-dont-feel-smooth/1801221 , https://devforum.roblox.com/t/tips-on-animating/3091970 , https://devforum.roblox.com/t/how-could-i-improve-on-the-impact-of-these-anims/1741255
- [T] Local skills `roblox-character-motion` and `roblox-feel-audio-vfx` (their Studio tests, demos and relayed notes). [R] `Moves.luau`, `ComboTimings.luau`, `WeaponTypes.luau`, `Attacks.luau`, `Movement.client.luau`.

**Not reachable, so nothing here rests on them:** Reddit (blocks our tools), Sakurai's video captions (rate limited), Dustloop, the Deepwoken wiki, Elden Ring frame sheets. No measured frame data was found for The Strongest Battlegrounds or Deepwoken; to match them, record clips at 60 fps and count frames.
