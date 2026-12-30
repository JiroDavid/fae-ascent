# Cloister Oni v2: attack rows to put in

Clips: `art/mobs/clips_cloister_oni_v2.py` writes `src/shared/Data/MobClips/cloister_oni_v2.luau`. Names: `attack_swing`, `attack_rend` (new), `attack_slam`, `attack_hold`, `attack_leap` (new), `attack_charge`, plus idle, walk, run, up, guard, parry, hit_light_*, stagger, kneel, rise, launched, death.

The kind stays `cloister_oni`; `Data/MobLooks.luau` points its rig, clips and meshes at `cloister_oni_v2`.

Travel times and distances below match the clips exactly. Change them together or the feet will slide. Shapes are suggestions from the club head's measured reach. Nothing here has been run in Studio.

In `Data/Mobs.luau`, replace the `newOni.attacks` block (from `newOni.attacks = table.clone` to `newOni.attacks.hold = held`) with:

```lua
newOni.attacks = {
	swing = {
		style = "melee", from = 0, to = 10, track = 0.45, release = 0.57, hits = { 0.72 }, duration = 1.6,
		cooldown = 1.4, damage = 1, blow = "light",
		shape = { kind = "cone", radius = 11, half = 80 },
		travel = { from = 0.52, to = 0.76, distance = 3.5 },
		weight = 3,
	},
	rend = {
		style = "melee", from = 0, to = 11, track = 0.55, release = 0.6, hits = { 0.76, 1.48 }, duration = 2.45,
		cooldown = 6, damage = 1.1, blow = "heavy",
		shape = { kind = "cone", radius = 10.5, half = 70 },
		travel = { from = 0.56, to = 1.5, distance = 7, steps = { { from = 0.56, to = 0.8, share = 0.5 }, { from = 1.24, to = 1.5, share = 0.5 } } },
		armour = true,
		weight = 1,
	},
	slam = {
		style = "melee", from = 0, to = 11, track = 0.8, release = 0.98, hits = { 1.12 }, duration = 2.4,
		cooldown = 7, damage = 1.8, blow = "heavy", knock = true,
		shape = { kind = "circle", ahead = 8, radius = 5 },
		travel = { from = 0.88, to = 1.14, distance = 3.5 },
		armour = true,
		weight = 2,
	},
	hold = {
		style = "melee", from = 0, to = 11, track = 1.2, release = 1.48, late = true, hits = { 1.63 }, duration = 3.0,
		cooldown = 11, damage = 1.8, blow = "heavy",
		shape = { kind = "circle", ahead = 8, radius = 5 },
		travel = { from = 1.4, to = 1.65, distance = 4 },
		armour = true,
		weight = 1,
	},
	leap = {
		style = "leap", from = 12, to = 26, track = 0.7, release = 0.74, hits = { 1.45 }, duration = 2.8,
		cooldown = 9, damage = 1.8, blow = "heavy",
		shape = { kind = "circle", ahead = 7, radius = 6 },
		travel = { from = 0.74, to = 1.45, distance = 18 },
		armour = true,
		weight = 2,
	},
	charge = {
		style = "charge", from = 14, to = 34, track = 0.75, release = 0.9, hits = {}, duration = 2.7,
		cooldown = 10, damage = 1.6, blow = "heavy",
		shape = { kind = "circle", ahead = 0, radius = 3.6 },
		travel = { from = 0.9, to = 1.75, distance = 42 },
		sweep = { from = 0.9, to = 1.75, radius = 3.6 },
		armour = true,
		weight = 2,
	},
}
```

Put in on 2026-12-30. Notes:
- `charge` keeps `hits = {}`: a travelling attack with a `sweep` only has the sweep in `Enemy.blows`, so a hit at the end would have no mark of its own. The clip's last swing is follow-through.
- Only the slam throws (`knock`), as before.
- A `leap` covers only the way to its target. The clip's feet assume the full 18, so shorter leaps drift a little in the air.
- `attack_rend` and `attack_leap` have no effects of their own yet (`BossFx`).
