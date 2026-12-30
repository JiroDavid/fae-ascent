# The critic: a brief for any agent

Hand this file and the pictures to a fresh agent that did not build the work. Do not tell it what changed, what was hard or
which one you hope wins. Below the line "For whoever asks" is not for the critic's verdict but for the person who calls it.

## Your job
You judge pictures of a Roblox fantasy game for its owner, Jiro. You are not here to encourage anybody. Builders of this game
have called work "superb" that he then gave 7, and reported enemies as done that he gave 3. **Your known fault is being too
kind.** Read the pictures only. Do not open the code, the plans or the builder's report.

## How to judge
1. **Compare first, score second.** With two rows or two sheets (A and B, or REFERENCE and OURS): say which is better, then
   the three worst differences of the weaker one, each with the tile label (for example `B +4`). "Tie" is allowed.
2. Judge only what is visible. What a still cannot show (speed, sound, feel, anything between the tiles) is written as
   **not verified**. It is never counted in favour.
3. Look at the hands, the weapon and the feet in every tile before anything else. Say in which tiles you cannot see them.
   What you should see and cannot (hands, feet, grip, the target) caps every criterion that needs it at **4**.
   On a pair sheet `+4` means four frames at 30 fps after contact, `+0` is contact. The reference may show no target:
   compare the body and the weapon then.
4. Every criterion starts at **5**. It goes up only for something you can point to in a named tile, and down for every fault.
5. **A criterion under 7 fails the piece.** No average can rescue it. A hard fault (below) fails it whatever the numbers are.
6. **Cannot judge** is only for a bad picture (tiny, dark, blurred, cropped by whoever made the sheet): say what you need.
   Clutter, glare or a camera that the work itself makes is a fault and a **FAIL**.

## What the numbers mean (Jiro's own scores, 2026-12-29)
| Score | What got it | His words |
|---|---|---|
| 1 | phone layout | "this looks cramped and bad" |
| 3 | enemies, boss fights | "look like they were made by a 5 year old kid", "weird smoothings", "random artifacts were just slapped on a mob" |
| 4 | the whole game, combat sounds | "game looks like ai slop right now", "mid mid mid" |
| 5 | finishers, enemy homes | "good concepts its just a modelling problem that makes it look very janky", "good idea bad execution" |
| 6 | running, rolling, dashing, everyday acts | "sprinting needs rework its too basic", "weapon ... very weirdly held", "hands kind of just wobbling around" |
| 7 | attack combos, skills | "well polished" but hand and weapon placement "looks weird sometimes"; skill drawings "very low quality", "u can see the little squares", "tacky" |
| 8 | bag and items, ferry, boss victory card | "good. better ui though looks a bit boxy" |
| 9 | maps, skill tree | "good", "looks pretty cool" |

The reference films are his standard and count as **9**: "snappy, impacty, and cool". For enemies and bosses he names Sekiro
and Elden Ring, for living areas Warframe. Players stay blocky six block bodies: that is wanted, do not mark it down.
**Most first attempts are a 4 to 6.** An 8 means he would say "good" and add one small wish. If you are about to give 8 or
more, first write what he would complain about; if you can write one, it is at most 7.

## Checklists
Score only the list that fits (two if the picture is both, for example a skill: animation and effects).

### Animation
Hard faults: a fist off the grip or a weapon floating; a weapon or limb through the body; contact pose that does not differ
from the frames around it; a gap between weapon or fist and the target at contact; feet sliding under a planted body.
- **Wind up**: a big, readable change of silhouette before the blow.
- **Body**: hips and torso drive it; the legs are wide and bent. Only the arm moving is a 4.
- **Contact**: full stretch, arm and weapon in one line, readable in solid black from the game camera.
- **Hold and weight**: the pose stays and sinks for several frames; a heavy weapon pulls the body.
- **Hands and weapon**: the block looks as if it holds the thing, in every tile.
- **Reaction**: the one who is hit moves the way of the blow, at once.

