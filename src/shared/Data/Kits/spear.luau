--!strict
-- the kit of the spear: for now the moves, numbers and clips of the undra kit, see Kits/borrow.
-- Rename, retime or replace a move by naming fields here (docs/combat/WEAPON_TYPES.md)
local Borrow = require("./borrow")

return Borrow.kit({
	from = "undra",
	kit = require("./undra"),
	weapon = "spear",
	moves = {
		m1_1 = { name = "Probe" },
		m1_2 = { name = "Return" },
		m1_3 = { name = "Butt Strike" },
		m1_4 = { name = "Coiling Turn" },
		m1_5 = { name = "Gate Piercer" },
		jump1 = { name = "Falling Feather" },
		jump2 = { name = "Nail Down" },
		q = {
			name = "Planted Spear",
			about = "Strike the ground all around you with a spinning spear.",
		},
		e = {
			name = "Wide Berth",
			about = "Spin the spear wide and shove everyone away from you.",
		},
		r = {
			name = "Hooked Point",
			about = "Reach out and haul every foe ahead back to you.",
		},
		c = {
			name = "Dragon Sweep",
			about = "Two great strokes that carry foes far down the road ahead.",
		},
		x = {
			name = "Heaven Splitter",
			about = "Rise with the spear and bring it down. Foes are stunned, then struck again.",
		},
	},
})
