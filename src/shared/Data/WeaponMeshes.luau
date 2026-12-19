--!strict
-- where each wooden mesh sits in the hand, written by build_weapons.py
-- size is the true size in studs, so it does not matter what scale the import came in at
export type Entry = { mesh: string, paint: string, size: { number }, at: { number }, left: boolean? }

local WeaponMeshes: { [string]: { Entry } } = {
	blade = {
		{ mesh = "blade_main", paint = "main", size = { 0.2012, 0.5818, 3.6499 }, at = { 0.0015, 0.0408, -2.5389 } },
		{ mesh = "blade_trim", paint = "trim", size = { 0.599, 0.7881, 1.563 }, at = { 0.0003, 0.0007, 0.0424 } },
		{ mesh = "blade_grip", paint = "grip", size = { 0.3136, 0.3745, 1.2429 }, at = { 0.0, -0.0, 0.0291 } },
	},
	claws = {
		{ mesh = "claws_main", paint = "main", size = { 1.1054, 0.5039, 1.8057 }, at = { 0.0014, 0.2042, -1.3366 } },
		{ mesh = "claws_trim", paint = "trim", size = { 1.2068, 0.8584, 0.9478 }, at = { -0.0002, 0.2443, -0.1181 } },
		{ mesh = "claws_grip", paint = "grip", size = { 1.34, 1.26, 1.0232 }, at = { 0.0, 0.06, -0.171 } },
	},
	daggers = {
		{
			mesh = "daggers_main",
			paint = "main",
			size = { 0.1765, 0.5389, 1.8032 },
			at = { -0.0068, -0.0011, -1.3972 },
		},
		{ mesh = "daggers_trim", paint = "trim", size = { 0.2903, 1.0603, 1.4352 }, at = { 0.0005, 0.0022, 0.0412 } },
		{ mesh = "daggers_grip", paint = "grip", size = { 0.2964, 0.2964, 0.7 }, at = { -0.0, -0.0, 0.04 } },
	},
	greatsword = {
		{ mesh = "greatsword_main", paint = "main", size = { 0.64, 1.1862, 5.1638 }, at = { 0.0, 0.0006, -3.3019 } },
		{
			mesh = "greatsword_trim",
			paint = "trim",
			size = { 0.5756, 2.6118, 2.756 },
			at = { -0.0006, -0.001, 0.1207 },
		},
		{ mesh = "greatsword_grip", paint = "grip", size = { 0.4234, 0.4234, 1.5237 }, at = { -0.0, 0.0, 0.2249 } },
	},
	hammer = {
		{ mesh = "hammer_main", paint = "main", size = { 1.59, 2.8846, 1.8143 }, at = { -0.045, -0.0012, -3.8928 } },
		{ mesh = "hammer_trim", paint = "trim", size = { 1.4885, 2.4478, 6.1401 }, at = { 0.0003, 0.002, -1.6694 } },
		{ mesh = "hammer_grip", paint = "grip", size = { 0.5106, 0.5113, 3.7777 }, at = { 0.0001, 0.001, -1.1021 } },
	},
	lute = {
		{ mesh = "lute_main", paint = "main", size = { 0.6805, 1.8992, 5.9946 }, at = { -0.0052, -0.0003, -1.0505 } },
		{ mesh = "lute_trim", paint = "trim", size = { 0.9806, 1.9593, 6.214 }, at = { -0.0998, -0.0015, -1.0929 } },
		{ mesh = "lute_grip", paint = "grip", size = { 0.035, 0.34, 2.3468 }, at = { 0.32, 0.0, -0.1559 } },
		{ mesh = "lute_string", paint = "string", size = { 0.0785, 0.5527, 4.6008 }, at = { 0.3737, 0.0, -1.2201 } },
	},
	rapier = {
		{ mesh = "rapier_main", paint = "main", size = { 1.08, 0.9487, 4.5699 }, at = { 0.0, 0.0, -2.7149 } },
		{ mesh = "rapier_trim", paint = "trim", size = { 1.1193, 1.6256, 1.8872 }, at = { 0.0036, 0.0979, -0.0597 } },
		{ mesh = "rapier_grip", paint = "grip", size = { 0.2756, 0.2756, 0.92 }, at = { 0.0, -0.0, 0.07 } },
	},
	scythe = {
		{ mesh = "scythe_main", paint = "main", size = { 0.56, 3.6011, 2.7807 }, at = { 0.0, -1.3892, -3.4608 } },
		{ mesh = "scythe_trim", paint = "trim", size = { 0.4677, 1.2782, 6.72 }, at = { -0.0015, 0.4486, -1.1587 } },
		{ mesh = "scythe_grip", paint = "grip", size = { 0.4455, 0.5571, 4.2439 }, at = { 0.0004, 0.0654, -1.537 } },
	},
	staff = {
		{ mesh = "staff_main", paint = "main", size = { 0.3838, 0.4251, 5.7726 }, at = { 0.0001, -0.0009, -0.7262 } },
		{ mesh = "staff_trim", paint = "trim", size = { 1.291, 1.2051, 7.5242 }, at = { 0.0191, -0.1199, -1.3427 } },
		{ mesh = "staff_grip", paint = "grip", size = { 0.4854, 0.4861, 4.1739 }, at = { 0.0003, 0.0009, -1.502 } },
		{ mesh = "staff_water", paint = "water", size = { 0.84, 0.84, 0.84 }, at = { -0.0, 0.0, -4.25 } },
	},
	sword_shield = {
		{
			mesh = "sword_shield_main",
			paint = "main",
			size = { 0.2195, 0.6652, 3.0039 },
			at = { 0.0035, 0.0004, -2.1996 },
		},
		{
			mesh = "sword_shield_trim",
			paint = "trim",
			size = { 0.3627, 1.4839, 1.6074 },
			at = { -0.0019, -0.0014, 0.0342 },
		},
		{ mesh = "sword_shield_grip", paint = "grip", size = { 0.358, 0.358, 0.9114 }, at = { -0.0, 0.0, 0.0193 } },
		{
			mesh = "sword_shield_left_main",
			paint = "main",
			size = { 0.7713, 3.756, 2.389 },
			at = { -0.7352, -0.0241, -0.0033 },
			left = true,
		},
		{
			mesh = "sword_shield_left_trim",
			paint = "trim",
			size = { 0.5358, 4.0611, 2.6303 },
			at = { -0.5751, -0.0437, 0.001 },
			left = true,
		},
		{
			mesh = "sword_shield_left_grip",
			paint = "grip",
			size = { 0.7032, 0.8172, 0.9473 },
			at = { -0.1725, 0.0, -0.0012 },
			left = true,
		},
	},
}

return WeaponMeshes
