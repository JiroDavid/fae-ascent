# Why the humanoid bosses look stiff, and what to do

Study of 2026-12-30. Owner's scores: Vaelith 7, Aurel 7, Hesta 6, Assayer 5, Cloister Oni 3, Wendigo 3. Times in seconds, frames
at 60, lengths in studs. H = the boss's `height` (Aurel 11, Vaelith 7.5, Hesta 8, oni 8, wendigo 9).

**How the numbers were made.** Aurel and Vaelith: poses solved from `clips_aurel.py` / `clips_vaelith.py` (`solve_frame`, without
the hip-drop and cloth passes, so expect a few percent of difference from the game). Hesta, oni, wendigo, Assayer: the exported
`MobClips` replayed on the rig. Player: the key rows of `moves6.py`. Arm extension = shoulder to wrist as a share of upper plus
lower arm (100% = straight). "Still" = no main joint faster than 24 deg/s and no travel. Films: `art/out/work/ba1, bv1, bh1, as2`,
sheets in `art/out/work/study_humanoid/`. Nothing was changed or run in Studio.

## 1. Causes, ranked by how much they hurt

The ranking is judgment. The numbers under it are measured.

### 1.1 The arms are bent at the moment of the blow

| Blow | Extension at hit | Elbow bend |
|---|---|---|
| Player greatsword (standard) | about 150% of resting reach, arm and blade within 1 deg | rigid block |
| Aurel thrust (`measure`, `breakwater`, `riposte`) | 85% | 64 deg |
| Aurel `tides` hit 1 / 2 / 3 | 87 / 93 / 85% | 59 / 43 / 64 |
| Aurel `ebb` | 82% | 69 |
| Aurel `highwater` | 70% | 91 |
| Vaelith `leaves`, `sidecut`, `backcut`, `flurry` | 69-81% | 72-92 |
| Vaelith `thrust`, `slam`, `grab` | 100% | 5 |
| Hesta hammer arm, `anvil` / `beats` / `ring` | 47 / 44 / 32% | 125 / 129 / 145 |
| Wendigo `claw`, `lunge`, `quake` | 39-49% | 121-139 |
| Assayer `pan_drop`, `counterweight` | 60 / 41% | 106 / 131 |
| Oni `swing`, `slam` | 100% | 8-9 |

His words about the thrust are exactly this. Why:
- `art/mobs/clips_aurel.py:646` `OUT_` puts the grip at a fixed place, `(.62, 5.95, -5.05)`. It was never checked against where
  the shoulder ends up. At the hit the right shoulder is at `(.38, 6.45, -2.41)` and the wrist at `(.68, 6.24, -5.02)`: 2.64 of
  an arm of 3.11. The wrist has to go to about z -5.45 (`thrust_at`, line 655; its `out` key at 659 too).
- `art/mobs/pose_biped.py:70-83` (`two_bone`) only clamps at 99.9%, so the solver is not the limit. A near target folds the
  elbow silently and nothing reports it.
- `clips_aurel.py:67` and `clips_vaelith.py:56`: hand arcs turn round a resting shoulder point, not the moving shoulder.
  `clips_vaelith.py:181-192` carries the hand with the shoulder in x and z only, never y, and by the guard's offset rather than
  the arm's length.
- Vaelith's cut targets, for example `clips_vaelith.py:622, 634, 650`, are 2 to 3 studs in front of a 2.9 stud arm.
- Hesta: the right hand's home on the haft is close to her body (`clips_hesta.py:106` `GRIP`), so the arm that should throw the
  hammer stays folded (the left arm measures 100% in the same frames).
- The player cannot have this fault: `body6.arm` slides the block out of the shoulder (`body6.py:56-74`, up to +0.7 on a reach of
  1.3) and `heavy6.sweep` places the fist at `REACH + slide` along an angle, so reach is chosen first (`heavy6.py`, `sweep`).

### 1.2 They stand between attacks, and after them

- Gap from the last hit of one attack to the first hit of the next, computed from the data: Aurel phase 1 about 3.0 s
  (recovery 1.15 + breath 0.7 to 1.4 + warn 0.83), plus 1.4 to 2.2 s each time the pressure fills. Vaelith about 3.1 s.
