# Clip critic: the finished bosses

2026-12-30. Three weakest clips of each boss, judged from the 12 frame strips as CRITIC.md asks: pictures first, code read
only afterwards to name the numbers. Nothing was changed. All points below were repaired on 2026-12-30 (marked Done; the text is the critique as written,
so "was" numbers are the old ones). All degrees are offsets in the units of each boss's own
`art/mobs/clips_<boss>.py`; where a clip has no such number yet, the change is given as a target pose.

Not verified for all: speed, sound, feel, anything between the tiles. Not looked at: hit reactions other than those named,
guard, parry, rise, pinned, wake, sleep, most roars.

The fault they share: attacks are far better than everything between them. Idle and walk are nearly still pictures, and a
player sees those most.

## Vaelith

1. **`idle`** [Done], 0.00 to 3.20 s, all 24 tiles are the same picture. Only the sword tip and a few pixels of hip change.
   In `idle()`: hips sway .27 to .50 and bob .09 to .18 studs; waist pitch 3.8 to 7 degrees, waist yaw 3 to 9; neck yaw 2 to
   10 degrees; grip height swing .17 to .35, tip swing .14 to .32. Add one event: 1.9 to 2.3 s the head (`neck` roll)
   tips 16 degrees and rights itself.
2. **`walk`** [Done], 0.00 to 1.10 s: the legs step under a frozen chest, arm, sword and cloak. It reads as a figure slid along.
   In `gait()`, walk only: hips bob .16 to .30 studs; waist yaw 9 to 18 degrees and root yaw 8 to 14, opposite ways; grip
   travel .05 to .30 studs sideways and .12 to .35 up and down; `Cloak2` and `Cloak3` swing 12 and 20 degrees, a tenth of a
   loop late.
3. **`attack_backcut`** [Done], 0.37 to 0.75 s is the same wind up as `attack_sidecut`, tile for tile from the front. A player
   cannot tell the one that lunges from his left from the one that lunges from range.
   In `evade()`, backcut only, keys at 0.55 and 0.78 s: waist pitch +10 to -14 degrees (leaning back), grip height 4.3 to
   1.6, tip from level behind to 35 degrees down so it nearly touches the ground; hips .25 studs lower.

## The Antler King

1. **`idle`** [Done], 0.00 to 6.42 s: one silhouette. Only the crown rocks slightly and one hoof paws.
   In `gaits()/idle`: `Neck` yaw 11 to 24 degrees, `Head` yaw 15 to 30, `Head` roll 5 to 14, `Spine` pitch .9 to 3,
   breath height .04 to .20 studs. Once a loop, 3.0 to 4.2 s: `Head` roll to 25 degrees, hold 0.5 s, snap back in 0.1 s.
2. **`flinch`** [Done], 0.00 to 0.40 s: from the side nothing happens, from the front only the antler tip moves.
   In `hurts()`, key at frame 4: `at` (0, -.45, .22) to (0, -.95, .7); `Root` (1.5, 0, -1.5) to (5, 0, -7); `Neck`
   (8, 4, -5) to (20, 10, -16); `Head` (6, 3, -7) to (14, 8, -22).
3. **`attack_leap`** [Done], 0.28 to 0.85 s: the warning is a lowered head and a crouch, the same picture as `attack_charge`
   from 0.33 to 1.00 s. One asks the player to step aside, the other to get out from under him.
   Keys at 0.55 and 0.85 s (`crouch`): `Neck` -28 and -31 to +14 degrees, `Head` +8 to +16, `Root` pitch +3 to +12 (nose to
   the sky, haunches down), `Tail` -30 to +25. Leave the charge's head down.

## The Drowned Toll

1. **`idle`** [Done], 0.00 to 4.00 s: the bell and both hands hang in one place. It could be a still.
   In `idle_fn`: bell roll 5 to 13 degrees, pitch 8.5 to 11; height .42 to .9 studs; the two hands drift 1.0 stud up and
   down half a loop apart; fingers curl 20 to 45 degrees one after another; once a loop (2.2 to 2.8 s) the `tongue`
   swings 14 degrees each way.
2. **`walk`** [Done], 0.00 to 2.40 s: from the front it cannot be told from idle.
   `drift(0, -1, 9, 1)` to lean 18 (bell pitch about 29 degrees at the lip), height .45 to 1.0 studs at two beats a loop;
   the hands reach ahead 1.5 studs further and pull back in turn, half a loop apart.
3. **`attack_flick`** [Done], 0.15 to 0.55 s: the warning is one hand curling low beside the bell, near its idle place and half
   hidden against it in the front tiles.
   Key at 0.45 s: right hand to about (5.6, 10.6, -1.5), above the shoulder of the bell and clear of its outline; bell
   pitch -7 to -16 degrees, roll 3 to 13. Hold to 0.55 s as now, strike at 0.65 as now.

## The Dust Heir

1. **`idle`** [Done], 0.00 to 4.00 s: identical tiles; the head tip at 1.7 to 3.0 s does not show at this size.
   In `idle()`: waist breath 1.4 to 5 degrees, hips .035 to .14 studs, feeler pitch 4 to 20 degrees. Open `WingR1` and
   `WingL1` 14 degrees on each breath. Head tilt 26 to 38 degrees with 9 to 25 of yaw.
2. **`walk`** [Done], 0.00 to 1.20 s: the wing mantle is one rigid shape and covers the body, so only the shins move.
   In `gait()`, walk only: hips bob to .18 studs on each step; waist yaw 10 degrees each way; `WingR1`, `WingL1`, `WingR2`,
   `WingL2` swing 12 degrees and their tips 20, a tenth of a loop late; wrists swing 15 degrees against the legs.
3. **`hit_light_front`** [Done], 0.00 to 0.35 s: no tile differs from the first.
   Peak at 0.07 s: waist pitch -18 degrees, neck -22 with 14 of roll, hips .4 studs back, the four wings open 25 degrees,
   back to rest by 0.35 s.

## Hesta

1. **`overheated`** [Done], 0.00 to 2.40 s: this is the opening the player earned and it looks like standing still.
   In `overheated()`: hips height -.40 to -.95 studs (knees buckled); waist -18 to -26 degrees, gasp 5 to 12; neck -34 to
   -48; hips sway .17 to .35; bellows 9 to 20; the loose left arm swings .5 studs. Sparks or steam are effects and cannot
   replace the pose.
2. **`death`** [Done], 0.98 to 3.60 s: from the front she seems to stand with her back turned. No moment says she has died.
   Key at 2.60 s: `root` (16, 0, 4) to (20, 0, 26); `waist` (30, -6, -9) to (50, -6, -24); `neck` pitch 34 to 58; let the
   left arm fall open to her side and the hammer roll 25 degrees off upright. 3.60 s keeps the same, `neck` 62.
3. **`idle`** [Done], 0.00 to 3.30 s: one picture; chimneys, pack and hammer do not move a pixel that reads.
   In `idle()/breathe`: waist 3.2 to 8 degrees, hips .055 to .18 studs, neck yaw 4 to 16, chimneys 2 to 7 degrees,
   bellows 13 to 24. At 1.8 to 2.3 s the right hand lifts the haft .35 studs and lets the head drop back.

## After the repair

Judged from new strips and from joint speeds. Still open:

- Hesta `overheated` has no state in `Rules/Enemy` or `MobClip.names`, so the game does not show the window yet.
- The Antler King's walk and trot bob is still modest.
- Feel at play speed and at 60 studs is not verified in Studio.
- Limbs that rolled half a turn in one frame are held back by `art/mobs/untwist.py` (Vaelith, Dust Heir, Hesta, Antler King).

