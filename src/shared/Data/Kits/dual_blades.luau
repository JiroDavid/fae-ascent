--!strict
-- the kit of the dual blades: for now the moves, numbers and clips of the umbral kit, see Kits/borrow.
-- Rename, retime or replace a move by naming fields here (docs/combat/WEAPON_TYPES.md)
local Borrow = require("./borrow")

return Borrow.kit({
	from = "umbral",
	kit = require("./umbral"),
	weapon = "dual_blades",
	moves = {
		m1_1 = { name = "Left Cut" },
		m1_2 = { name = "Right Cut" },
		m1_3 = { name = "Wheel" },
		m1_4 = { name = "Twin Bite" },
		m1_5 = { name = "Cross Guard Breaker" },
		jump1 = { name = "Crosswind" },
		jump2 = { name = "Twin Fall" },
		q = {
			name = "Passing Star",
			about = "Rush straight through your foes with both blades. The cuts land again a moment after you pass.",
		},
		e = {
			name = "Flying Edges",
			about = "Send a fan of cuts off both blades, two times over, down a wide lane.",
		},
		r = {
			name = "Ring of Steel",
			about = "One hard turn that cuts everyone around you and stuns them for a moment.",
		},
		c = {
			name = "Starburst",
			about = "A storm of cuts that throws everyone around you into the air.",
		},
		x = {
			name = "Sixteen Stars",
			about = "Unload both blades on everything ahead, four blows that end by slamming foes down.",
		},
	},
})
