--!strict
-- The first Floor 1 (the walled town of 2026-12-14), kept only for the old generator in server/Map/Builder and Places.
-- Nothing in the running game reads this: the built world is in MapLayout.
local Land = require("./Land")
local Town = require("./Town")
local Village = require("./Village")

local Map = {}

Map.SIZE = Land.SIZE
Map.GROUND = Land.SEA
Map.TOWER_Y = Land.SEA + Land.TOWER_Y
-- the box round the walled city; Map.inCity follows the walls themselves
Map.CITY = { x0 = -1450, x1 = 1150, z0 = 1620, z1 = 2980 }
Map.PLAZA = { x = -300, z = 2480, r = 62 }
Map.spawn = { -300, 2530 }
Map.tower = { 0, -2700 }
Map.dummies = { { -262, 2462 }, { -262, 2480 }, { -262, 2498 } }
Map.inCity = Land.inTown
Map.height = Land.height
Map.town = Land.town
Map.landmarks = Town.landmarks

export type Area = { name: string, x: number, z: number, r: number, levels: string? }
Map.areas = {
	town = { name = "City of Aster", x = -150, z = 2300, r = 1300 },
	meadow = { name = "Slime Meadow", x = 500, z = 1300, r = 85, levels = "1-3" },
	orchard = { name = "Orchard Fields", x = -700, z = 1330, r = 100 },
	village = { name = "Sylvareth", x = Village.x, z = Village.z, r = Village.r },
	woods = { name = "Boar Woods", x = -900, z = 500, r = 130, levels = "3-6" },
	quarry = { name = "Old Quarry", x = -1800, z = 1500, r = 85 },
	lake = { name = "Mirror Lake", x = -2040, z = 1330, r = 130 },
	ridge = { name = "Wolf Ridge", x = -1500, z = -1200, r = 130, levels = "6-8" },
	cathedral = { name = "Overgrown Cathedral", x = 900, z = 200, r = 100 },
	cloister = { name = "Ruined Cloister", x = 1800, z = -1500, r = 90, levels = "8-10" },
	arena = { name = "Tower Gate", x = 0, z = -2260, r = 90 },
} :: { [string]: Area }

-- homeland districts, used only for the area name on the minimap
Map.homelands = {
	{ name = "The Forge", x = 2356, z = -4400, r = 1500 },
	{ name = "Elderwood", x = -5580, z = 0, r = 1400 },
	{ name = "Moonmere", x = 2300, z = 4350, r = 1700 },
} :: { Area }

-- enterable buildings: centre, half size, which way the door faces (-1 north, 1 south)
export type Hall = { id: string, name: string, x: number, z: number, hx: number, hz: number, door: number }
Map.halls = {
	{ id = "guild", name = "Adventurers' Guild", x = 160, z = 2130, hx = 34, hz = 28, door = -1 },
	{ id = "smithy", name = "Brannoc's Forge", x = -420, z = 1835, hx = 23, hz = 20, door = -1 },
	{ id = "tavern", name = "The Gilded Ladle", x = -410, z = 2420, hx = 29, hz = 23, door = 1 },
	{ id = "store", name = "Trading Post", x = -180, z = 2420, hx = 24, hz = 21, door = 1 },
	{ id = "bakery", name = "Honeycrust Bakery", x = -440, z = 2080, hx = 23, hz = 20, door = 1 },
	{ id = "library", name = "Library", x = 345, z = 2130, hx = 27, hz = 21, door = -1 },
	{ id = "tailor", name = "Threadwell Tailor", x = -190, z = 2090, hx = 21, hz = 19, door = -1 },
	{ id = "inn", name = "Lantern Inn", x = -500, z = 2525, hx = 29, hz = 23, door = -1 },
} :: { Hall }

Map.npcs = {
	guide = { 160, 2136 },
	blacksmith = { -420, 1842 },
	cook = { -410, 2410 },
	tower_keeper = { -232, 1665 },
	elf_elder = { -20, 410 },
	flight_master = { -175, 345 },
	elf_weaver = { 40, 610 },
} :: { [string]: { number } }

Map.nodes = {
	{ item = "carrot", x = -694, z = 1316 },
	{ item = "carrot", x = -684, z = 1324 },
	{ item = "carrot", x = -704, z = 1330 },
	{ item = "carrot", x = -690, z = 1338 },
	{ item = "copper_ore", x = -1788, z = 1486 },
	{ item = "copper_ore", x = -1810, z = 1508 },
	{ item = "copper_ore", x = -1790, z = 1522 },
	{ item = "river_fish", x = -2100, z = 1318 },
	{ item = "river_fish", x = -2102, z = 1346 },
}

for _, hall in Map.halls do
	table.insert(Land.pads, { x = hall.x, z = hall.z, hx = hall.hx + 8, hz = hall.hz + 8 })
