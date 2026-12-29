--!strict
-- Where things are in the built world (the four islands), for the minimap, the markers and the game services.
-- Checked against the saved place on 2026-12-29. tests/maplayout.spec holds these to NpcCast, CityPlots and WorldMap.
local WorldMap = require("./WorldMap")

local Map = {}

Map.SIZE = 7000 -- half width of the world
Map.GROUND = WorldMap.SEA -- the sea surface, the lowest anything may stand
Map.height = WorldMap.height
Map.kind = WorldMap.kind

-- the SpawnLocation on Aster's Central Plaza
Map.spawn = { 300, 60 }
-- the clear floor of the Barracks Yard, west of the sparring ring
Map.dummies = { { 752, -184 }, { 766, -184 }, { 780, -184 } }

-- Aster's wall, tower to tower; the Main Gate is the corner at -904, -272
Map.wall = {
	{ -1160, 49 },
	{ -1150, -69 },
	{ -1072, -158 },
	{ -1018, -183 },
	{ -904, -272 },
	{ -815, -259 },
	{ -677, -316 },
	{ -516, -361 },
	{ -362, -392 },
	{ -195, -381 },
	{ -39, -347 },
	{ -4, -381 },
	{ 154, -363 },
	{ 311, -338 },
	{ 478, -331 },
	{ 636, -318 },
	{ 630, -256 },
	{ 779, -263 },
	{ 921, -209 },
	{ 1035, -116 },
	{ 1061, 36 },
	{ 991, 166 },
	{ 857, 235 },
	{ 707, 252 },
	{ 703, 311 },
	{ 567, 299 },
	{ 432, 316 },
	{ 296, 335 },
	{ 160, 338 },
	{ 24, 346 },
	{ -56, 343 },
	{ -202, 383 },
	{ -354, 390 },
	{ -498, 383 },
	{ -646, 352 },
	{ -786, 294 },
	{ -807, 363 },
	{ -903, 307 },
	{ -1048, 89 },
}

