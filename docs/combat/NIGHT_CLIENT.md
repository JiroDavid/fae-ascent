# The client rules for block clips (2026-12-31)

What the game now does with a clip, for animators and effects artists. Causes 2, 5, 6, 7 and 8 of NIGHT_ANIM.md.
Checked by `tests/clipfeel.spec.luau`, `tests/feel.spec.luau` and selene only. Nothing was seen in Studio.
Frames are at 60 a second. Numbers live in `Rules/Clip.luau` and `Rules/Impact.luau`.

## Entry into a blow (cause 2)
| From | Blend |
|---|---|
| another blow, standing, jump, roll | 0.05 s (3 f), the pose moves on the first drawn frame |
| walk or sprint | 0.13 s (8 f) |
| into a finisher | 0.13 s |

- Combo window: `Clip.CHAIN` = 0.3 s after the move's `duration`. A later click starts at hit 1 from the guard. The server
  still allows 0.9 s, which is only more lenient.
- Nothing that matters before f4 (f8 if it must read out of a sprint).

## Legs and travel (cause 5)
- Kits with `legs = "walk"`: the legs are the clip's from hit-8 f to hit+10 f, also while walking (6 f in, 8 f out). Every
  `hit` counts.
- Root travel: a clip may carry `travel = { frame, x, z,  frame, x, z, ... }` next to `tracks` in its Lua table. Studs x 1000,
  total distance from where the move began, in the space it starts in, **-z is ahead**. Read linearly between keys (key every
  2 to 3 frames to get an ease). The pose must be drawn round a root that stands still (take the travel out of the pose).
- With `travel`, the kit's `push` of that move is ignored (no double step); `leap` still goes up but not forward. Do not put
  travel under a `dash` event. The client stops at walls and at arm's length (4 studs) from a body ahead.
- Only the owner's client moves the root; others see the root replicate. Not tried against the server's move checks.
- **`art/combat/r6/clip6.py` does not write `travel` yet**: `pack` and `lua` need it (its owner).

## Between hits (cause 6)
- A blow that follows a blow which had landed keeps the old direction: hips up to 8 deg, weapon arm up to 10 deg, full at f4,
  gone at f10, added on top of your clip. The legs stay. A clip with a mark `carried` draws this itself and gets none.
- The ribbon does not know about this drift (small, over before most trails start).

## Square arms (cause 7)
The client keeps each arm (and the weapon in it) in the quarter roll closest to the last frame. The weapon does not move.
So an authored 90 degree roll of an arm block is not shown; shirt faces may stay a quarter round after a big swing.

## Contact (cause 8)
| Strength | Who | Hit stop | Camera jolt |
|---|---|---|---|
| light | hits without `react` above light, and all but the last hit of a move | 4 f | 0.7 deg |
| heavy | last hit with a heavier `react` | 8 to 10 f (9) | 1.2 deg |
| finisher | move with `finisher` (combo closers) | 8 to 12 f (10) | 1.8 deg |

- Only on a touch. The picture stands on the `hit` frame itself. A kit's `stop` is clamped to the range. At most 0.25 s of
  stop in any second.
- Jolt along the cut: peak 1 f after the blow, gone at f8. The kit's own `punch` and `shake` events are unchanged (spring,
  slower). The victim reacts on the same frame, as before.
- Animators still owe: contact off the facing line or above the shoulder, and overshoot and recoil (causes 1, 3, 4).

## Umbrella and fan: open and shut
- Marks `spread`, `spread2`, ... open it; `shut`, `shut2`, ... close it, from that frame on. (`open` is not usable: the kit
  timeline already means something else by it.) Before the first mark, and outside a move: umbrella shut, fan open.
- The model needs both shapes in the hand as separate parts: mesh names containing `_open` and `_closed` (or `_shut`) under
  `ReplicatedStorage.Meshes`, or a part attribute `Form` = "open" / "closed". Parts with neither are always shown.
  `ItemModel` / `Data/HeldWeapons` must hand out both (modeller); pictures in the bag would show both.

## Spin in the air attack
`Rules/AirAttack.spins` still turns cindren, light_greatsword, undra and spear. A jump clip that draws its own turn takes a
mark `spin` (any frame) and the code leaves it alone, so the kit line need not be deleted by hand.