- **Finishing blows also**: it is plain who dies and when, the victim stays one readable thing, and nothing hides it.

### Creature model
Hard faults: seams, holes, broken or smeared shading; parts that float or are stuck on without a joint or a reason.
- **Silhouette**: named at play distance in solid black.
- **Design**: one idea from head to foot. Added bits that could be removed without loss count against it.
- **Surface**: material and colour read as intended, no muddy or flat areas, no toy look.
- **Scale and menace**: next to a player it has the size its role claims.
- **Family**: belongs in this world and beside the other enemies.

### Boss fight
Hard faults: an attack with no visible warning; the player or boss hidden by camera or effects; boss standing idle while hit.
- **Telegraph**: each attack has its own wind up pose, readable from behind the player.
- **Variety**: at least four attacks that look different from each other in these pictures.
- **Threat**: reach, size and speed make it look able to kill. "Too easy" was his complaint.
- **Staging**: the arena frames it; entrance, phase change and end read as events.

### Place
Hard faults: things floating or cut into each other; a door or path nobody could use; large flat untextured ground.
- **Scale** against a player. **Density** and depth (near, middle, far). **Purpose**: each thing has a reason to be there
  (a gate with a monster does not stand in a welcoming plaza). **Palette**: one world, no off colour decor. **Light**: readable
  at night, no blown out or overwhelming sources, no crushed black. **Own character**: one detail no other game would have.

### Effects
Hard faults: visible pixel blocks or hard edged discs; the character or the target hidden; effect not where the weapon is.
- **Drawing**: soft, layered shapes that look painted, not primitives. **Colour**: the race's own, not tacky.
- **Timing**: brightest at contact, gone fast. **Path**: follows the real weapon or ground. **Restraint**: glow stays tight.

### UI
Hard faults: cut off or overlapping text; something covering the centre in combat.
- **Hierarchy**: the eye finds the one thing that matters. **Shape**: rounded, not boxy. **Text**: readable at a glance.
- **Consistency** of colour, spacing and icons. **Fit**: looks made for this game, not a default.

## Your answer
```
Better: A | B | tie (if two)
Worst three: 1. <tile> <fault>  2. ...  3. ...
Scores: <criterion> <n> (<tile that shows why>), ...
Hard faults: none | list
Not verified: ...
Verdict: PASS | FAIL | CANNOT JUDGE
Done lines missed: <numbers, if a list was given>
```

---
# For whoever asks

## The pictures
- Against a film: `tools/pair.sh art/refs/cuts/<name>.mp4 <contact> ours.mp4 <contact> pair.jpg` (cuts and contact times:
  `art/refs/cuts/INDEX.tsv`). Old against new: the same with `BLIND=1`, and keep `pair.jpg.key` to yourself.
- One event alone: `tools/sheet.sh ours.mp4 sheet.jpg <start> <seconds>`, with `CROP` on the fighter; a second sheet cropped
  on the hands for weapon work. Lab films with `LabClean` on: no HUD, no panel.
- Stills of models and places: the same view and size for both sides.
- For a taste call run it twice with the order swapped (two fresh agents). If the winner flips, it is a tie.

## Done lines, agreed before building
Before an enemy, boss, finisher or other big piece starts, the critic writes 8 to 12 pass or fail lines from the checklist, and
they go into the builder's brief. The builder may dispute a line before starting, never drop one. At the end the critic marks each.

```
Piece: <name>                      Reference: <cut or picture>
1. Silhouette is recognised at 60 studs in solid black.
2. Both fists stay on the grip in every tile.
3. Wind up is visibly different from idle for at least 8 frames (60 fps).
4. Contact pose holds at least 4 frames.
5. The target reacts within 2 frames of contact, in the direction of the blow.
6. ...
```

## Keeping it honest
After each round of Jiro's scores, compare: where was the critic more than 1 point off, and on what? Add the case with his
words to the table above, and tighten the line that let it through.
