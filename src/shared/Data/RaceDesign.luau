--!strict
-- design notes for the nine races (from Jiro's race sheet art/refs/vibe/race_design_sheet.jpeg), for NPCs now and
-- the player character pass later. Palettes stay within each homeland; Melodin pink lives on the character only.

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

export type Race = {
	homeland: string,
	hair: string,
	features: string,
	outfit: string,
	weapon: string,
	palette: { Color3 },
	npcKit: { string }, -- NpcKit pieces and extras that carry the look
}

return {
	Cindren = {
		homeland = "forge",
		hair = "red, spiky, swept back",
		features = "short curved dark horns",
		outfit = "dark red layered armour over soot leathers, long red scarf",
		weapon = "greatsword over the shoulder",
		palette = { rgb(168, 40, 30), rgb(150, 36, 28), rgb(44, 36, 34), rgb(232, 182, 84) },
		npcKit = { "HairSpiky", "horns", "FlowScarf", "Breastplate", "Pauldrons", "Boots" },
	},
	Terran = {
		homeland = "forge",
		hair = "dark brown, mostly hidden",
		features = "stocky and broad; horned great helm",
		outfit = "full brown stone-like plate with riveted lames",
		weapon = "big kite shield and a longsword",
		palette = { rgb(120, 96, 74), rgb(88, 70, 56), rgb(200, 160, 90), rgb(200, 186, 160) },
		npcKit = { "Helm", "horns", "Breastplate", "Pauldrons", "Faulds", "Greaves", "Gauntlets" },
	},
	Forgekin = {
		homeland = "forge",
		hair = "white or silver, tousled; braided beards on the old",
		features = "goggles on the brow",
		outfit = "silver plate over leather, tool belts and pouches",
		weapon = "war hammer",
		palette = { rgb(170, 172, 180), rgb(232, 232, 236), rgb(88, 60, 46), rgb(232, 182, 84) },
		npcKit = { "Goggles", "BeardBraided", "Breastplate", "Pauldrons", "StudBelt", "Pouches" },
	},
	Zephyrin = {
		homeland = "elder",
		hair = "leaf green, feathered",
		features = "pointed ears that read as small wing tips",
		outfit = "green tunic or layered vest, wraps, tall boots",
		weapon = "bow on the back and a rapier",
		palette = { rgb(96, 168, 80), rgb(74, 104, 58), rgb(214, 172, 84), rgb(250, 236, 196) },
		npcKit = { "EarsElf", "HairMessy", "Vest", "TatteredSkirt", "Bracers", "Boots" },
	},
	Felyn = {
		homeland = "elder",
		hair = "golden yellow, long or in a bun",
		features = "cat ears and a tail; claw gloves",
		outfit = "fur-trimmed brown leathers",
		weapon = "claws",
		palette = { rgb(214, 172, 84), rgb(116, 88, 60), rgb(250, 236, 196), rgb(88, 62, 44) },
		npcKit = { "EarsCat", "tail", "Mantle", "Vest", "Gloves" },
	},
	Melodin = {
		homeland = "elder",
		hair = "soft pink with cat-ear tufts",
		features = "cat ears",
		outfit = "pink dress led look with slight cream and gold accents (decided by Jiro 2026-12-19)",
		weapon = "lute and an open spellbook",
		palette = { rgb(232, 170, 186), rgb(226, 160, 178), rgb(250, 236, 196), rgb(214, 172, 84) },
		npcKit = { "EarsCat", "HairBraids", "Robe", "Sash", "Tome", "lute" },
	},
	Undra = {
		homeland = "moon",
		hair = "long flowing blue",
		features = "antler-coral crown",
		outfit = "layered blue robes with silver trim",
		weapon = "orb staff and a book",
		palette = { rgb(96, 150, 226), rgb(58, 104, 196), rgb(36, 40, 78), rgb(200, 210, 228) },
		npcKit = { "HairLong", "coral", "Robe", "FlowScarf", "Cuffs" },
	},
	Noxling = {
		homeland = "moon",
		hair = "violet, shaggy",
		features = "curved purple horns, violet eyes",
		outfit = "dark purple long coat with buckles",
		weapon = "scythe and a book",
		palette = { rgb(110, 80, 170), rgb(52, 40, 76), rgb(40, 30, 58), rgb(150, 120, 230) },
		npcKit = { "horns", "LongCoat", "BuckleBelt", "Tome" },
	},
	Umbral = {
		homeland = "moon",
		hair = "pale silver under the hood",
		features = "black hood and mask",
		outfit = "dark leathers, harness, torn cloth layers",
		weapon = "twin daggers",
		palette = { rgb(30, 30, 40), rgb(50, 50, 64), rgb(200, 210, 228), rgb(150, 206, 255) },
		npcKit = { "Cowl", "Harness", "TatteredSkirt", "Gauntlets" },
	},
} :: { [string]: Race }
