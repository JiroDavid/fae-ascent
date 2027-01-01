# Katana spec (Umbral), 2027-01-01

Labels: **computed** = numbers worked out from our clip data or the R6 geometry in scratch scripts; **seen** = frames I stepped through; **read** = a written source; **guess** = design choice.
Nothing in the repo was changed except this file.

## 0. Conventions
- Weapon space (from the brief and `night_blades.py`): hand at 0, tip -Z, sharp edge +Y, spine -Y. The mesh curves toward the spine (tip at kit x -0.59), tsuba at Z -0.66, kashira at about Z +1.0.
- Torso space: hand = (right, up, forward) in studs from the torso centre. Shoulders at (+-1.5, 0.5, 0). A fist can be 0.95 to 2.0 studs from its shoulder (`hold6.py`).
- Blade and edge: azimuth / elevation in degrees, torso-relative, **+ azimuth = his left** (same as the `flow_gate.py` contact line).
- Torso yaw: + = chest turned to his left. World azimuth = torso yaw + blade azimuth.
- Frames are 60 fps. 6 f = 100 ms.

## 1. Ranked faults in ours

### 1. The sword sits upside down in the fist (computed, the main "weird hold")
In a correct sword grip the edge is on the knuckle side. On a block arm that means: **the edge, taken at right angles to the blade, points the same way the arm points (away from the shoulder)**. Score = dot(edge, that direction): +1 right, -1 upside down.

| Current `Clips6Umbral.luau` | score |
|---|---|
| idle f0 / f90 | -1.00 / -0.72 |
| f0 of m1_1..m1_5 | -0.98, -1.00, -0.96, -0.98, -0.98 |
| contacts | -0.33, -0.84, -0.71, -0.67 and -0.29, -0.39 |

`measure_edges.py katana` on the same file: edge against swing 165, 169, 166, 160, 174 degrees at the combo hits (180 = pure spine), and q, e, c, x, air2 are 157 to 179.

Cause (read in code, checked numerically): `angles()` in `hold6.py` leaves the weapon's +Y on the arm's +Y, which is toward the shoulder. `rolled()` may only roll +-90 from there, so **flipping the sign of `rolled()` is not enough**. The existing `katana-try` clips (sign flipped) still score -0.88 to -1.00 at most rest frames and only -0.07 to -0.13 at several contacts.

Tested fix (scratch copy, starting from `be64eb1~1`): roll the weapon a constant 180 (`won = won @ rz(pi)`) before `rolled()`, and use `np.arctan2(-x, y)` for the katana. Result on m1: score +0.67 to +1.00 at every rest and key frame (two contacts lower: +0.10, +0.29, +0.33), and edge-against-swing at hits becomes **15, 11, 14, 20, 6 degrees** (61 on the m1_4 thrust). Nothing was looked at in Studio. Idle and abilities need the same roll; only m1 was tried.

### 2. It is a one-handed moveset with the left hand dragged onto the handle (read + computed)
`night_katana.py` is titled "Umbral's one handed katana": stance right side ahead, point low outside the front knee, left hand on the saya, free arm thrown back in the cuts. The regrip added two hands at runtime without changing the poses (`Body6.hold`, grip weight per frame).
- Contacts of m1_1 and m1_5 have grip weight 0.42 and 0.48: the left arm is blended halfway and the left fist is **2.4 to 2.5 studs off the handle on the hit frame**.
- m1_3 f0: weight 0.58, 1.5 studs off.
- Grip weight must be 1 or 0, changing over 2 f, never resting between.

### 3. The guard is not a guard (computed)
Idle: right fist at (0.8, -0.4, +0.8), off to the right; blade 30 degrees to his right, **pointing down 12**, edge up (47). A middle guard has the hands on the centre line, the tip rising to throat height, edge down (read: Wikipedia chudan, toyamaryu.org).

