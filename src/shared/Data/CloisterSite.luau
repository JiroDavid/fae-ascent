--!strict
-- the home of the Cloister Oni and the Wendigo on the main map: a ruined cloister entered from the east, its court, a
-- terrace with the oni's fires under a tall ruin, and the wendigo's lair under the trees to the south. World studs, x
-- east, z south. Built from pieces already in the place (server/Map/CloisterHome), checked in tests/cloister.spec

-- the court's floor, the terrace's top and the lair's ground
local COURT, TERRACE, LAIR = 78, 83, 81
local NORTH, SOUTH, EAST = math.pi, 0, -math.pi / 2

local CloisterSite = {}

CloisterSite.COURT, CloisterSite.TERRACE, CloisterSite.LAIR = COURT, TERRACE, LAIR

-- x0, x1, z0, z1
CloisterSite.court = { -6750, -6706, 96, 152 }
CloisterSite.floor = { -6764, -6702, 93, 155 }
-- kept free of rocks and trees, so that the way in through the gate is open
CloisterSite.road = { -6704, -6668, 112, 136 }
CloisterSite.terrace = { -6786, -6762, 100, 148 }
-- broad steps from the court up to the terrace: foot, head, z0, z1
CloisterSite.stair = { -6750, -6762, 112, 136 }
-- low broken platforms in the court's corners, stood on and fought over: x0, x1, z0, z1, height
CloisterSite.daises = {
	{ -6719, -6709, 98, 106, 1.4 },
	{ -6720, -6710, 142, 150, 1.4 },
}
-- nothing stands this near the middle of the court
CloisterSite.clear = { x = -6729, z = 124, r = 20 }

-- the terrain: flat under the court and the terrace, a round of it under the lair, running out into the old ground
CloisterSite.level = { rect = { -6788, -6700, 92, 156 }, under = COURT - 0.8, feather = 16 }
CloisterSite.lair = { x = -6748, z = 182, r = 16, height = LAIR, feather = 14 }

-- Data/ArenaData.middles of the two homes: everything in Data/HomeLife is laid out round these
CloisterSite.middles = {
	oni = { -6764, TERRACE, 124 },
	wendigo = { -6748, LAIR - 0.3, 182 },
}

-- what the wendigo's kit and the old trees leave: the fields of the two kinds, as Data/Spawns has them
CloisterSite.spawns = {
	oni = {
		{ -6729, COURT, 109 },
		{ -6729, COURT, 139 },
		{ -6716, COURT, 124 },
		{ -6742, COURT, 111 },
		{ -6742, COURT, 136 },
		{ -6732, COURT, 124 },
	},
	wendigo = {
		{ -6728, LAIR, 172 },
		{ -6734, LAIR, 184 },
		{ -6750, LAIR, 165 },
		{ -6738, LAIR, 178 },
		{ -6757, LAIR, 171 },
	},
}

-- pieces of the Warden's kit: name, x, y, z, yaw, scale. y is where the piece's own ground is
CloisterSite.pieces = {
	{ "Floor", -6733, COURT + 0.04, 124, 0, 0.54 },
	-- the broken arch one comes in through, and the wall beside it
	{ "Gate", -6704, COURT - 0.3, 124, EAST, 1.35 },
	{ "RampartB", -6704, COURT - 1, 101, EAST, 0.8 },
	{ "RampartLow", -6704, COURT - 1, 147, EAST, 0.85 },
	-- the north and south walls of the court, open to the lair
	{ "RampartB", -6718, COURT - 1, 94, NORTH, 0.85 },
	{ "RampartLow", -6733, COURT - 1, 94, NORTH, 0.85 },
	{ "RampartA", -6749, COURT - 1, 94, NORTH, 0.85 },
	{ "RampartLow", -6718, COURT - 1, 154, SOUTH, 0.85 },
	{ "RampartB", -6733, COURT - 1, 154, SOUTH, 0.75 },
	{ "RampartLow", -6762, COURT - 1, 153, SOUTH, 0.85 },
	-- the far wall with its window behind the fires, and the tall ruins that are seen from away off
	{ "RampartA", -6787, TERRACE - 1.5, 124, EAST, 1.3 },
	{ "RampartB", -6787, TERRACE - 2, 106, EAST, 0.95 },
	{ "RampartLow", -6787, TERRACE - 2, 142, EAST, 1 },
	{ "FarRuinA", -6795, COURT - 4, 144, 0.4, 1.3 },
	{ "FarRuinB", -6772, COURT - 4, 86, NORTH, 1.05 },
	-- cover at the edges of the court
	{ "RampartLow", -6744, COURT - 1.2, 101, 0.35, 0.45 },
	{ "RampartLow", -6743, COURT - 1.2, 147, -0.3, 0.45 },
	-- the fires: two big ones on the terrace, two small ones inside the gate
	{ "Brazier", -6777, TERRACE + 5, 109, 0, 1.8 },
	{ "Brazier", -6777, TERRACE + 5, 139, 0, 1.8 },
	{ "Brazier", -6709.5, COURT + 2.8, 111.5, 0, 0.95 },
	{ "Brazier", -6709.5, COURT + 2.8, 136.5, 0, 0.95 },
	-- the dark edge behind the lair
	{ "FarTree", -6772, LAIR - 1, 190, 0.7, 0.85 },
	{ "FarTree", -6758, LAIR - 1, 204, 2.9, 1 },
	{ "FarDead", -6736, LAIR - 1, 203, 1.3, 0.9 },
	{ "FarTree", -6777, LAIR - 2, 170, 4.4, 0.7 },
	{ "Thicket", -6768, LAIR - 1, 198, 0.8, 0.8 },
	{ "Thicket", -6744, LAIR - 1, 206, 0, 0.9 },
	{ "Thicket", -6770, LAIR - 1, 177, math.pi / 2, 0.7 },
	{ "Stump", -6725, LAIR - 1, 198, 0.5, 0.5 },
	-- fallen walls at the lair's rim: something to get behind
	{ "RampartLow", -6764, LAIR - 2.5, 192, 0.9, 0.45 },
	{ "RampartLow", -6722, LAIR - 3, 194, -0.6, 0.4 },
} :: { { any } }

