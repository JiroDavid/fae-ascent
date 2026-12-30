# Drowned Toll, giant form: what to be seen and heard (2026-12-30)

For the helper who owns client/BossFx.luau and Data/BossFx.luau (and the Toll block of Data/BossSounds.luau).

## What changed under you
- It is drawn 5.6 times as big: bell 36 high, lip 12 over the floor, hands about 20 long. Sizes of bits need about x3 to x5.
- The drawn body's own HandL, HandR and finger parts are hidden. The hands one sees are copies under `model.Hands`
  (client/TollHands.client.luau), placed in the world. Bits on `tip`, `MiddleL` or `MiddleR` must use those, not `model.Body`.
- Attacks now: `palm` (two crushes), `under` (three stamps, then both fists), `drag` (sweep), `clap`, `toll` (slam with a ring).
  `flick`, `toll2`, `toll3` and `clap2` are not used.
- A landing already has dust, a camera jolt and the cue `slam`, late by distance (250 studs a second). Add to it, do not repeat it.

## Times (seconds from the start of the attack) and what is wanted
| id | times | seen | heard |
|---|---|---|---|
| palm | rise .4, blows 1.6 and 2.5 | water streaming off the raised hand; splash sheet and stone chips along the hand's edge | chain creak on the rise, deep wet thud |
| under | blows 1.3, 2.2, 3.1, 4.7 | splash crown per stamp, bigger on the fourth; cracks of wet stone at 4.7 | each stamp a step lower in pitch, the fourth with a bell groan |
| drag | rise .6, blow 1.8 | wall of spray riding the leading edge of the hand, 1.55 to 2.05 | long rushing water, rising |
| clap | rise .5, hang to 1.55, blow 1.8 | column of water straight up where they meet; droplets falling for 1 s | a silent beat at 1.55, then a flat hard crack |
| toll | rise .2, blow 1.6 | the bell flashes teal from the crack; spray ring under the lip | the toll itself at 1.6 (mark `stroke1`) |

## Other moments
- A hand falls slack (model attribute `LimpL` / `LimpR` > server time): teal light drains from it, bubbles, a low crack of bronze.
- Both slack, the bell sags: a long groan, water pushed out in all directions.
- Hands at rest: slow drips from the fingertips.
- Nothing on the floor that looks like a warning: the warnings are GroundMark's alone.