### 4. Blade not in line with the arm on the blow (computed)
Arm-to-blade angle at contact: m1_2 66, m1_4 79 and 68, m1_3 58. The pilot target is about 25 or less; the table below keeps 23 to 46, which is what two hands on a centred handle allow.

### 5. The hand still works too hard (computed)
m1_5 turns the blade 995 degrees in the fist, up to 56 a frame (810 with the fix). Skills 850 to 3568. Keep the roll to the arm; handle roll under 10 degrees a frame and only during wind-up.

### 6. The preview lies about the shape (read)
The stand-in katana in `night_katana_look.py` curves toward **+Y** (segments y 0, +0.07, +0.2). The real mesh curves toward **-Y**. Previews therefore show an upside-down sword as if it were right. Make the offsets 0, -0.07, -0.2.

What is already right: right hand next to the tsuba, left hand toward the pommel, handle long enough for two.

## 2. Grip spec in R6

Real grip (read): right hand just under the tsuba, left at the very end; one fist between them (kendo club guide) or as far apart as the handle allows (SMAA iaido). Little and ring fingers firm, others light. V of thumb and forefinger in line with the spine on both hands. Wrists cocked toward the thumbs, so the tsuka lies diagonally across the palm. In a downward cut the heels of the hands press over the top of the tsuka; the left supplies the pull, the right steers the edge.

| Item | R6 value |
|---|---|
| Right fist | weapon origin, about 0.16 under the tsuba |
| Left fist | `two = 0.75` (+Z 0.75). A 1 stud wide block overlaps the right by 0.25. That is unavoidable; there is no visible gap in R6 |
| Arm-to-blade angle | rest 55 to 70, contact 20 to 45, hard limits 20 to 105 |
| Edge at rest | base roll 180 from current (fault 1), then rolled up to 75 more so the edge faces **world down** |
| Edge in a cut | faces tip velocity within 25 degrees; the spine never leads |
| Tip against hands | the tip **trails** the arm through every cut. It may catch up at the end, never pass 20 degrees short of the arm line |

Why the roll toward down: a block fist has no knuckles, so the viewer reads the edge from the blade's curve against gravity and the swing, not from the hand.

### Where two hands are impossible
Both arms are rigid and the shoulders are 3 studs apart, so both fists reach the handle only when the right fist is near the centre: **right <= about 0.4, up <= about 0.8, forward 0.7 to 1.35**.

| Position | Hands | What to do |
|---|---|---|
| chudan, contacts, thrust, low finish | two | grip 1 |
| hasso, high wind-up at the right shoulder | one (left misses by 0.4 to 0.7) | left hand in front of the chest on the centre line; it meets the handle on the way down |
| jodan overhead | one, or two only squashed to (0, 0.8, 0.8) in front of the face | raise one-handed to (0.4, 1.4, 0.9); the head block is in the way of a centred high grip |
| waki (blade hidden behind right hip) | one (misses 0.66) | left on the saya mouth |
| end of a rising cut high right | one (misses 1.2) | left thrown back and down, as the counterline |
| iai draw, noto | one | left works the saya |

## 3. Guard

**Chudan (idle and combo home).** Hand (0.1, -0.1, 1.15). Blade 0 / +25 (tip at throat height of an equal opponent). Edge straight down: roll the handle about 50 past the anatomical default. Grip 1. Arm-to-blade 66. Right foot half a step ahead, left heel light, feet about one stud apart, both toes near forward (left no more than 20 out, not the current 42). Torso yaw 0 to +10, lean 5, hips drop 0.25. Breath: tip moves 0.1 studs, 2 s period; no lifting the blade to look at it while in combat.

Other guards, for idles and wind-ups (read unless marked):

| Guard | Hands | Blade | Edge | Feet |
|---|---|---|---|---|
| Jodan | above forehead | back and up about 45 | up, facing the enemy | left forward (kendo hidari) or right |
| Hasso | in front of right shoulder, guard about mouth to ear height | near vertical, tipped slightly back | forward | left forward |
| Waki | right hip, body turned about 45 | behind him, low, length hidden | down-forward (guess for the angle) | left forward |
| Gedan | as chudan | tip at knee height | down | as chudan |
| Iai | left hand on saya mouth, thumb on the guard; right hand loose near the tsuka | sheathed at left hip | up in the saya | right forward |

