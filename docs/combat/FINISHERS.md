# Finishers: two bodies, one clock

| File | Does |
|---|---|
| `src/shared/Rules/Finisher.luau` | clock, short version, damage, which way the pair stands (tests/finisher.spec.luau) |
| `src/shared/Data/FinisherMoves.luau` | one entry per race and size of enemy: beats, distance, stand-in poses |
| `src/shared/Data/FinisherClips/<race>.luau` | the drawn clips. Optional, picked up as soon as the file is there |
| `src/shared/Data/Clips6<Race>Finish.luau` | the attacker on the six block body, drawn in `art/combat/r6/races6/<race>_finish.py`. Without it the block body plays the old clip |
| `src/server/Services/FinisherService.luau` | allows it, holds the enemy, deals the damage, tells everybody close by |
| `src/client/Finishers.luau` | prompt, way to the mark, both poses, camera, the dropped weapon |
| `src/shared/Rules/FinisherMeet.luau` | what of each weapon strikes, where it meets the body, blows a frame or two beside the beat |
| `src/client/FinisherFx.luau` | the blow in the one material of each race |

## Course of one

1. Prompt over an enemy that kneels, or has 20% health or less (bosses only when they kneel), within 9 studs of its edge.
2. The client looks for a side with a floor and a free way (`Finisher.ways`), starts at once and asks the server with the
   enemy, the moment of the press and the direction. Before the contact it waits for the answer.
3. The server checks everything again and calls `MobService.reserve`. Everybody within 150 studs gets the start time and
   plays both bodies at `(server time - start)`.
4. Damage falls on `blows`. Only the last one kills. A kneeling enemy with more than 20% health loses half of its full
   health, a boss 15%.
5. From `free` on walking, a roll or an attack takes over. An enemy that lives is let go there and gets up.
   Flash, sound and your own number come when both bodies have been drawn at the blow, at the point where the drawn weapon
   meets the drawn body. The loot comes out of the body 0.5 s after the last blow (`Finishers.loot`).
   Against small and big enemies a race in `Finisher.QUICK` plays its hold in 0.2 to 0.3 s; bosses keep the whole hold.
6. The fourth finisher within 20 s is the short version: the hold runs in 0.15 s and the tail is cut.

## Sizes

| Entry | Enemies | Drawn with |
|---|---|---|
| `small` | lower than 6.6 studs (`Finisher.BIG`), so every person too: slime, boar, wolf, spitter | `slime`; the other three follow it (`beasts.py`) |
| `big` | 6.6 studs and more: oni, wendigo | `oni`; the Wendigo does the same on its own bones |
| `boss` | `boss = true` in `Mobs.luau` | `bramble_witch`, she ends on her knees |
| `giant` | a boss 12 studs tall or more (`Finisher.GIANT`) | `thorn_golem`, on one knee with the gate ajar, he ends on it |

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
	giant = { attacker = ..., victims = { thorn_golem = ... } },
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
- **Contact to hold:** the blade (-z of the right hand) passes within 0.25 studs of the chest (`UpperTorso`, slime `Top`, wolf and boar `Chest`, spitter `Stem2`, golem `Heart`). The game
  leads the hands there for up to 1.6 studs, for enemies of another height. Keep it moving: 0.45 to 0.6 s, no frozen frame.
- **A blunt weapon lies on the body, not in it:** `marks.rest` of the victim's clip is how many studs the middle of the hammer
  stays from the chest, on the side under the up of the hand. The game aims there (`Finisher.lead`). Such a victim can have an
  attacker drawn for it: `attackers = { wolf = ... }` next to `attacker`. `finisherpress.spec` allows 0.15 studs in trunk and head.
- **`marks.own`** in a victim's clip: the clip draws the body of the last phase itself (gate, bolt, arch), so MobView keeps the
  dress of the phase off it.
- **Exit cut:** hold to cut in 2-5 frames at 60. The body leaves the blade at `cut`, not before.
- No blood, no severed parts.

