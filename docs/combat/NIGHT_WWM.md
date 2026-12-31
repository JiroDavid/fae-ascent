# Where Winds Meet: what to take (2026-12-31, research only, no code changed)

## What was seen
Frames of `anime-refs/2026-12-31/2bNTWL6jE6U.mp4`: overview sheets and 15 fps strips in `art/out/work/night31/wwm/`.
It is a move showcase with no enemy. Hit stop, hit reactions, camera work in a fight and finishers are **not** visible there.
Timings below are read from 10 to 15 fps strips, so they are rough. Web notes are reviews and guides, not footage.

- **Idle and stance:** never square. Weight on one leg, weapon tip resting on or near the floor, or the pole planted upright.
- **A sword cut:** coil about 0.3 s (hips turned away, back shown to us), the blade crosses in 1 to 2 frames at 15 fps (about 0.1 s),
  then a low deep lunge with the free arm thrown back, **held 0.3 to 0.4 s**. The next coil starts from that held pose.
- **Spear:** very wide stance, a twirl behind the back, then a long level line held 0.4 s or more.
- **Dual blades:** both blades cross over the head, one big crossed crescent, land in a deep lunge with the arms uneven.
- **Umbrella:** the silhouette changes: closed it thrusts like a lance, open it is pushed out at arm's length and spins for about 1 s,
  then closes and rolls onto the shoulder. **Fan:** small wrist moves, big flying shapes.
- **Trails:** torn ink brush strokes, pale with dark edges, very wide, gone in about 0.4 s. Not neon bands.
- **Parry demo (7:26 on):** the weapon snaps level across the body at shoulder height in about 0.2 s, weight back, and stays.

From the web: a perfect dodge gives a short slow motion and a free punish (off in PvP and the hardest mode); glint colour says deflect
or dodge; deflects wear down a bar that leads to an execution. Lightness skills: wall run, air dash, glide. Reviews complain that its
camera loses the fight near walls and with lock on, so do not copy that. Blizzard of effects and systems is a common complaint too.

## Ten things, best gain for effort first

| # | Change | Where | Numbers | Gain / effort |
|---|---|---|---|---|
| 1 | **Strike, then hold.** Every basic cut lands in its lowest, longest pose and stays there. The next wind up leaves from that pose, no return to the ready pose between links. | `art/combat/r6/moves6.py`, `races6/*_combo.py`, `Data/ComboTimings.luau` | Blade crosses in 3 to 5 frames at 60 (heavy 6). Hold 10 to 16 frames (heavy 18 to 24). Coil 12 to 18. Last link hold 24. A click or dodge may still cut the hold at the move's `cancel`. | Very high / low |
| 2 | **Brush stroke ribbon.** Wider than the blade, torn tail, race hue with a darker outer lane, glow kept low. | `client/BladeTrail.luau` lanes | Outer lane reaches 1.2 times blade length (2.0 heavy). Life 0.3 s, finisher link 0.45 s. Fades from the guard end first. LightEmission 0.3 or less. | Very high / low |
| 3 | **Parry you can feel, three that build.** Guard snaps to a level brace, the attacker stops, each parry in the streak rings higher, third one drops the boss. | `Combat.client` `Blocked` handler, guard clips, `Sfx`, `Rules/Enemy` (owned by the boss rules helper) | Brace pose in 4 frames. Freeze 8 / 8 / 14 frames for parry 1 / 2 / 3 (`MobView.halt` is 0.16 s now). Pitch 1.0 / 1.12 / 1.26. Three small pips by the boss bar. `Enemy.PARRY` is 0.25 (four parries), brief wants 3, reset on being hit, and damage must add no boss poise. | Very high / low |
| 4 | **Perfect dodge.** A dodge started just before the blow leaves a ghost of the body and speeds the next cut. No world slow motion (other players share it). Keeps the parry streak. | `Rules/Dodge.luau`, server hit check, `Movement.client`, effect | Window: roll began 0.04 to 0.18 s before the hit. Ghost 0.35 s. Next 1.5 s: the combo opens at link 3, coil 30% shorter. Give 14 of the 28 stamina back. | High / medium |
| 5 | **Stances with character.** One ready pose per weapon, drawn when an enemy is near, weapon back on the back after. | `races6/*_home.py`, `moves6.py` HOME, `Body6` | Torso turned 25 to 40 degrees, feet 1.5 to 2 studs apart, one hand low. Breathing 3 s a cycle, 0.08 studs. Ready within 40 studs of an enemy, away 4 s after the last. | High / low to medium |
| 6 | **Attacks out of movement.** A cut out of a roll and one out of a sprint, so movement flows into the string. I found none by search in `Combat.client`. | `Data/ComboTimings` or `Moves`, `Combat.client`, server timing check | Dodge attack: press within 0.3 s after `Dodge.EXIT`, contact at 0.18 s, low rising cut, then joins at link 2. Sprint attack: 9 stud lunge, contact 0.28 s. Start with sword types. | High / medium |
| 7 | **The free arm and the spin.** Off hand always counterbalances (thrown back on the lunge, forward in the coil). Every string has one full turn, and the air attack spins again. | `races6/*_combo.py`, `*_air.py`, gate | Off arm swings at least 90 degrees between coil and hold. One 360 turn per string in 12 to 16 frames, with a 0.3 to 0.6 stud hop. | High / medium |
| 8 | **Open and close as moves** for umbrella and fan: two meshes, swapped on the clip's frame. Closed means thrusts and taps, open means sweeps, guard and throws. | `art/held_weapons.py` (`_open` pieces), `ItemModel`, a mark in the clip | Swap on 1 frame hidden by the fastest part of the swing. Open umbrella parry shows the canopy to the blow. Keep hitboxes on server data. | High for those two / medium |
| 9 | **The camera answers each cut.** A small jolt along the swing on a hit, a push in on the third parry. No new lock on. | `ShoulderCamera.punch` / `.push`, `Combat.client` | Light 0.4 degrees, heavy 1.2, along the cut. Third parry: push 1.5 studs for 0.5 s, fov -5. Off when `steady()`. Stop times in `Rules/Impact.luau` stay (2 to 4, 6 to 10, 9 to 12 frames). | Medium / low |
| 10 | **Lightness.** One air step per jump and a soft rolling landing. Wall run and glide later or never. | `Traversal`, `Movement.client`, `Rules/MoveCheck`, `races6/move_air.py` | Air dash 10 studs in 0.22 s, once until landing, 20 stamina. Falls over 20 studs end in a 0.3 s roll. | Medium / high |