## 4. What the footage shows (seen, 30 fps sources unless noted)

| Clip | Measured |
|---|---|
| Two-hand cut, bokken kumitachi (`wk-ThuWZpaE`, side view) | chudan to top 24 f, top hold about 10 f, cut 12 f, then still 22 f or more. Hips drive forward as the blade starts down; it ends with arms long at stomach height in a deep split stance |
| Draw cut rising (`-DtwMYIyZn0`) | hands move to contact 18 f; arm ends high and out on a straight line, held 20 f; left hand stays at the hip. Then two hands to overhead in 8 f, hold 12 f, vertical cut 16 f |
| Draw cut rising (`U9KztTgoKXI`) | visible blade burst to full extension about 14 f, held to the end of the clip |
| Tameshigiri sequence (`e4eowxKpNlA`, appears slowed) | between cuts the hands stay near shoulder or hip while the tip drops below them and circles behind. The edge is turned over by the **arms** taking the blade round, not by twisting the handle |
| One-hand draw (`HErQRdeOBi0`, slow motion) | the wind-up carries the hand above the head with the blade hanging behind, below the hand, before the diagonal comes down |

Shape to copy: wind-up 2 to 3 times the strike, strike 10 to 14 f real (5 to 6 f in game), then a dead hold.

### Cut mechanics (read + seen; degrees are guesses)
| Cut | Wind-up | Path and edge | Body |
|---|---|---|---|
| Shomen | jodan | straight down the centre, edge down | hips forward, front foot lands on contact |
| Kesa | right shoulder / hasso | high right to low left, edge on the diagonal, finishes past the centre line at the left hip | hips turn left, lead the hands |
| Gyaku kesa | low left, tip behind | low left to high right, hands rise first, tip trails below | hips turn right and rise |
| Kiri-age | low, either side | as gyaku kesa, steeper | legs extend |
| Yoko / do | hands at the side, blade back | level at waist, flat of blade horizontal, edge leading | full hip turn, knees stay low |
| Tsuki | hands drawn to the hip | point straight in, edge down or flat sideways (hira-zuki) | rear leg drives, no torso turn at the end |
| Nukitsuke | left thumb breaks the seal, saya pulled back | edge turns from up to the cut plane in the last third of the draw | chest squares then opens as the left hand pulls the saya |

**Turning the edge between a down and a rising cut (kaeshi):** at the bottom, keep the handle still in the fist. Over 6 to 8 f bring the hands in close, let the tip keep swinging behind, and roll the **arm block** about its length so the knuckle side now faces the new direction. The handle may roll in the hand at most about 45 here, never a spin.

## 5. Draw and sheathe
Draw: left hand to the saya mouth, thumb on the tsuba; right hand takes the tsuka from below-side; body sinks; right drives the hilt **toward the target first** while left pulls the saya back (sayabiki); the last third whips the tip out. Never lift the sword straight up out of the scabbard.
Noto (read, not seen): left thumb and forefinger form a collar round the mouth; bring the **spine** onto the left hand near the habaki with the blade level; run it forward along the hand until the point drops in, edge up; slide home while the left brings the saya to meet it. Eyes stay forward. In game: 24 f, slow to the drop, fast last 4 f, click on the last frame, guard snaps in.

## 6. Five hit combo

Design (guess, built on the above): each hit starts where the last one ended. Kesa down, back up the same line, wide level cut, thrust, big overhead and sheathe. Keys are (hand r,u,f) / blade az,el / edge az,el / grip. Arm-to-blade and reach were computed for these poses; paths between keys were not animated. Hips lead the hands by 3 f. No key may be interpolated through the body: check the in-betweens.