-- what stops a body in each piece, at scale 1: middle x, y, z, then size. x right, y up, z as the piece is turned
local function piers(a: number, b: number, c: number): { { number } }
	return {
		{ 5.4, a / 2, 0, 5.5, a, 3.4 },
		{ 0, b / 2, 0, 5.5, b, 3.4 },
		{ -5.4, c / 2, 0, 5.5, c, 3.4 },
	}
end
CloisterSite.solids = {
	RampartA = piers(25, 30, 21),
	RampartB = piers(21, 17, 23),
	RampartLow = piers(13, 10, 14),
	-- the two piers, at the arch's own offset in the kit
	Gate = { { 9.6, 10, -50, 4.2, 20, 4.2 }, { -9.6, 10, -50, 4.2, 20, 4.2 } },
	Brazier = { { 0, 0, 0, 3.2, 6, 3.2 } },
	FarRuinA = { { 0, 20, 0, 11, 42, 11 } },
	FarRuinB = { { 0, 20, 0, 11, 42, 11 }, { -31, 8, 0, 6, 16, 5 } },
	FarTree = { { 0, 6, 0, 2.6, 12, 2.6 } },
	FarDead = { { 0, 6, 0, 2.4, 12, 2.4 } },
	Stump = { { 0, 8, 0, 7, 18, 7 } },
} :: { [string]: { { number } } }
-- where a piece's own middle lies from the point it is placed by, at scale 1
CloisterSite.pivot = { Gate = { 0, 0, -50 } } :: { [string]: { number } }

-- the flames: x, y, z, size, how far they light (client/WardenMood)
CloisterSite.flames = {
	{ -6777, TERRACE + 15, 109, 1.7, 30 },
	{ -6777, TERRACE + 15, 139, 1.7, 30 },
	{ -6709.5, COURT + 8.2, 111.5, 0.7, 17 },
	{ -6709.5, COURT + 8.2, 136.5, 0.7, 17 },
}
-- low cool mist in the lair: x, y, z, size x, y, z
CloisterSite.mist = { { -6754, LAIR + 1.5, 188, 40, 3, 34 } }

-- the trophies and the camp things (Data/TollKit): name, x, y, z, yaw
CloisterSite.gear = {
	{ "TRack", -6782, TERRACE, 103.5, EAST },
	{ "TRack", -6782, TERRACE, 144.5, EAST },
	{ "TBanner", -6763.5, TERRACE, 109.5, EAST },
	{ "TBanner", -6763.5, TERRACE, 138.5, EAST },
	{ "TStakes", -6764, TERRACE, 103.5, EAST },
	{ "TStakes", -6764, TERRACE, 144.5, EAST },
	{ "TBarrel", -6764.6, TERRACE, 118.6, 0 },
	-- the arms taken off those who came, against the far wall
	{ "TRack", -6783, TERRACE, 112, EAST },
	{ "TRack", -6783, TERRACE, 136.5, EAST },
	{ "TCrate", -6747.5, COURT, 108.5, 0.2 },
	{ "TBarrel", -6747, COURT, 140.5, 0 },
} :: { { any } }
-- plain dressed stones: the oni's seat and whetstone. x, y, z, size x, y, z
CloisterSite.stones = {
	{ -6772.4, TERRACE + 0.6, 121.4, 2.4, 1.2, 2.6 },
	{ -6774.2, TERRACE + 0.8, 129.6, 2, 1.6, 1.4 },
}

return CloisterSite