| Seconds | meet | contact | hold | cut | free | length | distance from the middle |
|---|---|---|---|---|---|---|---|
| Cindren small | 0.20 | 0.35 | 0.83 | 0.90 | 1.10 | 1.57 | 3.6 |
| Cindren big | 0.20 | 0.38 | 0.92 | 1.00 | 1.17 | 1.87 | 5.2 |
| Cindren boss | 0.20 | 0.77 | 1.33 | 1.42 | 1.90 | 2.33 | 5.2, travels |
| Cindren giant | 0.20 | 0.73 | 1.30 | 1.38 | 1.87 | 2.37 | 8.6, travels |
| Forgekin small | 0.15 | 0.33 | 0.80 | 0.87 | 1.10 | 1.60 | 4.3 |
| Forgekin big | 0.18 | 0.35 | 0.88 | 0.93 | 1.18 | 1.88 | 5.0 |
| Forgekin boss | 0.20 | 0.50 | 1.08 | 1.15 | 1.57 | 2.17 | 5.6 |
| Forgekin giant | 0.20 | 0.67 | 1.23 | 1.30 | 1.77 | 2.33 | 8.8, travels |
| Umbral small | 0.12 | 0.35 | 0.83 | 0.88 | 1.10 | 1.57 | 4.1, travels |
| Umbral big | 0.13 | 0.42 | 0.93 | 1.00 | 1.13 | 1.83 | 4.4, travels |
| Umbral boss | 0.17 | 0.67 | 1.22 | 1.28 | 1.70 | 2.20 | 5.0, travels |
| Umbral giant | 0.17 | 0.63 | 1.20 | 1.27 | 1.77 | 2.30 | 8.6, travels |
| Zephyrin small | 0.15 | 0.28 | 0.75 | 0.80 | 1.07 | 1.53 | 4.3, travels |
| Zephyrin big | 0.15 | 0.32 | 0.87 | 0.92 | 1.18 | 1.77 | 5.4, travels |
| Zephyrin boss | 0.20 | 0.37 | 0.97 | 1.03 | 1.43 | 2.03 | 6.2, travels |
| Zephyrin giant | 0.20 | 0.47 | 1.05 | 1.12 | 1.60 | 2.20 | 10.4, travels |
| Felyn small | 0.13 | 0.37 | 0.87 | 0.92 | 1.13 | 1.63 | 4.1, travels |
| Felyn big | 0.15 | 0.40 | 0.98 | 1.05 | 1.22 | 1.90 | 5.6, travels |
| Felyn boss | 0.20 | 0.50 | 1.08 | 1.17 | 1.57 | 2.17 | 5.8, travels |
| Felyn giant | 0.20 | 0.70 | 1.27 | 1.33 | 1.80 | 2.33 | 8.6, travels |
| Undra small | 0.15 | 0.25 | 0.80 | 0.85 | 1.13 | 1.60 | 4.5, travels |
| Undra big | 0.17 | 0.28 | 0.87 | 0.93 | 1.20 | 1.80 | 5.4, travels |
| Undra boss | 0.20 | 0.37 | 0.97 | 1.03 | 1.47 | 2.10 | 5.8, travels |
| Undra giant | 0.20 | 0.63 | 1.17 | 1.23 | 1.73 | 2.27 | 9.0, travels |
| Noxling small | 0.15 | 0.38 | 0.90 | 0.97 | 1.17 | 1.73 | 4.8, travels |
| Noxling big | 0.17 | 0.40 | 0.97 | 1.03 | 1.22 | 1.90 | 5.8, travels |
| Noxling boss | 0.20 | 0.53 | 1.13 | 1.20 | 1.63 | 2.27 | 5.6, travels |
| Noxling giant | 0.20 | 0.63 | 1.22 | 1.30 | 1.80 | 2.40 | 8.8, travels |
| Melodin small | 0.13 | 0.37 | 0.85 | 0.90 | 1.13 | 1.73 | 5.1, travels |
| Melodin big | 0.15 | 0.38 | 0.93 | 1.00 | 1.20 | 1.83 | 6.0, travels |
| Melodin boss | 0.20 | 0.40 | 1.00 | 1.07 | 1.50 | 2.17 | 7.4, travels |
| Melodin giant | 0.20 | 0.67 | 1.18 | 1.30 | 1.80 | 2.40 | 9.2, travels |
| Terran small | 0.13 | 0.27 | 0.78 | 0.85 | 1.13 | 1.60 | 4.0, travels |
| Terran big | 0.15 | 0.25 | 0.83 | 0.90 | 1.17 | 1.77 | 4.8, travels |
| Terran boss | 0.20 | 0.37 | 0.97 | 1.05 | 1.50 | 2.13 | 5.6, travels |
| Terran giant | 0.20 | 0.67 | 1.25 | 1.32 | 1.77 | 2.33 | 8.8, travels |