### Hit 1, kesa (contact f13, next from f24)
| f | hand | blade | edge | grip | torso yaw | hips and feet |
|---|---|---|---|---|---|---|
| 0 | (0.1,-0.1,1.15) | 0,+25 | down | 2 hands | 0 | chudan |
| 7 | (0.9,0.9,1.0) | -150,+65 | 30,+25 | 1 | -35 | weight to rear leg, sink 0.2 |
| 9 | same, drifts back 0.1 | -160,+55 | 35,+30 | 1 | -40 | hips start left |
| 13 | (0.2,0.1,1.3) | 15,-5 | 106,-16 | 2 | +10 | front (right) foot lands, travel 1.8 |
| 15 | (0,-0.3,1.0) | 30,-50 | 85,+25 | 2 | +35 | deep, front knee |
| 24 | hold, creep 5 degrees | | | 2 | +38 | still |

### Hit 2, gyaku kesa (contact f12, next from f24). Leads from hit 1: the tip is already low left
| f | hand | blade | edge | grip | torso yaw | hips and feet |
|---|---|---|---|---|---|---|
| 0 | hit 1 end | | | 2 | +38 | |
| 6 | (0,-0.3,0.9) | 100,-45 | 25,+10, rolling to the rise | 2 | +55 | coil, sink 0.3 (the kaeshi) |
| 12 | (0.3,0.1,1.3) | 65,-22 | -17,+18 | 1 from f10 | -40 | left foot passes forward, rise; travel 1.6 |
| 16 | (0.9,1.1,1.1) | 60,0 | -30,+43 | 1 | -100 | tall, left arm back and down |
| 24 | hold | | | 1 | -102 | one line from rear toe to tip |

### Hit 3, level cut (yoko) (contact f18, next from f32). Leads from hit 2: the hands drop from high right to the right side, already coiled
| f | hand | blade | edge | grip | torso yaw | hips and feet |
|---|---|---|---|---|---|---|
| 0 | hit 2 end | | | 1 | -100 | |
| 10 | (0.9,0.3,1.1) | -70,+5 | 20,-8 | 2 from f8 | -120 | blade trails behind him, level; knees bend, weight right |
| 18 | (0.2,0.1,1.3) | 5,0 | 95,-19 | 2 | 0 | left foot steps through, low horse stance, travel 2.0 |
| 21 | (-0.1,0.1,1.1) | 35,-3 | 120,-24 | 2 | +70 | follow-through to his left |
| 32 | hold | | | 2 | +72 | |

Hips start at f11, three frames ahead of the hands. A full spin is not used here: after hit 2 he is already wound to the right, and spinning further right would sweep the blade the wrong way for this edge.

### Hit 4, thrust (contact f14, next from f28). Leads from hit 3: pull the hands straight back from the left end
| f | hand | blade | edge | grip | torso yaw | hips and feet |
|---|---|---|---|---|---|---|
| 0 | hit 3 end | | | 2 | +72 | |
| 7 | (0.5,-0.1,0.75) | 10,+3 | 98,-37 | 2 | -15 | hilt to right hip, sink, rear leg loaded |
| 11 | hold (the tell) | | | 2 | -18 | still |
| 14 | (0.4,0.3,1.6) | 0,0 | 90,-10 (flat, hira-zuki) | 2 | 0 | long lunge, travel 3.0, blade in one line |
| 28 | hold, draws back 0.15 | | | 2 | 0 | |

