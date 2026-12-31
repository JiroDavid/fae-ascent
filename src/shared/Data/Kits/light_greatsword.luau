--!strict
-- the kit of the light greatsword: numbers of the terran kit (Kits/borrow). The combo and the two jump attacks have their
-- own clips (art/combat/r6/races6/night_light_greatsword.py) and are timed to them here. Effects and sounds hang on the hits,
-- because the old marks of the borrowed kit do not fit the new blows. The skills are still terran's (docs/combat/WEAPON_TYPES.md)
local Borrow = require("./borrow")

return Borrow.kit({
	from = "terran",
	kit = require("./terran"),
	weapon = "light_greatsword",
	race = "cindren",
	moves = {
		m1_1 = {
			name = "Flick Cleave",
			hit = 0.250,
			cancel = 0.417,
			open = 0.450,
			duration = 0.933,
			cooldown = 0.450,
			timeline = {
				{ at = "hit1", offset = -0.07, pitch = 1.0, sound = "whoosh", trail = true },
				{ at = "hit1", punch = { -0.7, 0.7, 0.4 }, shake = 0.24, sound = "impact", stop = 0.07, volume = 0.4 },
				{ at = "hit1", offset = 0.09, trail = false },
			},
		},
		m1_2 = {
			name = "Turnabout",
			hit = 0.250,
			cancel = 0.450,
			open = 0.483,
			duration = 1.000,
			cooldown = 0.483,
			timeline = {
				{ at = "hit1", offset = -0.07, pitch = 1.1, sound = "whoosh", trail = true },
				{ at = "hit1", punch = { 0.7, -0.7, 0.4 }, shake = 0.24, sound = "impact", stop = 0.07, volume = 0.4 },
				{ at = "hit1", offset = 0.1, trail = false },
			},
		},
		m1_3 = {
			name = "Ember Point",
			hit = 0.267,
			cancel = 0.483,
			open = 0.517,
			duration = 1.033,
			cooldown = 0.517,
			timeline = {
				{ at = "hit1", offset = -0.07, pitch = 1.25, sound = "whoosh", trail = true },
				{ at = "hit1", punch = { 0, 0.5, 1 }, shake = 0.26, sound = "impact", stop = 0.07, volume = 0.4 },
				{ at = "hit1", offset = 0.07, trail = false },
			},
		},
		m1_4 = {
			name = "Double Stoke",
			hit = 0.250,
			again = { 0.483 },
			cancel = 0.700,
			open = 0.733,
			duration = 1.233,
			cooldown = 0.733,
			timeline = {
				{ at = "hit1", offset = -0.1, pitch = 0.9, sound = "whoosh", trail = true },
				{ at = "hit1", punch = { -1.1, 0.3, 0.3 }, shake = 0.3, sound = "impact", stop = 0.07, volume = 0.45 },
				{ at = "hit2", offset = -0.1, pitch = 1.15, sound = "whoosh" },
				{
					at = "hit2",
					punch = { 1.2, -0.3, 0.3 },
					shake = 0.34,
					sound = "impact",
					stop = 0.14,
					volume = 0.5,
					pitch = 1.1,
				},
				{ at = "hit2", offset = 0.1, trail = false },
			},
		},
		m1_5 = {
			name = "Flare Wheel",
			hit = 0.467,
			cancel = 0.833,
			open = 0.867,
			duration = 1.500,
			cooldown = 0.867,
			timeline = {
				{ at = "hit1", offset = -0.17, pitch = 0.7, sound = "whoosh", trail = true },
				{
					at = "hit1",
					fov = 2,
					pitch = 0.8,
					punch = { 0, 2, -0.8 },
					shake = 0.45,
					sound = "impact",
					stop = 0.14,
				},
				{ at = "hit1", offset = 0.1, trail = false },
			},
		},
		jump1 = {
			name = "Sparkfall",
			hit = 0.300,
			cancel = 0.400,
			open = 0.483,
			duration = 0.767,
			cooldown = 0.483,
			timeline = {
				{ at = "hit1", offset = -0.17, pitch = 0.95, sound = "whoosh", trail = true },
				{ at = "hit1", punch = { 0, 1.2, 0.4 }, shake = 0.3, sound = "impact", stop = 0.07 },
				{ at = "hit1", offset = 0.13, trail = false },
			},
		},
		jump2 = {
			name = "Comet Drop",
			hit = 0.500,
			cancel = 0.633,
			open = 0.900,
			duration = 1.250,
			cooldown = 0.900,
			timeline = {
				{ at = "hit1", offset = -0.37, pitch = 0.65, sound = "whoosh", trail = true },
				{ at = "hit1", always = true, punch = { -1.8, 0, 0.6 }, shake = 0.65, sound = "impact", stop = 0.12 },
				{ at = "hit1", offset = 0.05, trail = false },
			},
		},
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
