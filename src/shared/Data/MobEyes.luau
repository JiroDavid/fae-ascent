--!strict
-- what glows on an enemy at night: the eyes that are painted on it, the lamp on the antler of the wendigo, the seed in
-- the throat of the spitter, which shows when its petals open. Places are taken from art/mobs/<kind>.py, in studs of
-- the rig before its scale, from the ground under it and facing -z: { x, y, z }
export type Eye = { part: string, at: { { number } }, radius: number, color: { number } }

local NewMobs = require("./NewMobs")

local eyes = {
	boar = {
		{ part = "Head", at = { { -0.44, 2.47, -2.4 }, { 0.44, 2.47, -2.4 } }, radius = 0.1, color = { 255, 194, 74 } },
	},
	ridge_wolf = {
		{
			part = "Head",
			at = { { -0.235, 2.82, -2.56 }, { 0.235, 2.82, -2.56 } },
			radius = 0.07,
			color = { 255, 194, 74 },
		},
	},
	wolf = {
		{
			part = "Head",
			at = { { -0.285, 3.475, -2.735 }, { 0.285, 3.475, -2.735 } },
			radius = 0.1,
			color = { 255, 194, 74 },
		},
	},
	wendigo_new = {
		{
			part = "Head",
			at = { { -0.2, 6.79, -1.39 }, { 0.2, 6.79, -1.39 } },
			radius = 0.06,
			color = { 150, 205, 255 },
		},
	},
	wendigo = {
		{
			part = "Head",
			at = { { -0.235, 4.715, -0.985 }, { 0.235, 4.715, -0.985 } },
			radius = 0.08,
			color = { 255, 199, 101 },
		},
		{ part = "Lamp", at = { { -0.98, 4.83, -0.86 } }, radius = 0.15, color = { 255, 199, 101 } },
	},
	oni = {
		{
			part = "Head",
			at = { { -0.225, 4.915, -0.87 }, { 0.225, 4.915, -0.87 } },
			radius = 0.085,
			color = { 255, 180, 58 },
		},
	},
	spitter = {
		{ part = "Head", at = { { 0, 3.86, -0.72 } }, radius = 0.2, color = { 167, 200, 100 } },
	},
} :: { [string]: { Eye } }

return NewMobs.dress(eyes)
