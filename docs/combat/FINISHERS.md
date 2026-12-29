# Finishers: two bodies, one clock

| File | Does |
|---|---|
| `src/shared/Rules/Finisher.luau` | clock, short version, damage, which way the pair stands (tests/finisher.spec.luau) |
| `src/shared/Data/FinisherMoves.luau` | one entry per race and size of enemy: beats, distance, stand-in poses |
| `src/shared/Data/FinisherClips/<race>.luau` | the drawn clips. Optional, picked up as soon as the file is there |
| `src/server/Services/FinisherService.luau` | allows it, holds the enemy, deals the damage, tells everybody close by |
| `src/client/Finishers.luau` | prompt, way to the mark, both poses, sparks, camera |

## Course of one

1. Prompt over an enemy that kneels, or has 20% health or less (bosses only when they kneel), within 9 studs of its edge.
2. The client looks for a side with a floor and a free way (`Finisher.ways`), starts at once and asks the server with the
   enemy, the moment of the press and the direction. Before the contact it waits for the answer.
3. The server checks everything again and calls `MobService.reserve`. Everybody within 150 studs gets the start time and
   plays both bodies at `(server time - start)`.
4. Damage falls on `blows`. Only the last one kills. A kneeling enemy with more than 20% health loses half of its full
   health, a boss 15%.
5. From `free` on walking, a roll or an attack takes over. An enemy that lives is let go there and gets up.
6. The fourth finisher within 20 s is the short version: the hold runs in 0.15 s and the tail is cut.

## Sizes

| Entry | Enemies | Drawn with |
|---|---|---|
| `small` | lower than 6 studs: slime, boar, wolf, spitter | `slime` |
| `big` | 6 studs and more: oni, wendigo | `oni` |
| `boss` | `boss = true` in `Mobs.luau` | none exists yet, `wendigo` stands in for the numbers |

## Clip contract

```lua
return {
	small = {
		attacker = { length = 1.4, fps = 60, marks = {}, joints = { ... }, root = "..." },	-- the format of Data/Clips
		victims = {
			slime = { length = 1.4, fps = 60, marks = {}, joints = { ... }, root = "...", scale = { ... } },	-- of Data/MobClips
		},
	},
	big = { attacker = ..., victims = { oni = ..., wendigo = ... } },
	boss = { attacker = ..., victims = { ... } },
}
```

- **One scene, one origin:** the ground under the middle of the victim. The victim looks along -z at the attacker, +y is up.
- **Attacker:** the 15 joints of R15 on the player's rig. His `HumanoidRootPart` is at `(0, 3, -(radius + gap))` looking along +z
  (yaw 180) for the whole clip; `root` is how far the hips are from standing, at most 2.5 studs to any side and 6 up.
  When he has to go further (boss) the way goes into `travel` of the entry, `{ t, x, y, z }` with y 0 standing.
- **Victim:** the joints of its own rig (ENEMIES.md), one clip per kind. Its fall and flight are drawn into `root`, in studs
  before the scale of the rig. `root` holds no turn: turn the body with the joint `Root`. +z is away from the attacker.
  The flight is cut off at a wall behind it. A kind without a clip gets the stand-in of the size.
- **Both clips have the same length and beats as `beats` in the entry**, a frame at 60 either way. Change the beats in the
  entry when a clip needs others, not only the clip.
- **First frame:** attacker in the guard of the weapon, victim on its feet. **Last frame:** attacker back in the guard. A
  victim that dies stays in its last frame and fades, one that lives is blended into lying on its back, so it has to end
  on its back.
- **Contact to hold:** the blade (-z of the right hand) passes within 0.25 studs of the chest (`UpperTorso`, slime `Top`). The game
  leads the hands there for up to 1.6 studs, for enemies of another height. Keep it moving: 0.45 to 0.6 s, no frozen frame.
- **Exit cut:** hold to cut in 2-5 frames at 60. The body leaves the blade at `cut`, not before.
- No blood, no severed parts.

| Cindren (s) | meet | contact | hold | cut | free | length | distance from the middle |
|---|---|---|---|---|---|---|---|
| small | 0.16 | 0.20 | 0.70 | 0.76 | 0.95 | 1.40 | 3.3 (slime) |
| big | 0.18 | 0.24 | 0.80 | 0.88 | 1.15 | 1.70 | 4.6 (oni) |
| boss | 0.20 | 0.80 | 1.38 | 1.50 | 1.95 | 2.40 | 5.2, travels |

## Another race

Add `races.<race> = { small = ..., big = ..., boss = ... }` with beats, gap, `made`, `both` (two hands on the handle) and stand-in
keys, then the clip file. Server, camera, sparks (`Casts.impact` of the race) and other players need nothing.