end
table.insert(Land.pads, { x = Map.PLAZA.x, z = Map.PLAZA.z, hx = 45, hz = 45 })
for _, mark in Town.landmarks do
	-- the lighthouse has its sandbar and the castle its rock
	if mark.id ~= "cathedral" then
		continue
	end
	table.insert(Land.pads, { x = mark.x, z = mark.z, hx = mark.r * 0.8, hz = mark.r * 0.8, fade = 40 })
end
for _, id in { "meadow", "orchard", "woods", "quarry", "ridge", "cathedral", "cloister", "arena" } do
	local area = Map.areas[id]
	table.insert(Land.pads, { x = area.x, z = area.z, hx = area.r * 0.75, hz = area.r * 0.75, fade = 150 })
end

Map.roads = {} :: { { { number } } }
Map.widths = {} :: { number }
local function road(width: number, ...: { number })
	table.insert(Map.roads, { ... })
	table.insert(Map.widths, width)
end

for _, street in Land.streets do
	road(18, table.unpack(street))
end
-- paths to the doors, and on to whoever is inside
for _, hall in Map.halls do
	local door = { hall.x, hall.z + hall.door * hall.hz }
	local best, closest = Land.streets[1][1], math.huge
	for _, street in Land.streets do
		for _, point in street do
			local d = (point[1] - door[1]) ^ 2 + (point[2] - door[2]) ^ 2
			if d < closest then
				best, closest = point, d
			end
		end
	end
	road(6, best, door, { hall.x, hall.z })
end
road(12, { -300, 2418 }, { -300, 2448 })
road(6, { -300, 2510 }, { -300, 2542 })
road(6, { -300, 2448 }, { -262, 2480 })
road(6, { -260, 1620 }, { -232, 1665 })
road(14, { -1220, 1780 }, { -1400, 1910 }, { -1530, 1945 })
road(14, { 1030, 2320 }, { 1125, 2350 }, { 1250, 2362 })
road(6, { -262, 2480 }, { -300, 2510 })
road(6, { -300, 2448 }, { -362, 2480 }, { -300, 2510 })
-- country roads
road(
	14,
	{ -260, 1620 },
	{ -260, 1540 },
	{ -150, 1250 },
	{ 200, 800 },
	{ -100, 300 },
	{ 150, -150 },
	{ 200, -200 },
	{ 200, -660 },
	{ -150, -900 },
	{ 300, -1500 },
	{ 0, -2100 },
	{ 0, -2260 }
)
road(11, { -150, 1250 }, { 150, 1290 }, { 500, 1300 })
road(11, { -260, 1540 }, { -500, 1400 }, { -700, 1330 })
road(10, { 200, 800 }, { -300, 700 }, { -900, 500 })
road(11, { -700, 1330 }, { -1300, 1500 }, { -1800, 1500 })
road(9, { -1800, 1500 }, { -2040, 1330 })
road(10, { 200, 800 }, { 550, 450 }, { 900, 200 })
road(9, { -150, -900 }, { -700, -1100 }, { -1500, -1200 })
road(9, { 300, -1500 }, { 1000, -1600 }, { 1800, -1500 })

-- distance from the edge of the nearest road, plus 7 so a road of width 14 reads as before
function Map.roadDistance(x: number, z: number): number
	local best = math.huge
	for r, road_ in Map.roads do
		local extra = Map.widths[r] / 2 - 7
		for i = 1, #road_ - 1 do
			local ax, az, bx, bz = road_[i][1], road_[i][2], road_[i + 1][1], road_[i + 1][2]
			local dx, dz = bx - ax, bz - az
			local long = dx * dx + dz * dz
			if long > 0 then
				local t = math.clamp(((x - ax) * dx + (z - az) * dz) / long, 0, 1)
				best = math.min(best, math.sqrt((x - ax - dx * t) ^ 2 + (z - az - dz * t) ^ 2) - extra)
			end
		end
	end
	return best
end

