--!strict
-- catalog asset ids; layered entries are 3D clothing that bends with the limbs
return {
	outfits = {
		{
			name = "Night Ronin",
			shirt = 15380401068,
			pants = 18644719321,
			extras = {
				{ 12472522420, "Pants", true },
				{ 71316205961789, "Jacket", true },
				{ 107659474292080, "Neck", false },
			},
			-- soft clothes bulge over the six block body, so it wears pieces of our own kit (Keepsakes.Outfit)
			six = {
				shirt = { 38, 40, 48 },
				pants = { 26, 27, 33 },
				wear = { "Vest", "Sash", "FlowScarf", "Bracers", "Boots" },
				colours = {
					C1 = { 30, 31, 38 },
					C2 = { 22, 23, 29 },
					C3 = { 122, 28, 36 },
					Wrap = { 64, 66, 76 },
					Leather = { 40, 34, 34 },
					Metal = { 150, 156, 168 },
					Trim = { 150, 156, 168 },
				},
			},
		},
		{ name = "Sky Breaker", shirt = 0, pants = 15425685752, extras = { { 129383490770842, "Jacket", true } } },
		{
			name = "Fallen Demon",
			shirt = 85665784306544,
			pants = 125768492680549,
			extras = {
				{ 101168250508988, "Neck", false },
				{ 11301389417, "Hat", false },
				{ 111340954089704, "Back", false },
			},
		},
		{
			name = "Shadow Cloak",
			shirt = 94288089268908,
			pants = 7775873601,
			extras = { { 93607024258498, "Back", false } },
		},
		-- bought from the keepers of the isles and made of our own meshes, see Keepsakes
		{ name = "High Quarter Guard", shirt = 0, pants = 0, extras = {}, item = "outfit_quarter" },
		{ name = "Bridgeweaver's Cloak", shirt = 0, pants = 0, extras = {}, item = "outfit_bridge" },
		{ name = "Emberhand Harness", shirt = 0, pants = 0, extras = {}, item = "outfit_emberhand" },
		{ name = "Mirror Lake Mantle", shirt = 0, pants = 0, extras = {}, item = "outfit_mirror" },
		{ name = "Night Guard", shirt = 0, pants = 0, extras = {}, item = "outfit_night_guard" },
		{ name = "Cloak of the Still Road", shirt = 0, pants = 0, extras = {}, item = "outfit_night_bridge" },
		{ name = "Cold Forge Harness", shirt = 0, pants = 0, extras = {}, item = "outfit_night_harness" },
	},
	hairs = {
		{ name = "My Hair", id = 0 },
		{ name = "White Spikes", id = 15557228576 },
		{ name = "Black Messy", id = 16472459170 },
		{ name = "Blonde Tail", id = 15049864075 },
		{ name = "Silver Spikes", id = 11200344280 },
	},
}