The short version keeps 0.15 s of the hold and has to stay under a second: contact + (free - hold)
at most 0.65 s for small and big. A heavy weapon that needs a longer wind up pays for it between hold and free.

## The six block body (players and people): how to redraw a race

Pattern: `races6/cindren_finish.py`. The old scene in `finishers/<race>.py` stays: it gives the origin, the beats, the travel and
the enemy. Only the attacker is new, plus the part of a human sized victim (the bandit), who has six blocks as well.

1. **Beats first.** The old attackers strike too early for a wind up. `p.late(after, by)` at the top of a scene in
   `finishers/<race>.py` moves everything behind frame `after` by `by` frames, both bodies and the travel. Cindren: 8. Set the beats
   of the scene to match. Travel is not above 4.5 high or he leaves the picture.
2. **`races6/<race>_finish.py`** with `HOME` (the guard, from `<race>_home.py`), `small(d)`, `big(d)`, `boss(d)`, `giant(d)` and
   `person(v, b)`. `d` is a `pair6.Duel`, a `Heavy` of the race's weapon (`weapon=` in `Duel`), and has:
   - `d.pair.beats`, `d.kind` (which enemy), `d.root(f)`, `d.chest(f)`; `d.nearer(f, usual)`: how much closer he has to stand.
   - `d.sweep({frame: dict(yaw, lean, side, x, y, z, arm, lift, blade, tilt, slide, inn, on)}, edges)`: as in `heavy6`. `on=1` keeps the
     fist where the arm has it and turns the blade so it runs through the chest, 0 is free. `depth=` for a blunt weapon: so far from
     the fist to the chest, the body moves for it.
   - `d.foot(side, first, last, x, z, turn, heel, up)` stands still on the ground while the root travels,
     `d.tread(side, first, last, p.on(f, part, x, z), turn)` stands on a part of the enemy.
3. **The style:** slow and clear pull back (8 to 20 frames), the blow in 2 to 4, contact pose at full stretch, then the hold sinks and
   stirs but never freezes. The blade never spins: it goes the way of the arms. From above through anything low.
4. **Look and check**, until only small warnings are left:

```
P=/mnt/e/tools/fae-py/bin/python3; cd art/combat/r6
$P finish6.py --sheet terran:big --frames 0,11,17,20,23,30,55,60,64,80,112 --views side,game --cols 6 --out x.jpg
$P finish6.py --check terran                 blade through the chest or blunt head on the skin, hands, feet, floor, trunks, frozen frames
$P finish6.py --check terran:small:bandit    one of them (wolf, boar, spitter, bandit; big: oni, wendigo)
```

5. **Export both, in this order:** `python3 ../pairs.py --export terran` (enemies, entry, bandit) and `$P finish6.py --export terran`
   (attacker), then `stylua src/shared/Data/FinisherMoves.luau`. The clip file has to stay under 200000 characters (`LOOSE` in `finish6.py`).
   Nothing to register: `Body6` reads every `Clips6*`, the tests (`pairclips`, `finishershot`) find the race by its file.
6. **Film every size** in the lab: workspace `LabGoTo` = kind, then `LabKneel` = kind, `LabSpeed` 0.4, key H.
   A long rig can lie: on the boxes the blade was in the spitter, on its mesh it lay on top (`up` in `small`).

In the game: `Finishers.pose` picks `finish_<size>_<kind>`, then `_bandit` for whoever fights like a person (`duel` in Mobs), then
`finish_<size>`. The pose goes through `Body6.pair`, so nothing leans or looks on top of it. The blade is turned by at most 30
degrees to the chest that is really there, a blunt head is moved like before. The ribbon is that of the moves, on the drawn path.

## Drawing one (the old attacker, and every enemy)

`art/combat/finishers/<race>.py` holds the three scenes of a race, both bodies in one place; `pairlib.py` has the tools.