Order for tonight: 1, 2 and 3 first, then 5 and 7 inside the new weapon clips.

## Look of our weapons
Ours, not theirs: **elven grace on Kyoto joinery**. Long leaf curves, the crescent and four point star, lacquer and cord wrapping, a
tassel in the race hue. Colours only from `PAL` in `art/held_weapons.py` (cream, gilt, red cloth, leather, steel, teal gem). Tiers as in
`HELD_WEAPONS.md`: wood thick with pegs and lashings, iron plain forged, fae gilt with tiny teal gems, and only those glow.
Avoid their signature looks: the turquoise paper umbrella with red leaves, the white ink fan, the thin court sword.
Lengths are tip from the hand in studs (body about 5 tall); today's greatsword tip is about 5.9. Proposals, not modelled.

- **Umbrella (Undra), "moon canopy":** 4.6. Eight ribs, each ending in a small leaf-shaped steel point, scalloped edge like a lily pad, not a
  round wagasa outline. Cream canopy with a red rim band and one gilt crescent off centre. Shaft ends in a hooked crescent grip; closed, the
  ribs form a spiral bud lance. Open diameter 3.8. Fae: teal gem at the cap, water drawn only by abilities.
- **Fan (Melodin), "song fan":** 2.4, open 150 degrees, radius 2.3. Ribs like harp strings with gaps between, leaves shaped as long feathers,
  cream with rose race-hue tassel and gilt guard sticks; the outer two sticks are blades. Pink comes from tassel and effects, checked against
  the Melodin pink, cream and gold rule.
- **Katana (Umbral):** 4.4, one hand. Shallow curve, willow-leaf point, crescent cut-out guard (tsuba), dark leather wrap, dark scabbard on the
  hip or back with a violet race-hue cord. Fae: a single gem in the guard, violet only in the trail.
- **Spear (shared):** total 8.5, tip 5.5 from the hand. Ash shaft with two cord grips, long leaf blade with two small swept crescent wings,
  short tassel under the head, pointed butt cap. The tassel is what makes twirls readable.
- **Dual blades (shared):** 4.2 each, a matched pair that is not identical: one with a dark wrap, one with a cream wrap, mirrored leaf curve,
  half-crescent guards that make a whole moon when crossed. Clearly swords, never daggers.
- **Light greatsword (Cindren, one hand):** 6.2 (blade about 5.0), 0.7 wide. Elven falchion line: narrow at the guard, swelling near the point,
  open slot down the spine, short upswept guard. Reads fast.
- **Heavy greatsword (Cindren, two hands):** 8.2 (blade about 6.2), 1.25 wide. Slab with a chipped-crescent notch below the point, thick spine,
  two-hand grip 2.0 long with a second wrapped hold on the ricasso, ring pommel. Fae: ember seam along the fuller only when attacking.

Longer meshes need `Looks.weapons[type].edge` moved with them (`tests/heldweapons.spec.luau` allows 1.2 studs); reach on the server is
separate data and should be checked at the same time.

## Sources
- https://blog.playstation.com/2025/09/25/how-where-winds-meets-wuxia-inspired-combat-turns-the-umbrella-into-a-weapon/
- https://allthings.how/how-deflection-works-in-where-winds-meet/
- https://www.g2a.com/news/game-spotlights/where-winds-meet-what-is-wuxia-style-combat/
- https://www.gamesradar.com/games/open-world/where-winds-meet-review/
