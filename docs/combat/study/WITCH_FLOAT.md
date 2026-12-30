# Bramble Witch: floating at times

Owner (2026-12-30): "you should make this boss float sometimes too". Nothing of this is built. It is for whoever does her clips and rules. Effects and sounds are done (client/SpellFx) and follow her body, so they need no change.

## When
| Moment | Height of the drawn body | Why there |
| --- | --- | --- |
| attack_coil (both phases) | rises to 3 studs over 0 to 0.9 s, holds through hit1 1.3, down by 1.9 | the ring is all round her, her body need not be on the floor |
| attack_thicket | rises to 4 studs over 0 to 1.2 s, holds through hit1 1.7, down by the end at 2.07 | the arena-wide cast |
| attack_roots | 2 to 2.5 studs from 0.4 s, held through hit3 2.6, down by 2.8 | three hits, long hold |
| attack_vault | hangs 0.15 s at the top of the leap, then drops on hit1 1.45 | reads as flight |
| sometimes in phase 2, between attacks | idle and walk at 1.5 studs with a 0.3 stud bob | "sometimes" |

Not in lash, fan and thorns: those are the windows to hit her.

## Clips (bramble_witch, bramble_witch_2, bramble_witch_new)
- Lift the LowerTorso in the clip (the Root joint), not the HumanoidRootPart. Hit shape, path and server stay where they are.
- Legs hang: knees soft, toes down, skirt, hem and whips trailing 0.1 to 0.15 s behind the rise and settling after the landing.
- Keep release and hit marks at the same times. Every warning time and every effect is tied to them.
- Add a float loop (idle_float) if she is to stay up between attacks, with a 0.3 s rise and a 0.25 s fall.
- Landing: a short sink of 0.3 stud and a step mark, so the dust and footfall sound play.

## Rules
- Damage both ways must not change: check that a ground swing of every weapon still reaches her legs or skirt at 3 studs, and that her hit shape (server) stays on the floor. If it does not, cap the lift at 2 studs during attacks a player can punish.
- coil: check the whips still look like they sweep the floor, or end them in roots (they already break out of the ground there).
- vault: the server moves her along the floor between 0.95 and 1.45, the drawn lift must be 0 again at 1.45.
- A kneel, stagger or death while up: fall to the floor in 0.25 s.
- A shadow or dust patch under her while up, so the player can still judge where she is.
- Between-attack floating needs a server or client switch (for example a model attribute set in phase 2, on for 6 to 10 s, off for 10 to 15 s). It changes only which idle and walk are drawn.
