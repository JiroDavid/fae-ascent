--!strict
-- the kit of the light greatsword: for now the moves, numbers and clips of the terran kit, see Kits/borrow.
-- Rename, retime or replace a move by naming fields here (docs/combat/WEAPON_TYPES.md)
local Borrow = require("./borrow")

return Borrow.kit({
	from = "terran",
	kit = require("./terran"),
	weapon = "light_greatsword",
	race = "cindren",
	moves = {
		m1_1 = { name = "Flick Cleave" },
		m1_2 = { name = "Turnabout" },
		m1_3 = { name = "Ember Point" },
		m1_4 = { name = "Double Stoke" },
		m1_5 = { name = "Flare Wheel" },
		jump1 = { name = "Sparkfall" },
		jump2 = { name = "Comet Drop" },
		q = {
			name = "Shoulder In",
			about = "Leave the ground for a heartbeat and arrive shoulder first. Whoever you hit is thrown back and stunned for 1 second.",
		},
		e = {
			name = "Backdraft",
			about = "Plant the blade and blow everyone at your feet away.",
		},
		r = {
			name = "Hearthbreaker",
			about = "Stamp and bring the blade down, a heavy blow to everyone around you.",
		},
		c = {
			name = "Furrow",
			about = "Plough the blade through the ground and tear it upward, throwing everything ahead down the road.",
		},
		x = {
			name = "Falling Star",
			about = "Haul the blade overhead and let it fall. Foes are stunned, then struck again.",
		},
	},
})