```
python3 art/combat/pairs.py --check undra:big           numbers, no pictures
python3 art/combat/pairs.py --sheet undra:big --shots   the four camera shots into art/combat/out
python3 art/combat/pairs.py --export undra              clip file and the block of the race in FinisherMoves.luau
```

`undra:small:wolf` (`boar`, `spitter`) and `undra:big:wendigo` show the same scene with another enemy, the blade led to its chest
like the game does it. How those three stand, are hit, struggle, fly and lie is written once for each body in `beasts.py`; where
they go, turn and land comes from the slime of the scene. Redraw the slime and they follow at the next export.

What stands between `-- generated <race>:` and `-- end <race>` in `FinisherMoves.luau` is written by the export: change the drawing,
not the block. The hammer lies on the
chest, the lute points at it, the pointed end of the staff goes 0.7 to 1.0 studs in.

A long body keeps its head out of his face with `p.aside(boar=(95, 1.1))`: degrees it turns to its left, studs it lies further
out along the weapon. `pairlib.air(q)` measures the room between his head and trunk and its skin, below 0 is inside.
`p.rest` puts a blunt weapon on the skin. Both need the meshes: `python3 art/combat/surface.py boar` after a new model.

```
python3 art/combat/pairs.py --sheet forgekin:small:boar --press 4   how deep the weapon is in every part, on the real meshes
python3 art/combat/pairs.py --sheet forgekin:small:boar pick        from the shot that the game chooses
python3 art/combat/surface.py thorn_golem --points                  the points for finisherpress.spec
```

On the golem feet and hands go with the part they are on: `p.on`, `p.near`, `p.tread`, `p.grab`.

In a scene of the size `big`, `p.made == "wendigo"` keys its own body (its skull goes out of the way before the blow), `p.tall` changes
what the attacker does for it.

## Force

All figures are in `src/shared/Rules/FinisherForce.luau`, held by `tests/finisherforce.spec.luau`.

- The shape of the last blow is 1.05 to 1.6 times as tall as the enemy, the first 0.4 of that, with Effects off 0.6 of either.
  It is the material of the race thrown or torn along the way the weapon went (`Fx.jet`, `billow`, `fling`, `flames`, `splash`,
  `scorch`, and `Fx.tear`: a bundle of uneven brush hairs, soft at both ends, `Rules/Torn.luau`). No ring, no crescent, nothing
  filled flat or outlined: `tests/finisherfx.spec.luau` runs every blow and looks for it.
- Last blow, own finisher: 0.05 s impact frame (hard and pale, never brighter, at most one in 0.5 s), field of view -9 and a
  0.7 stud shove along the blow, in and out within 0.15 s (`ShoulderCamera.thump`; it is the only jolt a filmed shot shows).
  Neither with a calm camera; no impact frame with Effects off.
- The ground answers in the material of the race: when the blow goes down or the enemy lies, always for Forgekin and Terran,
  and again when the body lands (`FinisherForce.lands`, from the clip, at least 0.12 s after the blow, with its own `slam`).
- Numbers show the whole blow (`FinisherForce.number`), the sums stay with `Finisher.damage`. The first is 26 px and goes when
  the last one comes, which is 100 px in the colour of the race and stays over the body.

## The camera

`FinisherShot.list` tries drawn places and takes the first that is good. The lens stays 3.1 studs from both bodies, also in between
(Undra swings hers round herself), and the enemy is seen from the blow to the end of the hold. The golem has places of
his own (`GATE`), past the attacker and into the open gate: from the side his own trunk hides the heart.
Both bodies are in the picture from head to foot and nothing stands before the wound; who strikes in passing (Umbral, Felyn) is
seen from ahead (`AHEAD`). `tests/finishermeet.spec` measures the weapon against the body, `tests/finishershot.spec` the picture.
Who jumps (root more than 1.2 up) is filmed from the side (`SIDE`) and from so far that his way through the air is in the picture.

## Another race

Add `races.<race> = { small = ..., big = ..., boss = ... }` with beats, gap, `made`, `both` (two hands on the handle) and stand-in
keys, then the clip file. Server, camera, sparks (`Casts.impact` of the race) and other players need nothing.
