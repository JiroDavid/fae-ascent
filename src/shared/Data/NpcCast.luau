--!strict
-- who lives in each town: looks (colours from each homeland's own palette only), which looks fill which jobs,
-- and the few named folk who talk. Places come from NpcPlaces (generated), behaviour from NpcLife.client.
local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- { kind, colour, material? }
export type Piece = { any }
export type Look = {
	skin: Color3,
	shirt: Color3,
	sleeve: Color3?,
	pants: Color3,
	hair: number?,
	height: number?,
	width: number?,
	body: string?,
	pieces: { Piece },
}

local HAIR = {
	white = 15557228576,
	black = 16472459170,
	blonde = 15049864075,
	silver = 11200344280,
}

-- Forge: ember reds, soot, leather, brass, steel
local F = {
	ember = rgb(150, 36, 28),
	soot = rgb(44, 36, 34),
	ash = rgb(86, 78, 80),
	leather = rgb(88, 60, 46),
	brass = rgb(232, 182, 84),
	steel = rgb(96, 92, 96),
	iron = rgb(64, 58, 60),
}
-- Moonmere: night blues, violet, silver
local M = {
	blue = rgb(58, 104, 196),
	navy = rgb(36, 40, 78),
	violet = rgb(130, 118, 220),
	silver = rgb(172, 180, 204),
	slate = rgb(62, 58, 74),
	stone = rgb(110, 116, 140),
	glow = rgb(150, 206, 255),
}
-- Elderwood: greens, golds, cream, warm wood
local E = {
	green = rgb(92, 142, 64),
	moss = rgb(88, 124, 56),
	leaf = rgb(74, 104, 58),
	gold = rgb(214, 172, 84),
	cream = rgb(250, 236, 196),
	wood = rgb(116, 88, 60),
	teal = rgb(126, 200, 170),
}
-- Aster: crimson, cream, gold, teal, steel
local A = {
	crimson = rgb(140, 47, 58),
	cream = rgb(236, 228, 212),
	gold = rgb(192, 146, 70),
	teal = rgb(52, 151, 159),
	wood = rgb(87, 72, 58),
	wrap = rgb(70, 52, 40),
	steel = rgb(196, 202, 208),
}

local SKIN = {
	ruddy = rgb(190, 120, 90),
	deep = rgb(120, 80, 56),
	tan = rgb(204, 150, 110),
	cinder = rgb(176, 104, 76),
	silverkin = rgb(176, 176, 184),
	pale = rgb(226, 220, 232),
	undra = rgb(206, 216, 236),
	nox = rgb(204, 190, 228),
	umbral = rgb(70, 66, 84),
	fair = rgb(236, 210, 180),
	zephyr = rgb(222, 214, 170),
	felyn = rgb(230, 196, 130),
	warm = rgb(214, 160, 120),
}

local Cast = {}

Cast.looks = {
	-- Forge Mountains (Cindren, Terran, Forgekin)
	forge_smith = { skin = SKIN.ruddy, shirt = F.soot, sleeve = SKIN.ruddy, pants = F.leather, hair = HAIR.black, height = 1.3, width = 1.28,
		pieces = { { "apron", F.leather, "Leather" }, { "belt", F.brass }, { "beard", rgb(40, 32, 30) }, { "gloves", F.soot } } },
	forge_smith2 = { skin = SKIN.deep, shirt = F.ember, sleeve = SKIN.deep, pants = F.iron, height = 1.28, width = 1.3,
		pieces = { { "apron", rgb(70, 48, 36), "Leather" }, { "beard", rgb(110, 104, 100) }, { "cap", F.soot }, { "gloves", F.leather } } },
	forge_smithess = { body = "woman", skin = SKIN.cinder, shirt = F.soot, sleeve = SKIN.cinder, pants = F.leather, hair = HAIR.black, height = 1.24, width = 1.18,
		pieces = { { "apron", F.leather, "Leather" }, { "belt", F.brass }, { "gloves", F.soot }, { "scarf", F.ember, "Fabric" } } },
	forge_merchant = { skin = SKIN.tan, shirt = F.ember, pants = F.soot, hair = HAIR.black, height = 0.95, width = 1.05,
		pieces = { { "tabard", F.ember, "Fabric" }, { "trim", F.brass }, { "belt", F.leather } } },
	forge_guard = { skin = SKIN.cinder, shirt = F.steel, pants = F.soot, height = 1.0, width = 1.1,
		pieces = { { "tabard", F.ember, "Fabric" }, { "trim", F.brass }, { "pauldrons", F.steel, "Metal" }, { "helm", F.steel, "Metal" }, { "belt", F.leather } } },
	forge_folk = { body = "woman", skin = SKIN.warm, shirt = F.ash, pants = F.ember, height = 0.92, width = 1.0,
		pieces = { { "hood", F.ember, "Fabric" }, { "skirt", F.ember, "Fabric" }, { "belt", F.leather } } },
	forge_kin = { skin = SKIN.silverkin, shirt = F.leather, pants = F.soot, hair = HAIR.silver, height = 0.93, width = 1.04,
		pieces = { { "scarf", F.ember, "Fabric" }, { "belt", F.brass } } },
	forge_miner = { skin = SKIN.tan, shirt = F.soot, pants = F.leather, height = 0.9, width = 1.12,
		pieces = { { "cap", F.leather, "Leather" }, { "beard", rgb(60, 44, 36) }, { "belt", F.brass }, { "gloves", F.leather } } },

	-- Moonmere (Undra, Noxling, Umbral)
	moon_keeper = { skin = SKIN.undra, shirt = M.navy, sleeve = M.blue, pants = M.slate, hair = HAIR.white,
		pieces = { { "sash", M.violet, "Fabric" }, { "belt", M.silver, "Metal" } } },
	moon_robe = { body = "woman", skin = SKIN.nox, shirt = M.blue, pants = M.navy, hair = HAIR.silver,
		pieces = { { "skirt", M.blue, "Fabric" }, { "trim", M.silver }, { "rune", M.glow } } },
	moon_fisher = { skin = SKIN.pale, shirt = M.stone, sleeve = SKIN.pale, pants = M.navy,
		pieces = { { "straw", rgb(172, 168, 150), "Fabric" }, { "belt", M.slate } } },
	moon_shade = { skin = SKIN.umbral, shirt = M.slate, pants = M.navy, hair = HAIR.white,
		pieces = { { "cape", M.blue, "Fabric" }, { "belt", M.silver, "Metal" } } },
	moon_folk = { body = "woman", skin = SKIN.pale, shirt = M.violet, pants = M.navy, hair = HAIR.silver,
		pieces = { { "scarf", M.silver, "Fabric" } } },
	moon_warden = { body = "woman", skin = SKIN.undra, shirt = M.silver, pants = M.navy,
		pieces = { { "tabard", M.blue, "Fabric" }, { "rune", M.glow }, { "hood", M.navy, "Fabric" }, { "belt", M.slate } } },

	-- Elderwood (Zephyrin, Felyn)
	elder_gardener = { skin = SKIN.zephyr, shirt = E.green, pants = E.wood, hair = HAIR.blonde,
		pieces = { { "apron", E.moss, "Fabric" }, { "straw", E.gold, "Fabric" }, { "ears", SKIN.zephyr } } },
	elder_herbalist = { body = "woman", skin = SKIN.fair, shirt = E.cream, sleeve = E.green, pants = E.moss, hair = HAIR.blonde,
		pieces = { { "sash", E.gold, "Fabric" }, { "ears", SKIN.fair } } },
	elder_felyn = { body = "woman", skin = SKIN.felyn, shirt = E.wood, pants = E.green, hair = HAIR.blonde,
		pieces = { { "cat", E.gold }, { "belt", E.leaf } } },
	elder_warden = { skin = SKIN.fair, shirt = E.moss, sleeve = E.wood, pants = E.leaf, hair = HAIR.blonde,
		pieces = { { "cape", E.green, "Fabric" }, { "ears", SKIN.fair }, { "belt", E.gold } } },
	elder_folk = { skin = rgb(240, 220, 190), shirt = E.gold, pants = E.leaf, hair = HAIR.blonde,
		pieces = { { "scarf", E.teal, "Fabric" }, { "ears", rgb(240, 220, 190) } } },
	elder_robe = { body = "woman", skin = SKIN.zephyr, shirt = E.cream, pants = E.green,
		pieces = { { "skirt", E.green, "Fabric" }, { "trim", E.gold }, { "hood", E.moss, "Fabric" } } },

	-- Aster, the shared city: every race passes through, so skins mix; clothes stay in Aster's colours
	aster_guard = { skin = SKIN.tan, shirt = A.steel, pants = A.wrap, height = 1.02, width = 1.06,
		pieces = { { "tabard", A.crimson, "Fabric" }, { "trim", A.gold }, { "pauldrons", A.steel, "Metal" }, { "helm", A.steel, "Metal" } } },
	aster_trainee = { skin = SKIN.warm, shirt = A.cream, pants = A.wood, hair = HAIR.black,
		pieces = { { "belt", A.crimson } } },
	aster_trainee2 = { body = "woman", skin = SKIN.undra, shirt = A.cream, pants = A.wrap, hair = HAIR.white,
		pieces = { { "belt", A.teal }, { "gloves", A.wrap } } },
	aster_scholar = { body = "woman", skin = SKIN.fair, shirt = A.teal, pants = A.wrap, hair = HAIR.silver,
		pieces = { { "skirt", A.teal, "Fabric" }, { "trim", A.cream }, { "rune", rgb(90, 222, 226) } } },
	aster_merchant = { skin = SKIN.ruddy, shirt = A.crimson, pants = A.wrap, hair = HAIR.black,
		pieces = { { "apron", A.cream, "Fabric" }, { "belt", A.wood } } },
	aster_folk = { body = "woman", skin = SKIN.felyn, shirt = A.cream, pants = A.wood, hair = HAIR.blonde,
		pieces = { { "scarf", A.teal, "Fabric" } } },
	aster_folk2 = { skin = SKIN.deep, shirt = A.wrap, pants = A.steel, hair = HAIR.black,
		pieces = { { "cape", A.crimson, "Fabric" }, { "belt", A.gold } } },
	aster_folk3 = { body = "woman", skin = SKIN.nox, shirt = A.teal, sleeve = A.cream, pants = A.wrap, hair = HAIR.silver,
		pieces = { { "sash", A.crimson, "Fabric" } } },
	aster_baker = { body = "woman", skin = SKIN.warm, shirt = A.cream, sleeve = A.cream, pants = A.wrap, hair = HAIR.blonde,
		pieces = { { "apron", A.crimson, "Fabric" }, { "cap", A.cream, "Fabric" } } },
	aster_smith = { skin = SKIN.tan, shirt = A.wrap, sleeve = SKIN.tan, pants = A.wood, hair = HAIR.black, width = 1.08,
		pieces = { { "apron", rgb(70, 52, 40), "Leather" }, { "gloves", A.wrap } } },
} :: { [string]: Look }

-- which looks do which job in each place
Cast.pools = {
	forge = {
		smith = { "forge_smith", "forge_smith2", "forge_smithess" },
		keeper = { "forge_merchant", "forge_kin" },
		stall = { "forge_merchant", "forge_kin" },
		guard = { "forge_guard" },
		walk = { "forge_folk", "forge_kin", "forge_miner", "forge_merchant", "forge_smith2" },
		sit = { "forge_miner", "forge_folk", "forge_kin", "forge_smith" },
		idle = { "forge_folk", "forge_kin", "forge_miner" },
	},
	moon = {
		keeper = { "moon_keeper", "moon_robe" },
		stall = { "moon_keeper" },
		fisher = { "moon_fisher" },
		walk = { "moon_folk", "moon_shade", "moon_robe", "moon_fisher", "moon_keeper" },
		sit = { "moon_folk", "moon_shade", "moon_robe" },
		idle = { "moon_folk", "moon_shade", "moon_robe" },
		guard = { "moon_warden" },
		keeperShrine = { "moon_warden" },
	},
	elder = {
		keeper = { "elder_herbalist", "elder_felyn" },
		stall = { "elder_herbalist" },
		gardener = { "elder_gardener" },
		watcher = { "elder_warden" },
		fisher = { "elder_felyn" },
		walk = { "elder_folk", "elder_felyn", "elder_robe", "elder_herbalist", "elder_gardener" },
		sit = { "elder_folk", "elder_felyn", "elder_robe" },
		idle = { "elder_folk", "elder_felyn", "elder_robe" },
	},
	aster = {
		guard = { "aster_guard" },
		trainee = { "aster_trainee", "aster_trainee2" },
		spar = { "aster_trainee", "aster_trainee2" },
		student = { "aster_scholar" },
		smith = { "aster_smith" },
		keeper = { "aster_merchant", "aster_folk", "aster_folk3", "aster_baker" },
		bench = { "aster_folk", "aster_folk2", "aster_folk3", "aster_trainee" },
		walk = { "aster_folk", "aster_folk2", "aster_folk3", "aster_merchant", "aster_scholar", "aster_trainee2" },
		idle = { "aster_folk", "aster_folk2", "aster_folk3" },
	},
} :: { [string]: { [string]: { string } } }

-- chance a place is filled by day and by night; the same hash on every client, so everyone sees the same town
Cast.presence = {
	walk = { 1, 0.45 },
	keeper = { 1, 0.55 },
	stall = { 1, 0 },
	smith = { 0.9, 0.45 },
	sit = { 0.55, 1 },
	bench = { 0.7, 0.25 },
	idle = { 0.8, 0.8 },
	guard = { 1, 1 },
	watcher = { 1, 1 },
	fisher = { 0.9, 0.35 },
	gardener = { 1, 0 },
	spar = { 1, 0 },
	trainee = { 1, 0.3 },
	student = { 1, 0.3 },
} :: { [string]: { number } }

export type Named = {
	id: string,
	name: string,
	title: string,
	home: string,
	kind: string,
	near: Vector3,
	look: string?,
	lines: { string },
}

-- the named folk sit in the planned place of their kind nearest to `near`
Cast.named = {
	{
		id = "hilda", look = "forge_smithess", name = "Hilda Emberhand", title = "Master Smith", home = "forge", kind = "smith",
		near = Vector3.new(2122, 37, -3401),
		lines = {
			"Mind the sparks. Every blade on this street was quenched in the mountain's own fire.",
			"Steel holds an edge. A rune holds a promise. A good sword needs both.",
			"Bring me ore from the deep vents and I will show you what a hammer can sing.",
		},
	},
	{
		id = "brannoc", look = "forge_guard", name = "Captain Brannoc", title = "Gate Warden", home = "forge", kind = "guard",
		near = Vector3.new(2350, 257, -4420),
		lines = {
			"The Ember Gate has never fallen. Not to beasts, not to storms, not to fools.",
			"Up the stair lies the caldera. Keep your blade drawn and your feet off the slag.",
		},
	},
	{
		id = "tamsin", look = "forge_kin", name = "Old Tamsin", title = "Ironmonger", home = "forge", kind = "keeper",
		near = Vector3.new(1860, 64, -3962),
		lines = {
			"Nails, hinges, rivets, rune-pins. If it is iron, I have it or I can get it.",
			"The young ones want glowing swords. Glow is easy. Balance is the hard part.",
		},
	},
	{
		id = "selune", look = "moon_robe", name = "Selune", title = "Teahouse Keeper", home = "moon", kind = "keeper",
		near = Vector3.new(2493, 5, 5212),
		lines = {
			"Sit, traveller. Moon-leaf tea steadies the hand that casts.",
			"When the lanterns float on the lake, the old spells listen closer.",
			"A mage who cannot hold a blade is half a guardian. A blade without a spell, the other half.",
		},
	},
	{
		id = "ondo", look = "moon_fisher", name = "Ondo", title = "Night Fisher", home = "moon", kind = "fisher",
		near = Vector3.new(2355, 4, 5154),
		lines = {
			"Shh. The silverfin only bite when the water holds the moon still.",
			"My grandmother fished a sword out of this lake once. Still humming when she cleaned it.",
		},
	},
	{
		id = "kaida", look = "moon_warden", name = "Kaida", title = "Shrine Warden", home = "moon", kind = "keeper",
		near = Vector3.new(1898, 62, 5149),
		lines = {
			"This path climbs to the moon shrine. Walk it quietly.",
			"The moon-blade in the stone chooses its bearer. It has not chosen in a long while.",
		},
	},
	{
		id = "fennick", look = "elder_gardener", name = "Fennick Greenhollow", title = "Gardener", home = "elder", kind = "gardener",
		near = Vector3.new(-5165, 38, 789),
		lines = {
			"Talk to the roots and they grow straighter. Sounds silly. Works.",
			"Every potion in the herb halls starts in a bed like this one.",
		},
	},
	{
		id = "lyra", look = "elder_herbalist", name = "Lyra Thistledown", title = "Herbalist", home = "elder", kind = "keeper",
		near = Vector3.new(-5295, 47, 801),
		lines = {
			"Gold-leaf draughts mend cuts, moss tonics mend spirits. Choose wisely.",
			"Swordsmen come for salves, mages for focus. Everyone leaves smelling of mint.",
		},
	},
	{
		id = "sylvan", look = "elder_warden", name = "Warden Sylvan", title = "Canopy Watch", home = "elder", kind = "watcher",
		near = Vector3.new(-5536, 113, 534),
		lines = {
			"From the high decks you can see every path into Elderwood.",
			"The world tree keeps its blade-leaves sharp. Do not climb carelessly.",
		},
	},
	{
		id = "varro", look = "aster_guard", name = "Sergeant Varro", title = "Drill Master", home = "aster", kind = "spar",
		near = Vector3.new(722, 224, -224),
		lines = {
			"Feet first, then the blade. A swing without footing is a gift to your enemy.",
			"Aster stands because sword and spell stand together. Train both.",
		},
	},
	{
		id = "mirelle", look = "aster_scholar", name = "Archivist Mirelle", title = "Magic Academy", home = "aster", kind = "student",
		near = Vector3.new(-224, 139, 88),
		lines = {
			"Runes are only words. It is the will behind them that cuts.",
			"Our founders etched their spells onto blades so the two could never be parted.",
		},
	},
	{
		id = "osric", look = "aster_guard", name = "Osric", title = "Gatewarden", home = "aster", kind = "guard",
		near = Vector3.new(679, 224, -50),
		lines = {
			"Welcome to the high quarter. Keep the peace and the peace keeps you.",
			"Travellers from every homeland pass this gate. Forge, wood and moon, all one city here.",
		},
	},
	{
		id = "bessa", look = "aster_baker", name = "Bessa", title = "Baker", home = "aster", kind = "keeper",
		near = Vector3.new(239, 141, -242),
		lines = {
			"Fresh rune-rolls, still warm from the hearth stone.",
			"Even heroes need breakfast. Especially heroes.",
		},
	},
} :: { Named }

return Cast