function Map.inCity(x: number, z: number): boolean
	local inside = false
	local a = Map.wall[#Map.wall]
	for _, b in Map.wall do
		if (a[2] > z) ~= (b[2] > z) and x < a[1] + (b[1] - a[1]) * (z - a[2]) / (b[2] - a[2]) then
			inside = not inside
		end
		a = b
	end
	return inside
end

export type Area = { name: string, x: number, z: number, r: number, levels: string? }
-- The fields rise with the distance from Aster: the green outside the Main Gate, then Elderwood's wilds, each
-- further from its dock than the last. Areas with levels hold enemies, so they stay clear of towns and doors.
Map.areas = {
	town = { name = "City of Aster", x = 60, z = 0, r = 1040 },
	meadow = { name = "Slime Meadow", x = -960, z = -356, r = 34, levels = "1-3" },
	woods = { name = "Boar Woods", x = -4822, z = 872, r = 110, levels = "3-6" },
	ridge = { name = "Wolf Ridge", x = -5940, z = -600, r = 85, levels = "6-8" },
	cloister = { name = "Ruined Cloister", x = -6766, z = 146, r = 72, levels = "8-10" },
	-- gathering, safe
	orchard = { name = "Orchard Fields", x = -36, z = -180, r = 45 },
	quarry = { name = "Old Quarry", x = 2540, z = -3310, r = 80 },
	lake = { name = "Mirror Lake", x = 2460, z = 3640, r = 75 },
} :: { [string]: Area }

-- which field each kind of enemy lives in
Map.hunts = {
	slime = "meadow",
	boar = "woods",
	spitter = "woods",
	wolf = "ridge",
	wendigo = "cloister",
	oni = "cloister",
} :: { [string]: string }

-- homeland districts, used only for the area name on the minimap
Map.homelands = {
	{ name = "The Forge", x = 2356, z = -4400, r = 1500 },
	{ name = "Elderwood", x = -5580, z = 0, r = 1400 },
	{ name = "Moonmere", x = 2300, z = 4350, r = 1700 },
} :: { Area }

-- the buildings worth a marker: their CityPlots id and the middle of the front, where the door is
export type Hall = { id: string, name: string, plot: number, x: number, z: number }
Map.halls = {
	{ id = "guild", name = "Adventurers' Guild Hall", plot = 3, x = -40, z = 23 },
	{ id = "smithy", name = "Smithy", plot = 19, x = -374, z = -262.6 },
	{ id = "tavern", name = "Silver Stag Tavern", plot = 12, x = -249.6, z = -90.4 },
	{ id = "store", name = "General Store", plot = 18, x = -141, z = 25 },
	{ id = "bakery", name = "Bakery House", plot = 34, x = -405.4, z = 41.3 },
	{ id = "library", name = "Hall of Records", plot = 13, x = -349.3, z = -112.1 },
	{ id = "tailor", name = "Tailor and Outfitter", plot = 16, x = -606.6, z = -186.1 },
	{ id = "inn", name = "Wayfarer's Inn", plot = 17, x = -701.6, z = -218.4 },
} :: { Hall }

-- everyone in NpcCast, by id
Map.npcs = {
	-- Aster
	guide = { 300, 22 },
	blacksmith = { 282, 30 },
	cook = { 318, 30 },
	tower_keeper = { 264, -4 },
	varro = { 720.6, -217 },
	mirelle = { -258.2, 33 },
	osric = { 679, -50 },
	bessa = { 239, -241.6 },
	-- Elderwood
	elf_elder = { -5272, 823.5 },
	flight_master = { -4414, 9 },
	elf_weaver = { -5312, 784 },
	fennick = { -5117.9, 777.3 },
	lyra = { -5294.7, 801 },
	sylvan = { -4413.5, -8 },
	-- the Forge
	hilda = { 2008.3, -3689.2 },
	brannoc = { 1658.3, -3248.1 },
	tamsin = { 1784.3, -3555.2 },
	grenmar = { 1791.8, -3301.5 },
	-- Moonmere
	selune = { 2234.9, 5253.9 },
	ondo = { 2355.2, 5154.3 },
	kaida = { 2043.8, 5261.5 },
} :: { [string]: { number } }

Map.nodes = {
	-- the open strip in front of the orchard trees
	{ item = "carrot", x = -56, z = -161 },
	{ item = "carrot", x = -40, z = -161 },
	{ item = "carrot", x = -24, z = -161 },
	-- the quarry's edge, by the cliff
	{ item = "copper_ore", x = 2516, z = -3304 },
	{ item = "copper_ore", x = 2532, z = -3276 },
	{ item = "copper_ore", x = 2562, z = -3262 },
	-- off Aster's middle pier, then the lake's north shore
	{ item = "river_fish", x = -1222, z = 440 },
	{ item = "river_fish", x = -1222, z = 470 },
	{ item = "river_fish", x = 2436, z = 3690 },
	{ item = "river_fish", x = 2516, z = 3710 },
}

-- Walked with PathfindingService in the built place, round the water where there is a dry way. Roads that share a point join there. The islands are not joined:
-- the sea lies between them, and nothing leads across it yet.
Map.roads = {
	-- Aster: the plaza, Main Street and the Main Gate, then out to the meadow
	{
		{ 300, 60 },
		{ 258, 55 },
		{ 236, -2 },
		{ 206, -3 },
		{ 141, -30 },
		{ 34, -26 },
		{ 2, -37 },
		{ -215, -62 },
		{ -304, -83 },
		{ -320, -87 },
		{ -397, -110 },
		{ -449, -116 },
		{ -480, -130 },
		{ -581, -139 },
		{ -805, -218 },
		{ -858, -219 },
		{ -903, -225 },
		{ -899, -273 },
		{ -909, -292 },
		{ -955, -300 },
		{ -950, -316 },
		{ -962, -340 },
		{ -960, -356 },
	},
	{ { 2, -37 }, { -2, 2 }, { -40, 18 }, { -108, 16 }, { -120, 28 }, { -137, 25 } },
	{ { 2, -37 }, { 16, -62 }, { 4, -66 }, { 2, -80 }, { 2, -154 }, { -40, -156 } },
	{ { -215, -62 }, { -250, -86 } },
	{ { -215, -62 }, { -258, -44 }, { -258, 33 } },
	{ { -320, -87 }, { -350, -108 } },
	{ { -397, -110 }, { -394, -73 }, { -385, 1 }, { -394, 26 }, { -405, 37 } },
	{ { -397, -110 }, { -383, -134 }, { -393, -140 }, { -423, -230 }, { -397, -239 }, { -375, -257 } },
	{ { -581, -139 }, { -578, -160 }, { -608, -182 }, { -655, -182 }, { -704, -214 } },
	-- up the Castle Stair to the Barracks Yard
	{
		{ 300, 60 },
		{ 330, 51 },
		{ 380, 17 },
		{ 391, -2 },
		{ 430, -5 },
		{ 453, -43 },
		{ 500, -28 },
		{ 558, -42 },
		{ 588, -44 },
		{ 601, -26 },
		{ 660, -25 },
		{ 679, -50 },
	},
	{ { 679, -50 }, { 638, -77 }, { 626, -108 }, { 606, -126 }, { 703, -181 }, { 766, -178 } },
	{ { 703, -181 }, { 714, -191 }, { 721, -217 } },
	-- the Plaza North Steps
	{
		{ 300, 60 },
		{ 262, 6 },
		{ 268, -3 },
		{ 248, -138 },
		{ 258, -181 },
		{ 248, -198 },
		{ 252, -214 },
		{ 232, -229 },
		{ 239, -242 },
	},
	-- down through the harbour gate to the piers
	{
		{ -903, -225 },
		{ -921, -148 },
		{ -933, -146 },
		{ -960, -119 },
		{ -956, -71 },
		{ -958, 0 },
		{ -969, 30 },
		{ -987, 38 },
		{ -987, 68 },
		{ -1016, 70 },
		{ -1027, 86 },
		{ -1060, 96 },
		{ -1157, 138 },
		{ -1184, 134 },
		{ -1218, 148 },
		{ -1214, 343 },
		{ -1210, 424 },
	},
	-- Elderwood: the dock to the woods, the ridge and the cloister
	{
		{ -4430, 8 },
		{ -4472, 64 },
		{ -4524, 88 },
		{ -4514, 121 },
		{ -4546, 132 },
		{ -4561, 180 },
		{ -4603, 242 },
		{ -4667, 289 },
		{ -4675, 310 },
		{ -4717, 328 },
		{ -4755, 471 },
		{ -4814, 509 },
		{ -4857, 512 },
		{ -4870, 657 },
		{ -4822, 872 },
	},
	{
		{ -4430, 8 },
		{ -4456, -8 },
		{ -4513, -51 },
		{ -4525, -71 },
		{ -4732, -85 },
		{ -4761, -116 },
		{ -4797, -120 },
		{ -4803, -192 },
		{ -4945, -306 },
		{ -5124, -327 },
		{ -5223, -372 },
		{ -5354, -376 },
		{ -5373, -380 },
		{ -5599, -506 },
		{ -5734, -533 },
		{ -5821, -558 },
		{ -5832, -577 },
		{ -5940, -600 },
	},
	{
		{ -5940, -600 },
		{ -6004, -555 },
		{ -6033, -499 },
		{ -6090, -320 },
		{ -6141, -239 },
		{ -6151, -192 },
		{ -6141, -184 },
		{ -6142, -143 },
		{ -6218, -105 },
		{ -6333, -85 },
		{ -6395, -22 },
		{ -6529, -2 },
		{ -6598, 59 },
		{ -6698, 100 },
		{ -6766, 146 },
	},
	-- the Forge: the dock to the quarry
	{
		{ 1611, -3125 },
		{ 1650, -3178 },
		{ 1736, -3180 },
		{ 1823, -3161 },
		{ 1897, -3131 },
		{ 2048, -3134 },
		{ 2230, -3192 },
		{ 2302, -3196 },
		{ 2348, -3212 },
		{ 2401, -3263 },
		{ 2454, -3260 },
		{ 2473, -3279 },
		{ 2540, -3310 },
	},
	-- Moonmere: the north village to the lake shore
	{ { 2010, 3690 }, { 2176, 3646 }, { 2460, 3640 } },
} :: { { { number } } }

return Map
