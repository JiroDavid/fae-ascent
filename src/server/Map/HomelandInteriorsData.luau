--!strict
-- Which homeland buildings get a furnished interior, and which design. Buildings are found by homeland and the
-- room centre (Forge) or pivot (kit houses) within 6 studs, so a rebuild of the town keeps the picks.
local V = Vector3.new

return {
	picks = {
		{
			homeland = "Forge",
			at = V(1858, 19, -3231),
			design = "alehall",
			menu = "Ember Ale, Coal-stout, Harbour Grog",
			tables = 5,
		},
		{
			homeland = "Forge",
			at = V(1787, 17, -3249),
			design = "tradehall",
			menu = "Coal-stout, Ember Ale",
			stacks = 6,
		},
		{ homeland = "Forge", at = V(1617, 17, -3352), design = "guildhall", menu = "Dockers' Stout, Smoked Mead" },
		{
			homeland = "Forge",
			at = V(1687, 24, -3349),
			design = "alehall",
			menu = "Ironroot Mead, Ember Ale",
			tables = 3,
		},
		{ homeland = "Forge", at = V(1929, 50, -3583), design = "guildhall", menu = "Guild Stout, Forgefire Whisky" },
		{ homeland = "Forge", at = V(1642, 35, -3652), design = "smithy" },
		{ homeland = "Forge", at = V(1551, 42, -3762), design = "smithy", light = false },
		{
			homeland = "Forge",
			at = V(1475, 44, -3804),
			design = "alehall",
			menu = "Slag Porter, Ember Ale, Ironroot Mead",
			tables = 4,
		},
		{ homeland = "Forge", at = V(1740, 58, -3766), design = "tradehall", menu = "Ember Ale", stacks = 3 },
		{ homeland = "Forge", at = V(2702, 264, -4713), design = "smithy", light = false },
		{
			homeland = "Forge",
			at = V(2695, 266, -4785),
			design = "alehall",
			menu = "Crater Stout, Lava Rum",
			tables = 3,
		},
		{ homeland = "Forge", at = V(1855, 49, -3634), design = "guildhall", menu = "Garrison Ale, Black Mead" },
		{ homeland = "Forge", at = V(2270, 42, -3357), design = "smithy", light = false },
		{ homeland = "Forge", at = V(1602, 35, -3674), design = "tradehall", menu = "Coal-stout", stacks = 4 },
		{
			homeland = "Forge",
			at = V(1649, 28, -3444),
			design = "bunkhouse",
			light = false,
			menu = "Ember Ale, Hot Broth",
		},
		{
			homeland = "Forge",
			at = V(1938, 24, -3280),
			design = "bunkhouse",
			light = false,
			menu = "Harbour Grog, Fish Stew",
			bunks = 5,
		},
		{
			homeland = "Forge",
			at = V(1814, 21, -3343),
			design = "alehall",
			menu = "Quayside Porter, Ember Ale",
			tables = 3,
		},
		{ homeland = "Forge", at = V(1725, 60, -3913), design = "guildhall", menu = "Runewine, Smoked Mead" },
		{ homeland = "Forge", at = V(1946, 54, -3645), design = "tradehall", menu = "Ember Ale", stacks = 3 },
		{
			homeland = "Forge",
			at = V(1905, 40, -3495),
			design = "alehall",
			menu = "Anvil Bitter, Coal-stout",
			tables = 4,
		},
		{ homeland = "Forge", at = V(2171, 43, -3396), design = "smithy", light = false },
		{
			homeland = "Forge",
			at = V(2078, 25, -3250),
			design = "bunkhouse",
			light = false,
			menu = "Harbour Grog, Hot Broth",
		},
	} :: { any },
}
