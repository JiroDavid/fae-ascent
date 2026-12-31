# Pilot lessons: the greatsword (night 2026-12-31)

Code: `art/combat/r6/races6/night_greatsword.py` (combo, air, idle, walk), `_skills.py` (Q E R C X), `_look.py`, `_export.py`.
**It is not at the bar.** Critics gave fluidity 6 then 6.5, impact 5 then 5, abilities 5 then 5.5. Edits made after the second
verdict have not been judged. Nothing below was judged in motion by me; frames are 1/60 s.

## The recipe
1. `Flow(..., feel="heavy")`, one `sweep(rows, blows=(H,))`. Rows are whole poses; Flow offsets hips, fist and blade.
   Row plan of `m1_1` (H = 32): `0` seam, `10` drop, `18` back, `26` top, `29` coming over, `32` contact, `74` carry to guard.
2. **Contact row with `L(yaw, lean, az, el, bend=3..8, far=1.8..2.0)`**: shoulder, arm and blade one line. Coil and ready
   rows with `P(yaw, lean, side, hand=(x, y, z))`, which places the fist where both arms reach.
3. **Holds: `settle(H, end, make, lean, y)`** adds rows from `BEATS` (frame, lean, studs): H+3 `+7, -0.16`; H+10 `-11, +0.16`;
   H+21 `+6, -0.3`; then every 11 or 12 f. After the last row, `c.heave(from, to, 0.22, 4)` (sink studs, degrees; breath 26 f).
4. **Weight and ground:** `c.travel` 2.0 to 3.8 studs ending about H+1; one `c.step` landing at H-1 to H+1; root y -1.2 to -1.7.
5. **Chain:** `c.start_from(previous, its_cancel)`, then `flip_over(c)` (now `start_from(..., upright=True)`), then `0: {}`.
   Cancels 46, 44, 50, 54, 65.
6. **Hips further ahead:** `c.hips_first = [(21, 0), (24, -12), (28, 0), ..]` (m1_4, q, r: degrees added to the hips only),
   `Two(..., lead=(6, 3))` for a level reap. `c.arch` throws the chest back.
7. **`Two` (subclass of Flow)** does after each sample: pulls the right fist in until the left arm reaches the handle, tilts
   the blade up when the tip would go under y -2.84. Set `grip=1, grip_at=0.65` at f0 and leave it.
8. **Air:** `whirl(c, rows, first, last)` places the middle of the torso and gives fist and blade as the torso sees them, so
   any pitch works (air1 runs to 776 deg). Flat turns: `c.spin(a, b, turns, arm, lift, feet, land)` before `sweep`.
9. **Blade seen from behind:** put contact 30 to 35 deg to his right (azimuth -33 now on m1_1, m1_5), not straight ahead.

## What cost time
- Grip released "because a square arm cannot follow": most of the combo read one-handed. Bring the right hand over only as far as the left arm is too short
  (`hold6.py`, `two`): pulling both hands in folds the arms and looks stiff (owner, 2026-12-31).
- Contact placed straight ahead (azimuth 0, as the first critic asked): the body hid the blade. See line 9.
- Contact keys not checked in numbers: blade level at the waist on H, on the floor only after the hit stop.
- Tip 3 studs under the floor in `x`; no floor limit yet.
- "Frozen" passing in the gate while tiles looked identical. Creep and a small heave are not visible life.
- Flow's creep slid a held blade off the line of the blow. The pilot wrote `flow6.FEEL["heavy"]["creep"] = 0.15`, which
  **changes every clip in any process that imports night_greatsword**. New code: `c.creep = 0.15`, `c.lead = (6, 3)`.
- `step()` writes the feet itself and drops hand-keyed feet (`r` uses no `step()`).
- Export order: after `night_greatsword_export.py` never run `skills6.py`, `moves6.py --export` or `cindren_air.py`.
- Still open at the second verdict (not rejudged): `x` hangs about 66 f, `r` upright in the turn, level-blade coil in m1_2 and
  m1_4, m1_5 lies too flat, m1_4 second hit lead 2.5 f (need 2.8, the one combo line that fails).

## Check fast (from `art/combat/r6`, `P=/mnt/e/tools/fae-py/bin/python3`)
```
$P -B flow_gate.py check --module races6/night_<w>.py [--clips m1_1]      # about 1 to 2 s
$P -B flow_gate.py film  --module races6/night_<w>.py --out ../../out/work/night31/<task>/x     # strips and combo.mp4
```
Order: gate, then read the `contact` lines, then strips in game **and** side view, then the whole combo.
- `contact` (new): arm-to-blade angle (25 or less on a blow), azimuth (+ his left), tip y (floor about -2.85), and
  `weapon seen from behind`. On the greatsword, hits the second critic called hidden read 8 to 12, the fixed ones 44 to 49;
  treat under 15 as hidden. The number is for one camera and weapon size, so calibrate on yours by eye.
- `c.standing = True` (new): a move meant to stand is not failed on "step and travel".
- Seams are now judged only between `m1_N` hits or clips made with `start_from`.
- The gate cannot judge silhouette, dead-looking holds or order in a vertical chop. Look.
- One-pose numbers (pitch, head height, feet, grip gap, depth in body): `races6/night_greatsword_look.py check [clip]`.

## The weapon belongs to the hand (owner, 2026-12-31)
The bodies were fine, the weapons were not: placed apart from the arm, they turned 450 to 1100 degrees inside the fist in one blow.
- The blade turns in the hand about the wrist only, 20 to 105 degrees from the arm. Everything else comes from the arm.
- Edge first in the cut. The handle may roll in the wind-up, slowly.
- Dual blades only: backhanded, across the fist, left behind by the hand, never along the arm. Katana: two hands, the usual way round (`grip` in `regrip.py`).
- New clips go through `hold6.py` (`regrip.py`) and are measured before anybody looks at them.
