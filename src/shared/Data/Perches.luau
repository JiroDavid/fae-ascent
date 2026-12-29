--!strict
-- routes over the roofs for the hop (Rules/Traverse), and what must not be climbed. Every point is x, height, z of the
-- feet, measured by casts in the built place on 2026-12-29; on is what lies under it. start is where the first hop
-- begins, on the ground or on a point of another route. Every hop goes both ways, except where back is false.
-- server/Map/PerchRoutes builds them when the server starts and leaves out a point whose roof has moved
export type Point = { at: { number }, on: string, back: boolean? }
export type Route = { id: string, island: string, start: { number }, points: { Point } }

local routes: { Route } = {
	{
		id = "records hall",
		island = "City of Aster",
		start = { -384, 131.78, -115 },
		points = {
			{ at = { -390, 145.53, -119 }, on = "AsterEastFill3" },
			{ at = { -394, 156.73, -131 }, on = "AsterEastFill3" },
			{ at = { -372, 162.79, -141 }, on = "AsterCivic" },
			{ at = { -354, 171, -125 }, on = "AsterCivic" },
			{ at = { -342, 175.19, -145 }, on = "AsterCivic" },
			{ at = { -330, 168.4, -147 }, on = "AsterCivic", back = false },
			{ at = { -322, 163.44, -127 }, on = "AsterCivic" },
		},
	},
	{
		id = "harbour warehouse",
		island = "City of Aster",
		start = { -942, 110.34, 82 },
		points = {
			{ at = { -952, 120.94, 74 }, on = "AsterHarbourSet" },
			{ at = { -940, 134.05, 86 }, on = "AsterHarbourSet" },
			{ at = { -940, 143.91, 100 }, on = "AsterHarbourSet" },
		},
	},
	{
		id = "fish market",
		island = "City of Aster",
		start = { -952, 120.94, 74 },
		points = {
			{ at = { -968, 128.98, 68 }, on = "AsterHarbourSet" },
			{ at = { -968, 128.98, 46 }, on = "AsterHarbourSet" },
		},
	},
	{
		id = "baker's row",
		island = "City of Aster",
		start = { 295, 156.07, -234 },
		points = {
			{ at = { 281, 169.26, -242 }, on = "AsterRows2" },
			{ at = { 263, 169.26, -242 }, on = "AsterRows2" },
			{ at = { 241, 160.73, -234 }, on = "AsterRows2" },
		},
	},
	{
		id = "plaza arcade",
		island = "City of Aster",
		start = { 257, 173.46, -166 },
		points = {
			{ at = { 253, 189.01, -178 }, on = "AsterPlaza" },
			{ at = { 231, 194.11, -178 }, on = "AsterPlaza" },
			{ at = { 255, 194.11, -186 }, on = "AsterPlaza" },
			{ at = { 275, 202.0, -182 }, on = "AsterPlaza" },
		},
	},
	-- up by the tree on one side of the shop, over the ridge and down to the ramp on the other
	{
		id = "elderwood shop",
		island = "Elderwood",
		start = { -5330, 89.36, 168 },
		points = {
			{ at = { -5320, 96.89, 176 }, on = "ElderVibe" },
			{ at = { -5318, 110.95, 168 }, on = "ElderVibe" },
			{ at = { -5312, 117.62, 162 }, on = "ElderVibe" },
			{ at = { -5318, 117.45, 153 }, on = "ElderVibe" },
			{ at = { -5320, 111.83, 145 }, on = "ElderVibe" },
		},
	},
	{
		id = "ember terraces",
		island = "The Forge",
		start = { 1776, 19.7, -3390 },
		points = {
			{ at = { 1790, 33.97, -3396 }, on = "ForgeVibe" },
			{ at = { 1812, 38.86, -3396 }, on = "ForgeVibe" },
			{ at = { 1834, 51.1, -3404 }, on = "ForgeVibe" },
			{ at = { 1846, 50.3, -3398 }, on = "ForgeVibe" },
			{ at = { 1842, 42.5, -3380 }, on = "ForgeVibe" },
		},
	},
	{
		id = "basalt pillar",
		island = "The Forge",
		start = { 1748, 13.3, -3280 },
		points = {
			{ at = { 1764, 26.11, -3280 }, on = "ForgeVibe" },
			{ at = { 1770, 28.93, -3258 }, on = "ForgeVibe" },
		},
	},
	{
		id = "harbour town shops",
		island = "Moonmere",
		start = { 2129, 10.31, 5193 },
		points = {
			{ at = { 2143, 20.57, 5185 }, on = "MoonVibe" },
			{ at = { 2157, 29.25, 5205 }, on = "MoonVibe" },
			{ at = { 2153, 31.25, 5179 }, on = "MoonVibe" },
			{ at = { 2137, 34.21, 5171 }, on = "MoonVibe" },
		},
	},
	{
		id = "teahouse",
		island = "Moonmere",
		start = { 2177, 10.5, 5245 },
		points = {
			{ at = { 2193, 21.15, 5241 }, on = "MoonVibe" },
			{ at = { 2215, 30.37, 5245 }, on = "MoonVibe" },
			{ at = { 2225, 36.27, 5235 }, on = "MoonVibe" },
			{ at = { 2245, 36.26, 5239 }, on = "MoonVibe" },
		},
	},
}

-- tagged NoClimb with everything in them: people, monuments and holy places, lava, and what is too thin to stand on.
-- Path from workspace; a * at the end stands for every name that begins like this
local noClimb: { string } = {
	"Npcs",
	"AsterCastle",
	"AsterCathedral",
	"AsterFoundation.AsterWall*",
	"AsterPlaza.StarFountain*",
	"AsterUnity.HeroStatue*",
	"AsterUnity.RaceBanner*",
	"AsterUnity.UnityMonument",
	"AsterUnity.UnityGarland",
	"AsterUnity.AvenueBunting",
	"AsterUnity.WelcomeArch",
	"AsterSetPieces.ArcaneCircle",
	"AsterTheme",
	"AsterThemeCity",
	"AsterBanners",
	"ElderVibe.Tree",
	"ElderVibe.Landmarks.ESwordStone",
	"ElderVibe.Landmarks.ESShrine",
	"ForgeVibe.Lava",
	"ForgeVibe.LavaLakeBasin",
	"ForgeVibe.Crucible",
	"ForgeVibe.Slag",
	"ForgeVibe.Landmarks.FMonument",
	"ForgeVibe.Landmarks.FSShrine",
	"MoonVibe.Torii",
	"MoonVibe.Kyoto.Torii",
	"MoonVibe.Landmarks.MShrine",
	"MoonVibe.Crystals",
	"MoonVibe.Lanterns",
	"LandFalls",
}

return { routes = routes, noClimb = noClimb }
