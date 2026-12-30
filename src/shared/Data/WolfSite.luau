--!strict
-- the pack hollow of the ridge wolves (server/Map/WolfHome): a rock amphitheatre cut into the hillside, the den kit at
-- its north end against the cliff, a ledge on each side with its own way up, and one narrow way in from the south.
-- World studs, x east, z south. Angles in degrees: 0 east, 90 south, 270 north
local WolfSite = {}

WolfSite.x, WolfSite.z, WolfSite.floor = -5963, -650, 100
-- the middle of the floor, and the apron the den stands on, a little higher
WolfSite.r = 30
WolfSite.den = { x = -5963, z = -681, r = 18, height = 102, slope = { -670, -677 } }
-- Data/ArenaData.middles.wolf: the den kit and everything in the pack's home life is laid out round it
WolfSite.middle = { -5963, 102, -681 }
WolfSite.clear = 20

-- the way in: this angle and this many degrees to either side of it have no wall
WolfSite.door = { at = 90, half = 17 }
-- a ledge: flat from a0 to a1, so high over the floor, reached by a ramp that starts at foot
WolfSite.ledges = {
	{ a0 = 150, a1 = 214, high = 7, foot = 112 },
	{ a0 = -34, a1 = 30, high = 13, foot = 70 },
}
-- from the floor's edge outwards: how deep a ledge is, where the wall has reached its crest, where the crest ends and
-- where the old ground is back
WolfSite.wall = { ledge = 10, face = 15, crest = 22, out = 36, height = 25 }

-- rock balls: x, z, how high its middle lies over the floor, radius
WolfSite.boulders = {
	{ -5976.5, -613, 2, 6.5 },
	{ -5949.5, -613, 2.5, 7 },
	{ -5981, -606, 1, 4.5 },
	{ -5945, -605, 1, 4 },
	{ -5987.5, -634, 0.5, 3.2 },
	{ -5938, -663, 0.5, 3.4 },
	{ -5989, -668, 0.5, 3 },
	-- the two rock fangs that frame the den's mouth, leaning in over it
	{ -5980, -677, 2, 5.5 },
	{ -5979.5, -676.7, 5.5, 5 },
	{ -5979, -676.5, 9, 4.5 },
	{ -5978.2, -676.2, 12, 4 },
	{ -5977.5, -676, 15, 3.5 },
	{ -5976.7, -675.7, 17.5, 3 },
	{ -5976, -675.5, 20, 2.6 },
	{ -5946, -677, 2, 5 },
	{ -5946.5, -676.7, 5, 4.5 },
	{ -5947, -676.5, 8, 4 },
	{ -5947.7, -676.2, 11, 3.5 },
	{ -5948.5, -676, 13.5, 3 },
	{ -5949.2, -675.7, 16, 2.6 },
	{ -5950, -675.5, 18, 2.2 },
}
-- standing stones, clawed: x, z, height, lean in degrees. The first two flank the way in, the others stand on the crest
WolfSite.stones = {
	{ -5972, -602, 17, 5 },
	{ -5954, -602, 14, -7 },
	{ -5996, -613, 15, 8 },
	{ -5928, -614, 18, -6 },
	{ -6011, -650, 13, 6 },
	{ -5914, -652, 14, -9 },
}
-- the kills: a heap of bones with a blade or two left standing in it. x, z, blades
WolfSite.kills = {
	{ -5986, -650, 2 },
	{ -5940, -646, 1 },
	{ -5952, -624, 1 },
	{ -5975, -670, 2 },
}
-- dark pines on the crest: angle, how far out from the floor's edge, scale
WolfSite.pines = {
	{ 66, 19, 1 },
	{ 114, 19, 0.9 },
	{ 52, 24, 1.2 },
	{ 130, 25, 1.15 },
	{ 38, 18, 0.85 },
	{ 146, 19, 1.05 },
	{ 20, 22, 1.1 },
	{ 164, 23, 0.95 },
	{ 2, 18, 1.25 },
	{ 182, 18, 1.2 },
	{ -16, 24, 0.9 },
	{ 200, 22, 1 },
	{ -34, 19, 1.1 },
	{ 218, 19, 0.85 },
	{ -52, 22, 1 },
	{ 236, 23, 1.1 },
}
-- conifers already standing near the hollow, taken as the pattern of the new ones
WolfSite.patterns = { { -5894.5, -639 }, { -5920.5, -751 }, { -5873, -632.5 }, { -5874.5, -601 }, { -6034.5, -688.5 } }

-- the road up to the ridge (Data/MapLayout) ends by the way in: nothing is raised on it
WolfSite.road = { { -5832, -577 }, { -5940, -600 }, { -6004, -555 } }

-- how far the road is
function WolfSite.roadDistance(x: number, z: number): number
	local best = math.huge
	for i = 1, #WolfSite.road - 1 do
		local a, b = WolfSite.road[i], WolfSite.road[i + 1]
		local dx, dz = b[1] - a[1], b[2] - a[2]
		local t = math.clamp(((x - a[1]) * dx + (z - a[2]) * dz) / (dx * dx + dz * dz), 0, 1)
		best = math.min(best, math.sqrt((x - a[1] - dx * t) ^ 2 + (z - a[2] - dz * t) ^ 2))
	end
	return best
end

-- the point so far out from the middle of the floor at an angle
function WolfSite.at(angle: number, out: number): (number, number)
	local a = math.rad(angle)
	return WolfSite.x + math.cos(a) * out, WolfSite.z + math.sin(a) * out
end

-- what the pack does at home here (the shape of Data/HomeLife, offsets from the middle), the two ledges among it
local function slot(act: string, x: number, z: number, face: number, way: { { number } }, up: number, night: boolean?)
	local mx, mz = WolfSite.middle[1], WolfSite.middle[3]
	local local_ = {}
	for _, p in way do
		table.insert(local_, { p[1] - mx, p[2] - mz })
	end
	return {
		act = act,
		x = x - mx,
		z = z - mz,
		face = face,
		way = local_,
		secs = if act == "howl" then { 20, 34 } else { 45, 80 },
		sight = if act == "sleep" then 0.25 else 0.8,
		up = up,
		night = night,
	}
end
local function way(...: number): { { number } }
	local out = {}
	for _, angle in { ... } do
		local x, z = WolfSite.at(angle, if out[1] then 35 else 27)
		table.insert(out, { x, z })
	end
	return out
end
local westX, westZ = WolfSite.at(182, 35)
local eastX, eastZ = WolfSite.at(-2, 35)
WolfSite.home = {
	rest = { { 0, 15 }, { -5, 15.5 }, { 5, 17 } },
	slots = {
		slot("howl", westX, westZ, 0, way(112, 124, 140, 156), 0.5),
		slot("howl", eastX, eastZ, 180, way(72, 58, 44, 28), 0.5),
		{
			act = "sleep",
			x = 0,
			z = 2.5,
			face = 180,
			way = { { 0, 9 } },
			secs = { 50, 90 },
			sight = 0.25,
			up = 1.1,
			rise = 0.2,
		},
		slot("sleep", -5969, -670, 20, {}, 1.1),
		{ act = "gnaw", x = 3.7, z = 11.9, face = 225, way = {}, secs = { 30, 50 }, sight = 0.6, up = 0.7 },
		slot("howl", -5954, -665, 50, {}, 0.5, true),
	},
}

return WolfSite
