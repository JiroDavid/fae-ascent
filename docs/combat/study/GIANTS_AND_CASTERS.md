# Giants and casters: design study (2026-12-30)

For the Drowned Toll, the Bramble Witch and the Red Cradle. Nothing here is built or tried. All numbers marked
"ours" were read from the code on 2026-12-30; design numbers are proposals. Owner's words: `Jiro Feedback 2026-12-30`
in the vault. Floor warnings scored 8 of 10 and stay as the only warning language. No drawn circles for decoration, no
magic symbols, no boxes in the air.

Evidence labels: **[M]** measured or read from code or a primary developer source, **[C]** community guide or player
report (anecdotal), **[O]** my opinion.

## 1. Research

### 1.1 What makes a giant read as huge

| Principle | Number we take | Evidence |
|---|---|---|
| A large mass cannot start suddenly but follows a smooth curve; it has no top speed. So: slow start, very fast end | rise 1.0 to 1.6 s, fall 0.15 to 0.25 s | [M] Tanaka, CEDEC 2021, via [Game Anim](https://www.gameanim.com/2021/09/30/5-rules-for-animating-colossi/); numbers [O] |
| Slow motion alone loses detail; add fast small detail back, above all at impact | fingers, chain, rags and water shiver 0.3 s after every blow | [M] same source |
| Heavy parts hang and fall; do not overuse overlapping wobble | arms stiffen before a blow | [M] same source |
| Gravity is the same at every size, so time of natural motion grows with the square root of size | hand 6 times longer: swings and settles about 2.4 times slower. A free fall of 30 studs (8.4 m) takes 1.3 s, so a 0.2 s slam is visibly forced, which reads as intent | [M] physics |
| Slowness was not enough for the colossi of Shadow of the Colossus; camera angle changed the sense of size | camera rules below | [C] secondary report of a team interview, [Siliconera](https://www.siliconera.com/how-shadow-of-the-colossus-colossi-came-to-life/) (page refused my fetch, seen as a search summary) |
| The player must stay in the picture with the thing about to hit him | camera frames player plus nearest hand, not the whole boss | [O] |
| Dust, debris and shake scale with the body | ring of dust to 2 times the palm width, hanging 1.5 s; shake falls off with distance | [O] |
| Sound: rising creak and chain before, sub thump plus debris on contact, long tail | thump at the blow, tail 2 s. A true sound delay over 60 studs is 0.05 s and not worth faking; delay only the echo (0.25 s) | [O] |
| Something of human size stays visible for comparison | chapel stones 12 studs, door frame 9 studs, pews | [O] |

### 1.2 Reference bosses

| Boss | What it teaches us |
|---|---|
| Elden Ring Fire Giant | Stomp, swipe with a hand, slam, fire pillars; weak points are low (ankle, then wrists), the fight changes at about half health [C] [wiki](https://eldenring.wiki.fextralife.com/Fire+Giant). Players complain that lock-on goes to a high point and the floor leaves the picture, and that only one leg can be targeted [C] [Steam](https://steamcommunity.com/app/1245620/discussions/0/3183487594851487284/). Lesson: the target must be low, and there must be more than one |
| Dark Souls 3 High Lord Wolnir | Hand slam that tracks, wide arm sweep, sword pulled from the ground; the only things worth hitting are bracelets on the wrists, each one a third of his health [C] [wiki](https://darksouls3.wiki.fextralife.com/High%20Lord%20Wolnir). Also called too easy [C] [Steam](https://steamcommunity.com/app/374320/discussions/0/353916184346235760/?ctp=4). Lesson: hands as targets work, but they must fight back |
| Dark Souls 3 Yhorm | A weak point high up needed one special weapon; reviews call it shallow once understood, and the camera struggles [C] [wiki](https://darksouls3.wiki.fextralife.com/Yhorm+The+Giant), [review](https://zero1.gg/reviews/dark-souls-3-review). Do not gate the fight on one item |
| Ocarina of Time, Bongo Bongo | Two loose hands over a drum floor: slam, grab, sweep. Stun both hands and the body opens [C] [guide](https://vulkk.com/2026/11/17/how-to-beat-bongo-bongo-in-the-legend-of-zelda-ocarina-of-time/). The clearest model for our loop |
| FFXIV Titan | Marks under chosen players in sets, directional line attacks that go from 1 to 3 to 5 ways by phase, arena edge falls away, knockback [C] [wiki](https://ffxiv.consolegameswiki.com/wiki/The_Navel_(Extreme)). Lesson: repeat one attack with more of it each phase |
| FFXIV raid design | Mechanics are built simple first and made to be extended later [M] [Famitsu, translated](https://www.akhmorning.com/news/famitsu-interview-edens-verse-part-1/), [summary](https://backyarddrunkard.com/game-news/ffxiv-raid-design-player-comfort-yokozawa-interview/). I found no primary source on Alexander's own design |
| Solo Leveling, the statue of god | A seated giant with a law (keep the commandment, stay low) and a gaze that punishes breaking it [C] [wiki](https://solo-leveling.fandom.com/wiki/Episode_1). Our `law` attack of the Assayer is this shape already |
| Cuphead | Attacks and patterns are settled before the art, and art may not hurt their reading [M] [Studio MDHR in Famitsu, translated](https://videochums.com/article/a-sip-of-cuphead-the-delicious-last-course) (seen as a search summary) |
| Roblox raid bosses | I found no analysis of a large Roblox boss worth citing. Common forum advice: wind up, floor mark and sound together; jumpable rings; shake on landing [C] [devforum](https://devforum.roblox.com/t/looking-for-feedback-on-my-boss-fight/3055468) |

### 1.3 Casters

| Boss | What it teaches us |
|---|---|
| Rennala | Floats, one signature huge slow orb that must be answered by moving sideways, helpers make much of the difficulty [C] [guide](https://www.thegamer.com/elden-ring-rennala-queen-of-the-full-moon-boss-fight-guide/) |
| Radagon | Mostly slow or delayed blows that are read from the body [C] [guide](https://gamerant.com/elden-ring-hardest-bosses-for-mages-ranked/) |
| Sister Friede | Three phases, floor waves of frost that change the ground, the third form adds reach to the same verbs [C] [wiki](https://darksouls.fandom.com/wiki/Sister_Friede) |
| Genshin Signora, Raiden | Ground marks then a strike from above, objects left behind that act as mines, several small areas followed by one big one in the middle [C] [Signora](https://www.thegamer.com/genshin-impact-tips-beat-la-signora-boss-guide/), [Raiden](https://www.thegamer.com/genshin-impact-end-of-the-oneiric-euthymia-raiden-shogun-weekly-boss-guide/) |

### 1.4 Teaching, combining, fairness

1. Each verb is shown alone first, slowly. Phase 2 repeats it (twice, faster, both hands). Phase 3 lays two known verbs
   over each other. Never two new things at once. [O, built on the FFXIV note]
2. Warning floor for walking out, from our numbers [M code, O reaction]: `warn >= 0.3 + (half width + 1) / 18`.
   Walk is 18 studs/s, sprint 36 (`Movement.client`). A radius of 12 needs 1.0 s, of 18 needs 1.35 s. Simple reaction
   is about 0.2 s and choosing is slower [C] [bugnet](https://bugnet.io/blog/how-to-design-enemy-attack-telegraphs).
3. Roll, ours [M]: protects from 0.04 to 0.26 s (0.22 s), 14 studs on the six block body, again after 0.8 s, costs 28
   of 100, refills 24 a second after 0.8 s of rest. **Three rolls in a row empty the bar.** So no chain may ask for more
   than three rolls 0.9 s apart; the fourth blow must be walked out of or come after 1.6 s. For scale, Elden Ring is
   reported at 13 invincible frames [C], and the guides disagree whether that is 0.22 or 0.43 s.
4. A delayed blow holds a visible pose and its floor mark stops filling; it never fakes the mark's end. [O]
5. After the mark locks, nothing moves it. Aim locks at least `warn` before the blow. [O]
6. No damage from a part that is only passing, unless its path is on the floor. The floor is the hitbox. [O]
7. No hit from outside the picture without a sound that names its side. [O]
8. One player: one mark at a time on him, big openings (at least 3 s after large attacks). A party: marks on two or
   more, jobs that pull them apart, a reason to stand together once per phase. [O]

## 2. Audit of ours

### 2.1 The films

`art/out/work/study_giant/toll_01.jpg`, `cradle_01.jpg` (from 15 s of `bd1.mp4`, `bk1.mp4`, two frames a second).

- **Toll:** on screen the bell is about twice the player and each hand is about the size of his torso. The camera is
  level, most of the picture is empty sky and floor. The floor rings read very well. The hands fly small and dark
  against the ground and their blows are hard to see. Nothing about it says giant. [M from the frames, O]
- **Cradle:** good mass and silhouette, fills melee range. It stands still while the player hits it, its attacks stay
  inside about 6 studs except the root lanes, and the trap mark is a thin outline hidden under the body. The lanes are
  the best thing in the film. [M from the frames, O]

### 2.2 What the systems already allow

| Need | State (ours) |
|---|---|
| Floor shapes | cone, circle (also ahead and to the side), strip (length, half, several angles, reach behind), ring with safe middle, running wave. `Enemy.inShape`, `Rules/WarnShape`, `MobWarn` |
| Several strikes per attack | yes, each with own time, shape, damage, answers, knock, pull, ring (`BossFight.Strike`) |
| Marks under players, one per strike | yes: `zones = { at = "players" }` plants before every hit (`Enemy` "plant"). The Witch's `roots` does it. So a chain of stomps that follows the player is possible today, as circles |
| Whole arena marks, lingering patches | `zones at = "arena"`, `stay` |
| Re-aim between strikes | `moves` steps with `turn`, `aim`, `blink` |
| Jump over, cover | `Hazards.lifted` (feet over 1 stud), waves are stopped by solid things (`Walls.clear`) |
| Pull the player | `pull` on a strike |
| Law attacks, fixed boss, closed wall | Assayer |
| Helpers | `call`; damage to them is their own |
| Hitting a big body | `Boss.surface`: the blow is measured to the nearest point of one upright cylinder (radius, height) |
| Party | +70% health and stance per player, `party`, `solo`, `lord` |
| Camera | zoom stops to 13.5, `FURTHEST` 18, a giant (over 9 studs, full at 22) gets up to 2.1 times the distance, capped at 28, 3 studs higher, 8 degrees up. `BossScene.both` keeps a head and the player in one picture (seated boss only). `CameraClear` keeps the lens out of body parts |
| Effects | 150 particles and 2 trails a creature, nothing past 130 studs |

### 2.3 What is missing for hands as separate bodies

1. A boss has one `Humanoid`, one hit cylinder. Hands are only joints of its rig, moved by clip translation relative
   to the root. The server does not know where a hand is.
2. No strike at a world point except a plain circle (`zones`). No oriented hand shape there, and `Hazards.patch` carries
   only damage and blow: no `answers`, no `knock`, no `pull`.
3. Waves start at the boss only (`MobService.ripple`), not under a fist.
4. No way to hold a player (grab) and no break out.
5. `toll_*` sends a ring per strike through `strikes[i].ring` (the note in TOLL.md about one ring only is out of date).
6. No "out of melee reach" state: `Boss.surface` moves the hit point to the attacker's height, so a floating boss can
   still be cut from the floor.
7. The Toll has no arena in `MapLayout.hunts`; the game has only its row.

## 3. The Drowned Toll, new design

### 3.1 Size (player 5.5 studs)

| Part | Now | New | Against a player |
|---|---|---|---|
| Bell (lip to crown) | about 6.5 | 36 tall, 28 wide | 6.5 times |
| Height of the crown over the floor, hanging | 11 | 56 (beam top) | 10 times |
| Lip over the floor, hanging | about 2 | 12 | he walks under it |
| Hand, wrist to fingertip | 3.1 | 20 long, 13 wide, 5 thick | a palm covers a small room |
| One finger | 1.7 | 8 to 10 | taller than the player |
| Clapper ball | about 1.2 | 8 | |
| Hit cylinder | radius 4, height 11 | radius 14, height 56 | |

The hands are the size of the whole old boss. Meshes are rebuilt with more detail at the new size (cuff stones,
knuckles, weed, running water), not scaled up. [O]

### 3.2 Arena

The drowned nave: a round stone floor, **radius 72** (as Thorn Court), ankle water. Four chapel pillars at radius 42
(cover, 14 studs high), the altar step at the back where the bell hangs at the start. Outside is deep water. The snapped
beam's two posts stand behind as a measure of height. Far enough that 200 studs of effects are never needed: particle
cut off raised to 180 for this boss.

### 3.3 Camera

Lens 28 to 32 studs behind the player, 10 studs up, looking 10 to 14 degrees up, field 70. With the player 18 to 22
from the bell's axis the whole bell fits (computed, not tried). Rules: frame the player and the **nearest hand that is
about to strike**, not the crown; a hand between lens and player turns 70% see through; shake at most 0.35 s, off with
the motion setting; no forced turns while the mouse moves.

### 3.4 What can be hit

- **Hands** (the main target). They stay on the floor after a blow for the "open" time. Damage to a hand counts in full
  on the boss and also fills that hand's own bar (12% of boss health). A full bar breaks the grip: the hand lies limp
  10 s and the bell sags to the floor for 4 s.
- **Lip** of the bell: whenever it is below 6 studs (sag, `under`, `choke`). Half damage from outside.
- **Clapper and heart**, only inside: after both hands are broken or the stance is gone, the bell crashes on its rim
  (kneel 6 s), the crack faces the player: 1.5 times damage, finisher starts here.
- While the lip is over 10 studs, melee on the body does nothing (pale glance, the existing deflect).

### 3.5 Phases

1. **100 to 66%, The Keeper's Hands.** Hanging low. One hand at a time. Teaches palm, sweep, stomp chain, one ring.
2. **66 to 33%, The Rope Snaps.** Change (4 s): both hands seize the beam, the bell rises to 70 and drops once
   (one ring, jump). Then both hands work together, grab appears, the bell swings and drops.
3. **33 to 0%, The Flood.** Change (5 s): the crack opens, water rises, the outer ring of floor past radius 56 becomes
   deep (marked first, then slows and hurts). Pillars can be broken. Attacks overlap: a ring while a hand sweeps.

### 3.6 Attacks

Times in seconds from the start. "Mark" is when the floor mark appears and fills until the blow. Damage is times 72;
1.0 is about a quarter of a level 12 player, and no whole attack exceeds 2.9 (the 75% band of BALANCE.md). Ph = first
phase it is used.

| Ph | Attack | Mark, blow, length | Floor shape | Answer | What is hit, when, damage | Open |
|---|---|---|---|---|---|---|
| 1 | **Flat Hand** (palm slam at the player; hand rises 30 studs, hangs, drops in 0.2) | 0.4, 1.6, 3.6 | hand shape at the player: strip 20 by 13 toward the bell | walk or roll to a side | under the palm 1.4, knock; finger gaps are not safe | hand down 1.8 |
| 1 | **Late Hand** (same rise, holds, fingers curl) | 0.4, 2.3, 4.2 | same, fill stops at 1.4 and resumes at 2.0 | wait, then out | 1.5, knock | 1.8 |
| 1 | **Procession** (fists stomp three times, then both once: L, R, L, both) | marks 0.3 / 1.2 / 2.1 / 3.2, blows 1.3, 2.2, 3.1, 4.7; length 7.0 | circle r 8 under the player each time; last r 14 between them | roll, roll, roll; the last is walked out (1.5 s of warning) | each fist 0.5, the pair 1.2 knock. Sum 2.7. Cracks stay 4 s, harmless | both fists 2.0 |
| 1 | **Gleaning** (hand laid on the floor, drags across the front) | 0.6, 1.8, 4.0 | cone r 40, half 80, sweep fills from one side | jump as the hand reaches you, or go under the lip | the arc as it passes (0.4 s from side to side) 1.1 | hand rests 1.4 |
| 1 | **Tolling** (clapper strikes once) | 0.2, 1.6, 3.0 | ring from under the bell, speed 30, reach 72; circle r 16 at the blow | jump, or stand behind a pillar | ring 0.8; inside r 16 1.2 | 1.0 |
| 1 | **Finger Rain** (drums five fingers one after another) | 0.3 on, blows 1.4 to 3.0 every 0.4 | five circles r 5 in a line walking to the player | step off the line | each 0.45, sum 2.25 | 1.5 |
| 2 | **Vespers Clap** (hands close from both sides) | 0.5, 1.8, 3.8 | two strips closing on a middle line, 44 wide, 14 deep | roll forward or back, never sideways | between them 1.8, knock | hands clasped 2.2, both can be cut |
| 2 | **The Keeper's Grasp** (open hand skims in, closes) | 0.5, 1.7, up to 6.0 | strip 34 long, 12 wide, from the hand to the player | roll through the fingers | caught: lifted 14 studs, squeezed 3 times at 0.4 each, thrown. Freed early if anybody does 5% of boss health to that hand in 2.5 s, or alone by 4 attack presses | hand 1.5 after |
| 2 | **Falling Hour** (the bell drops on the player) | 0.5, 2.0, 5.5 | circle r 16 at the player, locks at 1.0; ring from the landing, speed 30 | out, then jump the ring | under it 2.0 knock; ring 0.7 | lip on the floor 3.0 |
| 2 | **Three Bells** | 0.8, 1.8 / 2.7 / 3.6, 5.2 | three rings from under the bell, 0.9 apart | jump each | 0.8 each, sum 2.4 | 1.5 |
| 2 | **Knell Pendulum** (bell swings on the rope through the nave) | 0.6, 1.9 and 3.3, 5.0 | strip 72 long, 24 wide through the player, then a second at 70 degrees | out of the lane twice | 1.3 each, knock | sags 2.0 |
| 2 | **Pillar Throw** (hand tears a stone and hurls it) | 0.8, 2.0, 4.0 | circle r 10 at the player, stone stays as cover | out | 1.3; the stone blocks two later rings | 1.2 |
| 3 | **Wringing** (both hands sweep opposite ways) | 0.7, 1.9 and 2.7, 4.6 | two half rings: inner radius 14 to 40, then 40 to 72 | stand in, then step in or out | 1.2 each | 1.6 |
| 3 | **Hands of the Congregation** (each hand stomps while the bell tolls) | marks from 0.3, blows 1.4, 2.4 (ring 3.0), 3.9 | circle r 9 at player, again, ring, then palm strip | roll, roll, jump, walk | 0.6, 0.6, 0.6, 1.0; sum 2.8 | 2.5 |
| 3 | **Undertow** (bell lifts and draws the water in) | 0.5, pull 1.2 to 3.2, blow 3.6 | ring mark r 72 narrowing to circle r 20 | run out against the pull, or hold behind a pillar | inside r 20 1.9 | lip down 3.5 |
| 3 | **Silence** (the law: the clapper stops, a hand hovers over the hall) | 0.0, law 1.4 to 3.0, blow 3.2 | whole floor, as the Assayer's verdict | do nothing: no swing, no roll, stand still | whoever broke it 1.8 | 3.0 |

Under-body safety: **Choke** (lip lowers over whoever stays under it for 4 s): mark circle r 15, 1.2 s warning, 1.4.

Pacing: a breath of 1.0 to 1.4 s between attacks, a large one (Falling Hour, Pendulum, Procession) never twice in a
row, after three attacks a hand must rest on the floor. Phase 3 overlaps at most one ring with one hand.

### 3.7 Party scaling

| | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Health (existing rule) | 17100 | +70% | +140% | +210% |
| Hand slams and Flat Hand targets | 1 | 2 (one per hand, 0.6 s apart) | 2 | 2 |
| Procession | on him | hands take turns between two players | as 2 | as 2, four marks |
| Grasp | breaks out himself | friends cut the hand | one caught | two caught in phase 3 |
| Vespers Clap | on him | on the closest pair | same | same, deeper |
| Hand bars | 12% | 12% of the larger total | | both must be broken within 20 s for the big fall |

No more than one mark under one player at a time except where the table says so. Rings and laws concern everybody.

## 4. The Bramble Witch

Keep: Lash, Fan, Coil, Thorns, Vault, Roots, Thicket (the clips exist). Arena r 56. New: she floats. Float is 14 studs
up, 6 to 9 s, at most once per 25 s; while floating only arrows, skills and thrown things reach her, and she comes down
by herself into a 2.5 s opening. A heavy skill brings her down early (kneel). Damage times 54.

| Ph | Move | Mark, blow | Floor shape | Answer | Damage | Effect |
|---|---|---|---|---|---|---|
| 1 | Lash, longer | as now, 45 long | strip half 3 | sidestep | 1.0 | briar runs the lane and bursts along it, petals and splinters |
| 1 | **Rising** (float start: bursts off the ground) | 0.4, 1.8 | circle r 16 | out | 1.0 | vines tear up and hold her aloft |
| 1 | **Briar Rain** (floating) | 0.3 on, 1.4 to 3.8 | circles r 8 under players, four in turn, 0.8 apart | keep walking | 0.6 each | thorn spears from above, stay 3 s |
| 1 | **Plunge** (float end) | 0.5, 1.7 | circle r 14 at player, then ring speed 24 to 40 | roll, then jump | 1.5, ring 0.7 | crater, roots cracking outward |
| 1 | Roots, bigger | three bursts | r 9 (now 5) | keep moving | 0.8 | |
| 2 | **Hedge Wheel** (floating, turns slowly) | 1.0, 2.0 to 5.0 | four strips from the middle, turning 25 degrees per burst, 6 bursts | stay between, walk with them | 0.5 each, cap 2.5 | walls of thorn 8 studs high along each lane |
| 2 | **Garden Closing** | 1.2, 3.6 | ring from r 56 to r 24, then a second mark r 0 to 22 | run in, then out | 1.3 each | thicket grows from the edge |
| 2 | Thicket, bigger | 1.5 | 20 patches r 8 (now 12, r 6.5), a path always left | choose ground | 0.9 | |
| 2 | **Bloom** (her signature: gathers 2.2 s, crown opens) | 0.3, 2.5 | whole arena except three circles r 7 behind her own dead briar stumps (none further than 36 studs) | get behind a stump | 2.0 | screen tinted briefly, petals everywhere |

Sound and light follow the owner's stages: gather, cast, travel, impact, sustain, tail, fizzle (when she is knocked out
of a float). Dark and earth textures. Party: Briar Rain marks 2 to 4 players, Bloom needs stumps for all.

## 5. The Red Cradle

It does not walk into the fight; the arena works for it. Arena r 56. Root lanes are its best verb, so grow that.
Damage times 88. Made for 2.

| Ph | Move | Mark, blow | Floor shape | Answer | Damage |
|---|---|---|---|---|---|
| 1 | Stab, two legs | 0.7, then 1.25 | two circles r 3 | guard both | 0.8 each |
| 1 | Trap, wider | 1.2 | strip 14 long, half 8 | out | 1.6 |
| 1 | Pendulum, wider, two swings | 1.1, 2.1 | strip 20 long, half 4 | jump twice | 1.0 each |
| 1 | Spill, then the pool spreads | 1.3, 2.3 | circle r 9, then ring 9 to 18 | out, then back in | 1.0, 0.8 |
| 1 | Lines, fanned | 1.0 | five strips to 56, 25 degrees apart | stand between | 1.0 |
| 1 | **Cross Roots** | 1.0, 2.2 | lines through each player, then at right angles | step aside twice | 0.9 each |
| 1 | **Heartbeat** (three beats from the core) | 1.0, 1.9, 2.8 | ring waves speed 26 to 56 | jump each | 0.7 each |
| 1 | Brood | as now | | kill them | |
| 1 | **Seed Fall** (pods lobbed, lie 4 s, then burst) | 1.2, burst 5.2 | circles r 10, three per player | leave before they burst, or cut the pod | 1.0 |
| 1 | **Rib Cage** (ribs erupt round the player) | 0.9, 2.4 | ring 9 to 12, then circle r 9 inside | break a rib (2 hits) or roll through the gap, before the middle bursts | 1.8 |
| 2 | **Red Tide** | 1.5, 2.8 | whole arena except islands at the root knots (none further than 16 studs) | stand on an island | 1.6 |
| 2 | **Umbilical Lash** (the cut cord whips round) | 1.0, 1.4 to 2.6 | cone turning a full circle, r 24 | jump as it comes | 1.2 |
| 2 | **The Pod Walks** (the pod as a second body) | 1.0 | circle r 7 where it lunges | kill it for a long opening | 1.4 |
| 2 | **Quickening** | 0.8 on | Lines, then Heartbeat over them | between and jump | sum under 2.6 |

Two players: Cross Roots lines through both, so they must not stand in line; Rib Cage takes one and the other breaks the
rib. SFX: wet creak gather, heartbeat that speeds up as the tell, deep thump plus splintering impact, red light pulse on
the core at every release.

## 6. Missing code, in order

1. **World strikes:** a strike with `spot = { at = "target"|"between"|offset, lock = seconds before }`, its own oriented
   shape (hand strip, circle), answers, knock, pull, and optional ring from that spot. Server picks the spot, sends it
   once; `MobWarn` draws it with the same language. This alone gives the Toll Flat Hand and Procession, and the Cradle
   its lines through players. Tests in pure Luau.
2. **`Hazards.patch` carries answers, knock, pull** (small; needed by 1 and by zones).
3. **Hands posed in world space:** the server sends a hand path (from, spot, hang, fall, rest); `MobBody` lets those
   joints leave the clip and follow it. Clips keep fingers and wrist.
4. **Hit parts:** each hand an invisible server model with its own `Humanoid`, listed in `foes`, placed where the path
   rests; `MobService.hit` forwards damage to the boss and counts the hand's bar. One area skill may hit a boss once
   only (dedupe by owner).
5. **Reach states:** `untouchable` / `high` on a strike or phase, used by `Boss.surface` and `Combat.hits` (bell lip,
   Witch float).
6. **Camera tier above "giant":** distance to 32, tilt 14, frame player plus the striking hand (`BossScene.both`), see
   through for a hand in the way; hit cylinder and arena for the Toll, `MapLayout.hunts`.
7. **New Toll art:** bell and hands rebuilt at size in Blender, new clips.
8. **Effects and sound for size:** bigger dust and debris budget for this boss, water splash, cracks, the sound stages.
9. **Grab:** server holds the player, break out by damage to the hand or presses, `MoveGuard.grant`.
10. **Arena changes:** flood ring, breakable pillars, turning strips (Hedge Wheel), safe islands (invert mask drawing).
11. Balance with `tools/boss_sim.luau`: add stamina for chains and hand bars; check no attack passes 75%.

Order of value [O]: 1, 2, 3 and 6 with a resized placeholder give most of the "huge" feeling before any new art is final.
The Witch and Cradle tables need mostly rows and clips; only float (5), turning strips and safe islands (10) are new.