-- an Enum.Material name
function Map.material(x: number, z: number): string
	local height = Land.height(x, z)
	if height < Map.GROUND - 1 then
		return "Water"
	end
	-- the lighthouse's sandbar is all beach
	if ((x - 790) / 1.7) ^ 2 + (z - 3170) ^ 2 < 70 ^ 2 then
		return "Sand"
	end
	if Land.inTown(x, z) then
		-- bare stone under the halls, or grass pokes through their floors
		for _, hall in Map.halls do
			if math.abs(x - hall.x) < hall.hx + 4 and math.abs(z - hall.z) < hall.hz + 4 then
				return "Pavement"
			end
		end
		for _, f in Town.fountains do
			if (x - f[1]) ^ 2 + (z - f[2]) ^ 2 < f[3] ^ 2 then
				return "Pavement"
			end
		end
		if Town.inside(Town.castle, x, z) then
			return "Pavement"
		end
		for _, farm in Town.farms do
			if Town.inside(farm, x, z) then
				return "Mud"
			end
		end
		if Town.inside(Town.pasture, x, z) then
			return "Grass"
		end
		if Town.inside(Town.market, x, z) then
			return "Cobblestone"
		end
		local road_ = Map.roadDistance(x, z)
		if road_ < 9 then
			return "Cobblestone"
		elseif road_ < 16 then
			return "Limestone"
		end
		return "Grass"
	end
	if Map.roadDistance(x, z) < 7 then
		return "Ground"
	elseif height < Map.GROUND + 3 and Land.gorgeDistance(x, z) > 62 then
		return "Sand"
	elseif height > Map.GROUND + 520 then
		return "Snow"
	elseif height > Map.GROUND + 380 then
		return "Rock"
	end
	local function inside(id: string, scale: number?): boolean
		local area = Map.areas[id]
		return (x - area.x) ^ 2 + (z - area.z) ^ 2 < (area.r * (scale or 1) + math.noise(x / 30, z / 30, 1.1) * 14) ^ 2
	end
	if inside("quarry") then
		return if math.noise(x / 18, z / 18, 3) > 0.1 then "Slate" else "Ground"
	elseif inside("cathedral", 0.8) then
		return if math.noise(x / 14, z / 14, 4) > 0.15 then "Grass" else "Pavement"
	elseif inside("cloister", 0.8) then
		return "Slate"
	elseif inside("arena", 1.6) then
		return "Basalt"
	elseif inside("orchard", 0.7) and math.floor(x / 12) % 2 == 0 then
		return "Mud"
	end
	return if math.noise(x / 160, z / 160, 9) > 0.18 or math.abs(z - 500) < 700 then "LeafyGrass" else "Grass"
end

local function random(seed: number): () -> number
	return function()
		seed = (seed * 16807) % 2147483647
		return seed / 2147483647
	end
end

export type Building = Town.Building
export type Giant = Village.Giant

local planned: Village.Plan? = nil
-- the elven wood: giant trees, decks, bridges and stairs
function Map.village(): Village.Plan
	local plan = planned
		or Village.plan({ height = Map.height, roadDistance = Map.roadDistance, areas = Map.areas :: any })
	planned = plan
	return plan
end

local houses: { Building }? = nil
local world = { height = Map.height, material = Map.material, roadDistance = Map.roadDistance, halls = Map.halls }
-- the houses you cannot enter
function Map.buildings(): { Building }
	local built = houses or Town.houses(world)
	houses = built
	return built
end

local placed: { Town.Prop }? = nil
-- walls, bridges, stalls, people and everything else that makes the town
function Map.townProps(): { Town.Prop }
	local list = placed or Town.props(world, Map.buildings())
	placed = list
	return list
end

export type Prop = { kind: string, x: number, z: number, scale: number, turn: number }

local scattered: { Prop }? = nil
-- trees, rocks, bushes and flowers, identical on server and client
function Map.scatter(): { Prop }
	if scattered then
		return table.clone(scattered)
	end
	local props: { Prop } = {}
	local rand = random(17)
	local edge = Map.SIZE - 300
	for gx = -edge, edge, 44 do
		for gz = -edge, edge, 44 do
			local x, z = gx + (rand() - 0.5) * 36, gz + (rand() - 0.5) * 36
			local roll, scale, turn = rand(), 1 + rand() * 0.9, rand() * math.pi * 2
			local forest = math.abs(z - 500) < 850 and x > -2700 and x < 2300
			local wood = math.noise(x / 390, z / 390, 12.5)
			local chance = if forest then 0.78 elseif wood > 0.16 then 0.6 elseif wood > -0.1 then 0.08 else 0.025
			if roll > chance or Land.inTown(x, z) or Map.roadDistance(x, z) <= 12 then
				continue
			end
			local height = Map.height(x, z)
			local steep = math.abs(Map.height(x + 8, z) - height) + math.abs(Map.height(x, z + 8) - height)
			if height < Map.GROUND + 1 or height > Map.GROUND + 420 or steep > 9 then
				continue
			end
			if (x - Map.tower[1]) ^ 2 + (z - Map.tower[2]) ^ 2 < 560 ^ 2 then
				continue
			end
			local kind = "tree"
			if height > Map.GROUND + 170 then
				kind = "pine"
			elseif roll < 0.012 then
				kind = "rock"
			elseif roll < 0.02 then
				kind = "bush"
			elseif roll < 0.024 then
				kind = "flowers"
			elseif not forest and roll < 0.03 then
				kind = "blossom"
			end
			table.insert(
				props,
				{ kind = kind, x = x, z = z, scale = if forest then scale * 1.7 else scale, turn = turn }
			)
		end
	end
	scattered = props
	return table.clone(props)
end

return Map
