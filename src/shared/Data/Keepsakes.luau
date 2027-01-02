--!strict
-- what keepsakes look like. They are bought once, kept for good and change nothing in a fight.
-- outfits and belts are cut from the outfit kit the people of the isles wear (Data/NpcKitData), a temper is the light in
-- a blade: its inlay, its glint and the ribbon it leaves (client/BladeTrail)
-- plain numbers, so the rules and their tests read it outside the engine too
type Rgb = { number }
type Colours = { [string]: Rgb }
export type Outfit = { shirt: Rgb, pants: Rgb, wear: { string }, colours: Colours }
-- hang: a piece made for the hand is hung on another part instead: the middle of its first mesh in the body space of
-- NpcKitData, and how much smaller it is there
export type Belt = {
	piece: string,
	colours: Colours,
	hang: { part: string, at: { number }, scale: number }?,
	light: boolean?,
}

local HIP = "LowerTorso"

local Keepsakes = {
	outfits = {} :: { [string]: Outfit },
	belts = {} :: { [string]: Belt },
	tempers = {} :: { [string]: Rgb },
}

-- the colours are those of Osric, Sylvan, Hilda and Selune (Data/NpcLooks), so everybody matches the island. Long robes
-- are left out, stiff cloth and a sprint do not go together
Keepsakes.outfits = {
	outfit_quarter = {
		shirt = { 236, 228, 212 },
		pants = { 70, 52, 40 },
		wear = { "Breastplate", "Pauldrons", "Tabard", "BuckleBelt", "Bracers", "Boots" },
		colours = {
			C1 = { 140, 47, 58 },
			C3 = { 236, 228, 212 },
			Metal = { 196, 202, 208 },
			Trim = { 192, 146, 70 },
			Wrap = { 236, 228, 212 },
			Leather = { 70, 52, 40 },
			Glow = { 255, 214, 120 },
		},
	},
	outfit_bridge = {
		shirt = { 250, 236, 196 },
		pants = { 74, 104, 58 },
		wear = { "Cloak", "Vest", "Sash", "Bracers", "LegWraps" },
		colours = {
			C1 = { 92, 142, 64 },
			C2 = { 74, 104, 58 },
			C3 = { 214, 172, 84 },
			Wrap = { 250, 236, 196 },
			Leather = { 116, 88, 60 },
			Metal = { 214, 172, 84 },
			Trim = { 214, 172, 84 },
		},
	},
	outfit_emberhand = {
		shirt = { 44, 36, 34 },
		pants = { 70, 48, 36 },
		wear = { "Harness", "PauldronBig", "FlowScarf", "StudBelt", "Gloves", "Boots" },
		colours = {
			C3 = { 150, 36, 28 },
			Leather = { 104, 70, 50 },
			Metal = { 64, 58, 60 },
			Trim = { 232, 182, 84 },
		},
	},
	outfit_mirror = {
		shirt = { 36, 40, 78 },
		pants = { 36, 40, 78 },
		wear = { "Mantle", "Vest", "MoonBelt", "Cuffs", "LegWraps" },
		colours = {
			C2 = { 58, 104, 196 },
			C3 = { 200, 210, 228 },
			Fur = { 200, 210, 228 },
			Wrap = { 200, 210, 228 },
			Leather = { 30, 30, 44 },
			Metal = { 172, 180, 204 },
			Trim = { 130, 118, 220 },
		},
	},
	outfit_night_guard = {
		shirt = { 40, 42, 52 },
		pants = { 26, 27, 34 },
		wear = { "Breastplate", "Pauldrons", "Tabard", "BuckleBelt", "Bracers", "Boots" },
		colours = {
			C1 = { 34, 36, 46 },
			C3 = { 58, 56, 74 },
			Metal = { 92, 96, 112 },
			Trim = { 150, 156, 176 },
			Wrap = { 58, 60, 74 },
			Leather = { 34, 31, 36 },
			Glow = { 150, 206, 255 },
		},
	},
	outfit_night_bridge = {
		shirt = { 58, 60, 74 },
		pants = { 30, 32, 42 },
		wear = { "Cloak", "Vest", "Sash", "Bracers", "LegWraps" },
		colours = {
			C1 = { 44, 50, 66 },
			C2 = { 24, 25, 33 },
			C3 = { 92, 96, 112 },
			Wrap = { 58, 60, 74 },
			Leather = { 34, 31, 36 },
			Metal = { 92, 96, 112 },
			Trim = { 150, 156, 176 },
		},
	},
	outfit_night_harness = {
		shirt = { 30, 31, 38 },
		pants = { 28, 27, 32 },
		wear = { "Harness", "PauldronBig", "FlowScarf", "StudBelt", "Gloves", "Boots" },
		colours = {
			C3 = { 74, 84, 110 },
			Leather = { 34, 31, 36 },
			Metal = { 92, 96, 112 },
			Trim = { 150, 156, 176 },
		},
	},
}

Keepsakes.belts = {
	belt_lantern = {
		piece = "Lantern",
		colours = { Metal = { 64, 58, 60 }, Glow = { 255, 214, 120 } },
		hang = { part = HIP, at = { -1.16, 1.85, 0.3 }, scale = 0.65 },
		light = true,
	},
	belt_tome = {
		piece = "Tome",
		colours = { Leather = { 140, 47, 58 }, Metal = { 192, 146, 70 }, Trim = { 192, 146, 70 } },
		hang = { part = HIP, at = { 1.2, 1.95, 0.1 }, scale = 0.6 },
	},
	belt_pouches = {
		piece = "Pouches",
		colours = { Leather = { 88, 62, 44 }, Trim = { 214, 172, 84 }, Glow = { 74, 104, 58 }, Wood = { 116, 88, 60 } },
	},
	belt_orb = {
		piece = "OrbCharm",
		colours = { Metal = { 172, 180, 204 }, Ink = { 36, 40, 78 }, Glow = { 150, 206, 255 } },
	},
	belt_cold_lantern = {
		piece = "Lantern",
		colours = { Metal = { 64, 58, 60 }, Glow = { 150, 206, 255 } },
		hang = { part = HIP, at = { -1.16, 1.85, 0.3 }, scale = 0.65 },
		light = true,
	},
	belt_black_tome = {
		piece = "Tome",
		colours = { Leather = { 30, 30, 38 }, Metal = { 150, 156, 176 }, Trim = { 150, 156, 176 } },
		hang = { part = HIP, at = { 1.2, 1.95, 0.1 }, scale = 0.6 },
	},
}

Keepsakes.tempers = {
	temper_bone = { 232, 226, 210 },
	temper_dusk = { 150, 112, 236 },
	temper_dew = { 96, 224, 104 },
	temper_lantern = { 255, 190, 90 },
	temper_lake = { 120, 190, 255 },
	temper_crucible = { 255, 96, 40 },
	temper_thorn = { 170, 230, 90 },
}

return Keepsakes