- `src/shared/Rules/Enemy.luau:1287-1290` sets `rest = breath + BossFight.pause`. Breath rows: `Data/BossFights.luau` (Aurel
  `{0.7,0.7}`, `{0.4,0.4}`), `Data/Mobs.luau:1590-1633` (duel breath). Rest rows: `rhythm` (Aurel `{1.4,0.8}`).
- While resting, `Rules/BossFight.luau:310-319` picks `side` from -1, 0, 1: one time in three the boss simply stands, for 1.2 to
  2.8 s. Within `hold` it walks at 3.4 (Aurel) or 4 (Vaelith). Hesta has `waits = { back = 0, side = 0 }`, so she only stands.
  A boss without a row stands by design (`Enemy.luau:1110`, "it does not dance").
- Film: in `ba1.mp4` around 9 to 11 s Aurel holds one pose for about 1.1 s while the player walks up and hits him
  (`study_humanoid/aurel_thrust.jpg`, rows 2 and 3).

### 1.3 Little travel, and no real gap closer

| Boss | Travel per attack | In body heights | Gap closers |
|---|---|---|---|
| Aurel | 2.4 to 5.4; `ebb` 11.4 (back 2.4, forward 9) | 0.22-0.49, ebb 1.04 | `ebb` only, 9 studs |
| Vaelith | 1.6 to 10, `flurry` 9.4 over five hits | 0.2-1.3 | `leap` 9 (scales) |
| Hesta | only `rush` 16 | 0 except rush | 1 |
| Assayer | 0 | 0 | none (seated) |
| Oni / wendigo | 2 / 4 (`Data/Mobs.luau`) | 0.25 / 0.44 | 1 each |
| Player greatsword | front foot 3.3 plus weight 1.6 on a 5.2 stud body, per light hit | about 0.6 | |

The player's roll is 12 studs (`Rules/Dodge.luau`), 14 when readable. One roll leaves every Aurel attack but `ebb`, and then he
walks after you at 5: `BossFight.luau:305` lets him run only when you are more than `hold + 14` away (24 studs for Aurel).

### 1.4 Poses that freeze inside the clips

- Vaelith `sidecut` and `leaves`: from frame -24 to -8 before the hit the chest moves 1 to 3 deg and the blade 1 to 11 deg.
  The whole 150 deg turn happens in the last 8 to 10 frames. The wind up is a statue, then a teleport.
- Share of the clip that is still: Aurel `highwater_delayed` 40% (0.85 s in one piece), `measure_delayed` 26% (0.62 s), Vaelith
  `draw` 35% (1.0 s), oni `slam` 37%, Assayer `verdict` 50% (1.65 s).
- Idles: Aurel `idle`, `ready`, `idle2`, `guard` are 100% still by this measure (`clips_aurel.py:555`, about 1 deg of breath),
  wendigo 72%, oni 80%, Assayer 100%. Walks and runs are alive.
- Aurel's follow through is keyed `linear` to nearly the same pose for half a second (`clips_aurel.py:686, 736, 798, 849`).

### 1.5 The body turns as one lump, or not at all

- Aurel and Vaelith rotate a lot on cuts and thrusts (chest 102-170 deg, hips 58-101; high water, slam and leap far less), which is good. But hips and chest both peak 5 frames before
  the hit and the tip 1 frame before: there is no hips-then-chest order, and hip to chest twist is only 24 to 39 deg.
  `clips_aurel.py:69` `LEAD` gives hips 7 and chest 3 frames, but the chest's yaw is mostly `root`, so the two move together.
- Hesta `anvil`, `vent`: chest yaw 1-2 deg. `ring` 25. Wendigo `lunge`, `quake`: 0. Oni: hips and chest peak on the hit frame.
- Good and worth keeping: blade drag. Vaelith `sidecut` blade trails the chest by 164 deg and ends 49 ahead; Aurel `tides`
  124 behind, 58 past. The player's `m1_1` trails 126 and ends 49 ahead.