### Hit 5, overhead and noto (contact f27, cancel f44, click f76)
| f | hand | blade | edge | grip | torso yaw | hips and feet |
|---|---|---|---|---|---|---|
| 0 | hit 4 end | | | 2 | 0 | |
| 14 | (0.4,1.4,0.9) | 180,+35 | 57,+38 | 1 | -10 | rise on the rear leg, chest arched back |
| 22 | hold at top, tip sinks 10 | 180,+25 | | 1 | -10 | silence before the drop |
| 27 | (0.2,0.2,1.35) | 20,+5 | 105,-30 | 2 from f25 | +5 | drop 0.8 studs, front foot stamps |
| 29 | (0.2,-0.4,1.05) | 15,-30 | 108,-5 | 2 | +10 | deepest pose |
| 44 | hold | | | 2 | +10 | zanshin |
| 52 | (1.0,-0.6,1.0) | -40,-30 | down | 1 | 0 | flick the blade out to the right (chiburui) |
| 66 | at saya mouth, left side | 150,-5 | up | 1 | +20 | rises slowly |
| 76 | home in the saya | sheathed | up | N | +15 | click; delayed hit effect lands here |
| 90 | back to chudan | | | 2 | 0 | |

Damage can stay on f27; a second, effect-only burst on the click is the anime part.

### Air and ability note
For a finisher or ability, use the iai version: 12 f sink with hand on the tsuka, 20 f still, 4 f draw across the dash, 30 f pose with back to the target, noto, cuts appear on the click.

## 7. What good anime and game combos add
From `docs/combat/motion/katana.md` (Gnymut, measured there by eye, not re-checked): wind-up 10 to 18 f, strike 3 to 6 f, hold 4 to 10 times the strike, and every hit a different plane and body height. From this pass (guess): one still "tell" before the fastest hit (hit 4), smear on strike frames only, the trail drawn where the edge actually went, hit stop 4 f on 1 to 4 and 7 f on 5, and the sheathe click as the last beat.

## 8. Sources
Read:
- https://www.smaa-hq.com/articles/article/te-no-uchi-gripping-the-sword-in-muso-jikiden-eishin-ryu-iaido (grip, what each hand does)
- https://main--kendoclub.netlify.app/resources/parts-of-a-shinai-and-how-to-hold-it (fist gap, V lines)
- https://toyamaryu.org/kihon_fundamentals_kamae.htm (guards, edge directions; battodo, not kendo)
- https://toyamaryu.org/Tameshigiri_Basics.htm (kesa and gyaku kesa pairing)
- https://en.wikipedia.org/wiki/Ch%C5%ABdan-no-kamae , /J%C5%8Ddan-no-kamae , /Hass%C5%8D-no-kamae , /Waki-gamae
- Search summaries only (page not opened): noto description on a scanned iaido manual at scribd.com/doc/232688767; https://kendojidai.com/2022/09/05/tenouchi-and-sae-higashi-yoshimi (left little finger)

Video, in `/mnt/e/Roblox Games/anime-refs/2027-01-01/` (YouTube ids): `wk-ThuWZpaE`, `-DtwMYIyZn0`, `U9KztTgoKXI`, `e4eowxKpNlA`, `HErQRdeOBi0`. Ours: `art/out/work/grip-2027-01-01/katana.mp4`.

Gaps: most teaching videos (kendo tenouchi, noto, five-guard demonstrations) returned HTTP 403 and were **not seen**. The seen clips are small or distant, so hand detail on the tsuka comes from text, not footage. Yoko and tsuki were not measured on video; their timings are guesses.

## 9. What the first redraw got wrong (measured against Jiro's oriental sword mocap, 2027-01-01)
Method and code: `art/combat/r6/races6/katana_two.py` (rows, the edge follows the swing by itself, check, film, export).
- Two hands only to the contact. After it the left lets go, the sword arm is straight and the body turns on behind it. Glued hands fold both arms and stop the swing short.
- The free arm goes straight back out of its shoulder, against the blade. Thrown towards the camera it hides the body.
- Feet 1.7 to 2.1 studs ahead and behind, hips 1.2 to 1.6 down. Every hit has its own height: deep split, tallest reach, deeper split, long thrust, leap.
- The finished pose is held: cancels at 22, 23, 29, 35, 46 frames (were 17, 19, 24, 30, 42), damage raised by the same share.
- Seen in Play. Still weak: from behind, the thrust is partly hidden by the body.
