--!strict
-- the kit of the spear: the damage is that of the undra kit (Kits/borrow), the clips are its own
-- (Data/Clips6Spear from art/combat/r6/races6/night_spear.py) and the combo has the times of those clips. The timelines
-- here put trail and sound on the drawn blow (docs/combat/WEAPON_TYPES.md)
local Borrow = require("./borrow")

-- one blow: the trail from `on` seconds before the hit to `off` seconds after it
local function blow(on: number, off: number, pitch: number, hit: { [string]: any }): { any }
	hit.at = "hit1"
	return {
		{ at = "hit1", offset = -on, pitch = pitch, sound = "whoosh", trail = true },
		hit,
		{ at = "hit1", offset = off, trail = false },
	}
end

return Borrow.kit({
	from = "undra",
	kit = require("./undra"),
	weapon = "spear",
	moves = {
		m1_1 = {
			hit = 0.283,
			open = 0.550,
			cancel = 0.467,
			duration = 0.867,
			name = "Probe",
			timeline = blow(0.1, 0.1, 1.15, { push = 9, shake = 0.22, stop = 0.05, punch = { -0.6, 0.8, -0.4 } }),
		},
		m1_2 = {
			hit = 0.317,
			open = 0.583,
			cancel = 0.500,
			duration = 0.933,
			name = "Return",
			timeline = blow(0.05, 0.067, 1.05, { push = 9, shake = 0.24, stop = 0.05, punch = { 0, 0, -1.1 } }),
		},
		m1_3 = {
			hit = 0.333,
			open = 0.683,
			cancel = 0.600,
			duration = 0.967,
			name = "Butt Strike",
			timeline = blow(0.1, 0.083, 0.95, {
				pitch = 1.3,
				push = 11,
				shake = 0.34,
				sound = "impact",
				stop = 0.075,
				volume = 0.35,
				punch = { -0.3, 1.2, -0.3 },
			}),
		},
		m1_4 = {
			hit = 0.317,
			again = { 0.517 },
			open = 0.850,
			cancel = 0.767,
			duration = 1.183,
			name = "Coiling Turn",
			timeline = {
				{ at = "hit1", offset = -0.117, pitch = 1.1, sound = "whoosh", trail = true },
				{ at = "hit1", push = 8, shake = 0.2, stop = 0.03, punch = { -1, 0, -0.3 } },
				{ at = "hit2", offset = -0.1, pitch = 1.3, sound = "whoosh" },
				{ at = "hit2", shake = 0.3, stop = 0.06, punch = { -0.8, 0.9, -0.5 } },
				{ at = "hit2", offset = 0.1, trail = false },
			},
		},
		m1_5 = {
			hit = 0.517,
			open = 1.050,
			cancel = 0.967,
			duration = 1.400,
			name = "Gate Piercer",
			timeline = {
				-- the wheel over his head is heard before the fall
				{ at = "hit1", offset = -0.3, pitch = 1.2, sound = "whoosh", volume = 0.4 },
				{ at = "hit1", offset = -0.117, pitch = 0.85, sound = "whoosh", trail = true },
				{
					at = "hit1",
					always = true,
					fov = 2,
					pitch = 1.1,
					punch = { 0, -1.6, -0.6 },
					push = 16,
					shake = 0.45,
					sound = "impact",
					stop = 0.12,
				},
				{ at = "hit1", offset = 0.067, trail = false },
			},
		},
		jump1 = {
			name = "Falling Feather",
			timeline = blow(0.133, 0.167, 1.25, {
				always = true,
				pitch = 1.3,
				punch = { -1, 0.2, -0.4 },
				shake = 0.2,
				sound = "impact",
				stop = 0.05,
				volume = 0.35,
			}),
		},
		jump2 = {
			name = "Nail Down",
			timeline = blow(0.1, 0.067, 0.7, {
				always = true,
				fov = 3,
				pitch = 0.85,
				punch = { 0, -1.8, 0 },
				shake = 0.65,
				sound = "impact",
				stop = 0.12,
			}),
		},
		q = {
			name = "Planted Spear",
			about = "Vault around the planted spear, then reap a ring around you.",
			timeline = {
				-- the butt stamps down, then he goes round the shaft
				{ at = 0.13, pitch = 0.8, sound = "impact", volume = 0.3 },
				{ at = 0.22, pitch = 1.2, sound = "whoosh", volume = 0.5 },
				{ at = "hit1", offset = -0.1, pitch = 0.95, sound = "whoosh", trail = true },
				{
					at = "hit1",
					fov = 2,
					pitch = 0.9,
					punch = { -1, 0, -0.6 },
					shake = 0.4,
					sound = "impact",
					stop = 0.08,
				},
				{ at = "hit1", offset = 0.17, trail = false },
			},
		},
		e = {
			name = "Wide Berth",
			about = "Whirl the spear overhead, then shove everyone away with the shaft.",
			timeline = {
				{ at = 0.2, pitch = 1.15, sound = "whoosh", trail = true, volume = 0.5 },
				{ at = 0.43, trail = false },
				{ at = "hit1", offset = -0.067, pitch = 0.8, sound = "whoosh" },
				{
					at = "hit1",
					fov = 3,
					pitch = 0.9,
					punch = { 0, 0, -1.4 },
					shake = 0.45,
					sound = "impact",
					stop = 0.08,
				},
			},
		},
		r = {
			name = "Hooked Point",
			about = "Cast the point far ahead, then haul the foes there back to you.",
			timeline = {
				{ at = "hit1", offset = -0.1, pitch = 1.1, sound = "whoosh", trail = true },
				{ at = "hit1", push = 10, punch = { 0, -0.8, -0.8 }, shake = 0.25, stop = 0.05 },
				{ at = "hit1", offset = 0.067, trail = false },
				{ at = "hit2", offset = -0.13, pitch = 0.7, sound = "whoosh", trail = true },
				{
					at = "hit2",
					fov = 3,
					pitch = 0.85,
					punch = { 1, -1.6, 1.2 },
					push = -12,
					shake = 0.5,
					sound = "impact",
					stop = 0.09,
				},
				{ at = "hit2", offset = 0.083, trail = false },
			},
		},
		c = {
			name = "Dragon Sweep",
			about = "A leaping chop, then a rising sweep, each carrying foes down the road.",
			timeline = {
				{ at = 0.33, pitch = 1.2, sound = "whoosh", volume = 0.45 },
				{ at = "hit1", offset = -0.117, pitch = 0.75, sound = "whoosh", trail = true },
				{
					at = "hit1",
					fov = 2,
					pitch = 1,
					punch = { 0, -1.6, 0 },
					push = 12,
					shake = 0.4,
					sound = "impact",
					stop = 0.08,
				},
				{ at = "hit1", offset = 0.083, trail = false },
				{ at = "hit2", offset = -0.117, pitch = 0.65, sound = "whoosh", trail = true },
				{
					at = "hit2",
					fov = 4,
					pitch = 0.7,
					punch = { -0.6, 2, 0 },
					push = 18,
					shake = 0.6,
					sound = "impact",
					stop = 0.12,
				},
				{ at = "hit2", offset = 0.1, trail = false },
			},
		},
		x = {
			name = "Heaven Splitter",
			about = "Rip up into the sky and fall on the point. Foes are stunned, then struck again.",
			timeline = {
				-- the two wheels over his head
				{ at = 0.67, pitch = 0.9, sound = "whoosh", trail = true, volume = 0.6 },
				{ at = 1.05, trail = false },
				{ at = "hit1", offset = -0.117, fov = -6, pitch = 0.7, sound = "whoosh", trail = true },
				{
					at = "hit1",
					always = true,
					pitch = 0.7,
					punch = { 0, 1.5, 0 },
					shake = 0.5,
					sound = "impact",
					stop = 0.08,
				},
				{ at = 1.75, pitch = 1, sound = "whoosh", volume = 0.5 },
				{ at = 2.2, trail = false },
				{ at = "hit2", offset = -0.17, fov = -4, pitch = 0.6, sound = "whoosh", trail = true },
				{
					at = "hit2",
					always = true,
					fov = 7,
					pitch = 0.6,
					punch = { 0, -2.6, 0 },
					shake = 0.85,
					sound = "impact",
					stop = 0.18,
					volume = 0.9,
				},
				{ at = "hit2", offset = 0.067, trail = false },
			},
		},
	},
})