### 1.6 Nothing around the body

Aurel has a mantle, a trail and two glints. No aura, no afterimage, no ground response, so travel and power do not read at
camera distance. There is no turn-in-place step either: while waiting he rotates under an idle clip (`Enemy.luau:1063, 1103`).

## 2. The player standard in numbers (what he loves)

From `art/combat/r6/moves6.py`, `m1_1` and `m1_3`:
- Torso -100 to +93 deg (190) and -103 to +74 (177).
- Blade about 320 deg in 13 frames (f22 to f35). Most of the torso crossing is f26 to f33.
- Blade lag grows to 126 deg as the hips start, then leads by 49 after the hit.
- At and after the hit: shoulder, arm and blade one line; arm slid out 0.6-0.7 (`slide`).
- Wind up creeps and sinks (y -0.66 to -0.85); after the blow a moving hold of about 0.3 s that sinks further, then recovery.
- The free arm is thrown the other way (`off`, lines in `m1_2`, `m1_4`). Next hit starts from the held pose (`start_from`).

## 3. What the references do

**Evidence.** Published frame data for these bosses' attacks was not found. No source gives distances. Move lists below are
facts about which moves exist (wikis); anything about why it feels good is opinion.

| Boss | How the moves are built (sourced) | Source |
|---|---|---|
| Malenia | strafes then slashes; steps back, then lunges for the grab; three quick cuts and a delayed fourth; leap, hover, four homing flurry bursts; phase 2 dives and afterimage phantoms | [wiki.gg](https://eldenring.wiki.gg/wiki/Malenia,_Blade_of_Miquella) |
| Margit | dagger toss into leap; retreating slash while leaping back; delayed overhead that turns into a running double slash if you run; rising dagger then slow overhead; punishes a side by follow up | [wiki.gg](https://eldenring.wiki.gg/wiki/Margit,_the_Fell_Omen) |
| Morgott | lunge into spin, sometimes a reverse cut; cartwheel sideways into a slash; spinning leap back; conjured weapons of different weights in one string; trails that burst late | [wiki.gg](https://eldenring.wiki.gg/wiki/Morgott,_the_Omen_King) |
| Messmer | airborne spinning sweeps; jumps to your back side; a flurry of at least eight thrusts, attack from above, ground spears; disengage leaps | [wiki.gg](https://eldenring.wiki.gg/wiki/Messmer_the_Impaler) |
| Radagon | lunging swing, teleport then attack at once, ground slams whose cracks burst late, three slams with the third delayed longest | [wiki.gg](https://eldenring.wiki.gg/wiki/Radagon_of_the_Golden_Order) |
| Isshin | long wind up Ichimonji; sheathe, gleam, two very quick cuts; dash swing into spin; sweep after your back dodge | [Fextralife](https://sekiroshadowsdietwice.wiki.fextralife.com/Isshin+Ashina+(Boss)) |
| Great Shinobi Owl | backflip away with a throw; two shuriken then a flip strike; running slash; four cut string | [Fextralife](https://sekiroshadowsdietwice.wiki.fextralife.com/Great+Shinobi+Owl) |
| Genichiro | a nine hit flurry learned by rhythm (guide) | [PC Gamer](https://www.pcgamer.com/how-to-beat-genichiro-in-sekiro-shadows-die-twice/) |
| Lies of P | delays inside combos, different timings from similar wind ups (player guides and forum posts only, no developer source found) | [example](https://steamcommunity.com/app/1627720/discussions/0/3887226396791529919) |
| Igris | reviews praise the choreography; no move breakdown found for the anime or for Solo Leveling Arise | [ANN](https://www.animenewsnetwork.com/review/solo-leveling/episode-11/.209230) |

**Timing numbers that exist, and what they are.**
- Dark Souls 3 attack anatomy, [Game Developer](https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3):
  opening pose, signal, attack, end pose, return. Roll protection 433 ms (the author's own test). His rules, not measurements:
  signal plus attack at least 340 ms, end pose at least 170-240 ms. Hitboxes live 2-4 frames (stated).
- [GDKeys](https://gdkeys.com/keys-to-combat-design-1-anatomy-of-an-attack/): warning at least reaction time (0.25 s) plus the
  answer plus a margin (rule). Measured by its author at 30 fps on Hollow Knight's Hornet, not a 3D boss: dash warn 0.5 s.
- [Eldenpedia, Waterfowl Dance](https://eldenring.wiki.gg/wiki/Waterfowl_Dance): hits at frames 47, 58, 64, 72. This is the
  player's skill, not Malenia's. Do not copy it as hers.
- Elden Ring delays: the gap between wind up and release is widely discussed
  ([Automaton](https://automaton-media.com/en/news/20220316-10577/), press, not measured).
- Animator talk: Mariel Cartwright, GDC 2014, [Fluid and Powerful Animation within Frame Restrictions](https://www.gdcvault.com/play/1020017/Animation-Bootcamp-Fluid-and-Powerful)
  (2D fighters; found, not watched). No GDC talk by FromSoftware or Round8 on boss animation was found.
- Roblox: no R6 boss source with numbers was found. Our earlier ones are in `ANIMATION_BIBLE.md` section 13. The owner's
  `boss example.mp4` is a cutscene with no combat in it, so it shows look and presence, not timing.

**What they share (my reading, opinion).** The body never stops between blows; it circles, backs off or flows into the next
wind up. Big moves move the whole body several body lengths. Delays keep creeping. Strings branch on what you did. Each weight
of blow has its own speed. The cape and aura tell you where the body has been.

## 4. Rules for the next animator

Starting values. They are judgment built on section 2 unless marked measured; tune by eye.

**Reach**
1. On the hit frame and 6 frames after: extension 97% or more, elbow 15 deg or less. Cuts: arm to blade 35 deg or less. Thrusts
   and overheads: 10 deg or less. A two handed hammer: the lead arm obeys this.
2. Never author a hit grip as a fixed point. Build it: `shoulder_at_hit + unit(direction) * 0.99 * arm + hand offset`. Or add a
   gate: the build fails if a `hit` mark is under 97%.
3. A blocky arm may also slide out of the shoulder by 8-12% of its length on the hit frame only (the player slides 50%).

**Order and rotation**
4. Hips start, chest 3-4 frames later, shoulder 2 after that, tip last and passing everything on the hit frame.
5. Sword cuts: chest 110-160 deg, hips 60-90, peak twist between them 35-50. Thrusts: chest 70-110. Every blow, overheads and
   hammers included, turns the chest at least 45 deg or pitches it at least 40.
6. The weapon trails the chest by 110-170 deg at the start of the strike and ends 40-60 past it.
7. The free arm moves at least a third of an arm length the opposite way during the strike.

**Timing**
8. Strike 4-7 frames. Warn 0.55 s or more for a quick blow, 0.8 heavy, 1.1 for anything that cannot be blocked.
9. A wind up creeps: 0.3 studs of sink and 8-15 deg of turn across the hold. No main joint under 24 deg/s for more than 0.25 s,
   except one named delayed attack per boss, which still trembles and sinks.
10. Moving hold after the hit 0.2-0.3 s, sinking. Inside a string the next wind up starts from that pose; no return to guard.
11. Delays: +0.3 to +0.6 s, never more than one in three attacks, and always with its own small tell (glint, breath, foot drag).

**Travel**
12. Every melee attack moves at least 0.4 H. Lunges 1-2 H. Each boss has two closers of 2-4 H (scaled to the target) and one
    move that leaves (back or side 1-2 H).
13. Plant the front foot on the hit frame; the back foot drags or leaves the floor. Carry 10% past and settle.

**Between attacks**
14. Phase 1: next movement starts 0.3-0.8 s after the recovery mark. Phase 2: 0-0.4 s. One true rest of 1.2-1.8 s every 12-18 s,
    used for a readable taunt or salute.
15. Never stand in combat. Strafe at walk or faster, with 1 in 4 chance of a quick side or back hop of 0.8-1.5 H. Zero `stand`
    in `waiting`. Run in when the target is more than `hold + 4` away.
16. Turning on the spot steps the feet (a turn clip), never a pivot under idle.

**Secondary**
17. Idle: hips shift 0.15 studs, chest 3 deg, weapon tip wanders 0.3 studs, one head or grip gesture every 4-6 s.
18. Cloak and tabard lag the chest by 4-8 frames and overshoot on stops; flare them on every leap and turn over 90 deg.
19. Effects follow the body: trail on the blade, 3 afterimages on any travel over 6 studs, a ground mark or dust on each plant.

## 5. Aurel, two phases: proposed moves

Aurel keeps his look, estoc, seat, crown and mantle. The Igris feeling is a proposal from memory and from the owner's words, not
from research: a silent knight who salutes, fights with perfect form, then stops being polite. Our version: the Tide Steward's
shadow is black water. Phase 1 is form. Phase 2 (50%) is **the Black Tide**.

Reach is from his middle at the hit; estoc about 12.9 with the arm straight and more (check after the reach fix). Answers: P
perfect block, B block, D roll, J jump. "Open" is the punish window after the last hit.

### Choosing and moving

| Range | He does |
|---|---|
| over 24 | `spring_tide` or `ebb` within 0.3 s |
| 14-24 | `ebb`, `spring_tide`, or run in |
| under 14 | strings; circle at 7 studs/s between them |
| you behind him | `backwash` |
| you heal | `measure` thrown at once (at most every 12 s) |

Between attacks: crossing side steps round you, point low and dragging, left hand open; every 3rd wait a side hop of 10.

### Phase 1: Form (both hands)

| Move | Warn, strikes | Length | Travel | Floor shape | Answer | Open | The body |
|---|---|---|---|---|---|---|---|
| `measure` (keep) | 0.73; 0.83 | 1.8 | 6, scales to 10 | strip 16 x 3.6 | P B D side | 0.8 | point to eye, chest back 50, one line from back heel to tip, hand behind flung back |
| `three_tides` | 0.65; 0.75, 1.25, 1.90 | 2.9 | 3, 3, 5 | cone 13 (45), cone 13 (115), strip 15 | P each; D cannot leave | 1.0 | thrust, hips reverse into flat cut, spin step into thrust |
| `neap` (branch of tides) | third held +0.45 | 3.3 | same | same | wait | 1.0 | third wind up: he lowers the point and it creeps back |
| `ebb` (bigger) | 0.90; 1.05 | 2.3 | back 6, then up to 28 | strip 30 x 4 | D side | 1.3 | long leap back, lands low, one lunge along the floor, mantle flat behind |
| `spring_tide` (new closer) | 0.80; 1.25 | 2.4 | leap to target, 12-32, height 7 | circle 6 at landing, then ring to 11 | D late, J the ring | 1.4 | turns over once in the air, estoc point down, lands on one knee |
| `undertow` (keep, longer) | 0.87; 0.97, 1.55 | 2.6 | 6 | cone 12 (80) then strip 14 | P late, D side | 1.1 | scrape, rising cut that turns him fully, falling thrust |
| `backwash` (new) | 0.55; 0.62 | 1.5 | pivot, hop 8 back | circle 10 | B D | 0.9 | reverses grip, sweeps blind behind, hops to range |
| `high_water` (keep) | 0.90; 1.05 (held 1.45) | 2.5 | 7 | circle 7 ahead | D on the drop, breaks guard | 1.5 | estoc straight up with arms straight, chest arched, then folds to the floor |
| `riposte` (keep) | 0.45; 0.55 | 1.3 | 3 | strip 14 | P B | 0.8 | after his parry |

### Phase change (about 3.5 s, safe, skippable after once)

He salutes, lets the crown fall (existing `roar2` marks), plants the estoc. Black water spreads from the point to radius 20,
rises up his legs and breaks over him with the helm (`burst1`). He lifts the blade in one hand: shadow runs along it. This is
the one long stillness of the fight.

### Phase 2: the Black Tide (one hand, left hand commands the water)

Every estoc cut leaves a **wake**: a black copy of the blade path that strikes again 0.55 s later on the same floor shape at half
damage. Only moves marked (wake) do this, and the floor mark shows it.

| Move | Warn, strikes | Length | Travel | Floor shape | Answer | Open | The body |
|---|---|---|---|---|---|---|---|
| `measure_drowned` (wake) | 0.60; 0.70, 1.25 | 1.6 | 12 | strip 18 x 4 | P, then step out | 0.6 | thrust goes clean through you and past |
| `tide_step` (new closer) | 0.70; 1.05 | 1.7 | sinks, `blink` behind you | circle 5 shows where he rises, cone 13 (90) | D away, P on time | 0.7 | drops into his own shadow, rises already swinging |
| `five_tides` (wake on 5th) | 0.55; 0.65, 1.05, 1.45, 2.05, 2.90 | 3.9 | 3, 3, 4, 8, 6 | cones, strip, circle 8 | P each; 4th is delayed | 1.5 | cut, back cut, thrust, leaping turn, overhead |
| `black_estoc` (new) | 0.95; 1.10 | 2.2 | 2 | cone 24 (80) | J, or D in | 1.3 | shadow doubles the blade's length, one flat cut from full wind up |
| `court_in_session` (new) | 1.20; 1.40, 1.75, 2.10 | 3.0 | none, he points | 3 strips 40 x 4 through you, from 3 shades at the edge | D between, in order | 1.0 | left arm out; drowned stewards rise and lunge as shades |
| `flood_line` (new) | 0.90; 1.05, 1.75 | 2.6 | 0 | two rings out to 40, speed 30 | J, J | 1.4 | stabs the floor, twists, wrenches out |
| `rip_current` (new) | 0.80; 1.0, 1.2, 1.4, 1.95 | 3.2 | three dashes of 16 in a triangle round you, then in | 3 strips, then circle 6 | D each line; watch the last | 1.6 | leaves a shade at each corner, low flying thrusts |
| `ebb_drowned` (wake) | 0.75; 0.90, 1.45 | 2.1 | back 8, lunge to 36 | strip 38 x 4 | D side and stay out | 1.1 | as `ebb`, lower and faster |
| `high_water_crowned` (once below 25%, then every 25 s) | 1.50; 1.90, ring 2.20 | 4.0 | leap to the middle, height 14 | circle 12, ring to 45, zones 3 x radius 5 | run out, J ring | 2.5 | hangs, water gathers into one great blade, drives it down; kneels spent |

Links: any string may end in `tide_step` (30%) in phase 2 instead of its open window, never twice running. After
`court_in_session`, `flood_line` or `high_water_crowned` he always gives the window.

### Aura and sound

- **Look.** Near black ink blue with a thin cold teal edge (teal is magic in our palette). Smoke ribbons off the pauldrons and
  calves (rise 0.6-1.2 s), a 6 stud dark pool that follows his feet, black core trail on the estoc, 3 afterimages fading 0.25 s
  on travel over 6 studs. No bright bloom, nothing spills between lights.
- **Stages** (owner's spell list, dark set): antic water pulls inward, reversed whispers; cast metal scrape; travel low rush;
  impact sub bass thump and spray; sustain quiet drone in phase 2; tail dripping and a ring.
- **Shades** are his own rig in one dark transparent material playing his own clips: no new models.

### What it needs

| Need | Where |
|---|---|
| reach gate and rebuilt hit poses | `clips_aurel.py`, `pose_biped.py` |
| longer travel with `reach` steps, `blink`, rings, zones | rows in `Data/BossFights.luau`; `blink` and `zones` already exist there |
| a link that always may follow (not only after a parry) | `Rules/BossFight.luau` `follow` |
| no `stand`, earlier run, side hops, turn clip | `BossFight.waiting`, `Enemy.hunt`, `MobClip` |
| wake strikes, shades, aura, afterimages | strikes rows, `MobView`, a client effect module |

Order of work: 1) reach fix on all boss hit poses; 2) pauses and waiting; 3) travel and links; 4) live wind ups and idles;
5) phase 2 moves and aura. Steps 1 and 2 need no new clips designed, only retargeted keys and rows.
