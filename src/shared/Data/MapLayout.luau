--!strict
-- Floor 1 as data: the world builder, the minimap and the game services all read this
local Map = {}

Map.SIZE = 5000 -- half width of the world
-- inside this the hand-laid floor, beyond it the frontier; they blend over 500 studs
Map.CORE = 1000
Map.GROUND = 2
-- the walled city fills the south end, the tower stands at the north
Map.CITY = { x0 = -270, x1 = 270, z0 = 250, z1 = 800 }
Map.PLAZA = { x = 0, z = 520, r = 42 }
Map.spawn = { 0, 752 }
Map.tower = { 0, -930 }
Map.dummies = { { 36, 738 }, { 52, 738 }, { 68, 738 } }

function Map.inCity(x: number, z: number): boolean
	local c = Map.CITY
	return x > c.x0 and x < c.x1 and z > c.z0 and z < c.z1
end

function Map.riverAt(x: number): number
	return -60 + 50 * math.sin(x / 220)
end

export type Area = { name: string, x: number, z: number, r: number, levels: string? }
Map.areas = {
	town = { name = "City of Aster", x = 0, z = 525, r = 280 },
	meadow = { name = "Slime Meadow", x = 250, z = 120, r = 85, levels = "1-3" },
	orchard = { name = "Orchard Fields", x = -430, z = 610, r = 100 },
	woods = { name = "Boar Woods", x = -400, z = 100, r = 130, levels = "3-6" },
	quarry = { name = "Old Quarry", x = -580, z = 360, r = 85 },
	lake = { name = "Mirror Lake", x = 520, z = 330, r = 130 },
	ridge = { name = "Wolf Ridge", x = -430, z = -470, r = 130, levels = "6-8" },
	cathedral = { name = "Overgrown Cathedral", x = 210, z = -250, r = 100 },
	cloister = { name = "Ruined Cloister", x = 470, z = -420, r = 90, levels = "8-10" },
	arena = { name = "Tower Gate", x = 0, z = -490, r = 90 },
} :: { [string]: Area }

-- enterable buildings: centre, half size, which way the door faces (-1 north, 1 south)
export type Hall = { id: string, name: string, x: number, z: number, hx: number, hz: number, door: number }
Map.halls = {
	{ id = "guild", name = "Adventurers' Guild", x = -52, z = 655, hx = 30, hz = 24, door = 1 },
	{ id = "smithy", name = "Brannoc's Forge", x = 52, z = 655, hx = 24, hz = 20, door = 1 },
	{ id = "tavern", name = "The Gilded Ladle", x = 52, z = 565, hx = 28, hz = 22, door = -1 },
	{ id = "store", name = "General Store", x = -52, z = 565, hx = 22, hz = 20, door = -1 },
	{ id = "bakery", name = "Honeycrust Bakery", x = 52, z = 475, hx = 22, hz = 20, door = 1 },
	{ id = "library", name = "Library", x = -52, z = 475, hx = 24, hz = 20, door = 1 },
	{ id = "tailor", name = "Threadwell Tailor", x = 157, z = 565, hx = 20, hz = 18, door = -1 },
	{ id = "inn", name = "Lantern Inn", x = -157, z = 565, hx = 26, hz = 22, door = -1 },
} :: { Hall }

Map.npcs = {
	guide = { -52, 650 },
	blacksmith = { 52, 648 },
	cook = { 52, 573 },
	tower_keeper = { 14, 276 },
} :: { [string]: { number } }

Map.nodes = {
	{ item = "carrot", x = -424, z = 596 },
	{ item = "carrot", x = -414, z = 604 },
	{ item = "carrot", x = -434, z = 610 },
	{ item = "carrot", x = -420, z = 618 },
	{ item = "copper_ore", x = -568, z = 346 },
	{ item = "copper_ore", x = -590, z = 368 },
	{ item = "copper_ore", x = -570, z = 382 },
	{ item = "river_fish", x = 376, z = 318 },
	{ item = "river_fish", x = 378, z = 346 },
}

Map.roads = {} :: { { { number } } }
Map.widths = {} :: { number }
local function road(width: number, ...: { number })
	table.insert(Map.roads, { ... })
	table.insert(Map.widths, width)
end

-- city streets, with a point at every crossing so routes can turn there
local ACROSS, DOWN = { -250, -210, -105, 0, 105, 210, 250 }, { 270, 340, 430, 520, 610, 700, 752, 770 }
for _, x in { -210, -105, 105, 210 } do
	local points = {}
	for _, z in DOWN do
		table.insert(points, { x, z })
	end
	road(13, table.unpack(points))
end
local boulevard = { { 0, 250 }, { 0, 270 }, { 0, 276 } }
for i = 2, #DOWN do
	table.insert(boulevard, { 0, DOWN[i] })
end
road(22, table.unpack(boulevard))
for _, z in { 270, 340, 430, 520, 610, 700 } do
	local points = {}
	for _, x in ACROSS do
		table.insert(points, { x, z })
	end
	if z == 520 then
		table.insert(points, 1, { -270, 520 })
		table.insert(points, { 270, 520 })
	end
	road(if z == 520 then 18 else 13, table.unpack(points))
end
-- paths to the doors, and on to whoever is inside
for _, hall in Map.halls do
	local street = hall.z + hall.door * 45
	local crossing = if hall.x < 0 then (if hall.x < -105 then -157 else -52) else (if hall.x > 105 then 157 else 52)
	road(
		6,
		{ if crossing < 0 then -105 else 105, street },
		{ crossing, street },
		{ if crossing < 0 then 0 else 0, street }
	)
	road(5, { crossing, street }, { hall.x, hall.z + hall.door * hall.hz }, { hall.x, hall.z })
end
road(6, { 0, 752 }, { 52, 752 }, { 52, 738 })
road(6, { 0, 276 }, { 14, 276 })
-- country roads
road(14, { 0, 250 }, { 0, 180 }, { 0, 40 }, { 0, -60 }, { 0, -160 }, { 0, -340 }, { 0, -500 }, { 0, -560 })
road(11, { 0, 180 }, { 130, 160 }, { 250, 120 })
road(10, { 0, -160 }, { 100, -240 }, { 210, -250 })
road(9, { 210, -250 }, { 330, -340 }, { 470, -420 })
road(11, { 270, 520 }, { 340, 450 }, { 370, 330 })
road(8, { 370, 330 }, { 340, 200 }, { 250, 120 })
road(11, { -270, 520 }, { -390, 460 }, { -500, 390 }, { -580, 360 })
road(10, { -270, 520 }, { -340, 600 }, { -430, 610 })
road(9, { -390, 460 }, { -420, 260 }, { -400, 100 })
road(9, { -400, 100 }, { -200, 160 }, { 0, 180 })
road(8, { -400, 100 }, { -430, -100 }, { -440, -300 }, { -430, -470 })
road(8, { 0, -340 }, { -220, -410 }, { -430, -470 })

local function smooth(t: number): number
	t = math.clamp(t, 0, 1)
	return t * t * (3 - 2 * t)
end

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

-- 0 where the land must stay flat, rising to 1 well away from anything built
local function wildness(x: number, z: number): number
	local c = Map.CITY
	local outside = math.max(c.x0 - x, x - c.x1, c.z0 - z, z - c.z1)
	local wild = math.min(smooth((outside - 30) / 90), smooth((Map.roadDistance(x, z) - 14) / 60))
	-- the flat forecourt under the tower gate
	wild = math.min(wild, smooth(math.max(math.abs(x) - 360, z + 480) / 80))
	for id, area in Map.areas do
		if id ~= "ridge" and id ~= "town" then
			local d = math.sqrt((x - area.x) ^ 2 + (z - area.z) ^ 2)
			wild = math.min(wild, smooth((d - area.r) / 80))
		end
	end
	return wild
end

local function lakeDepth(x: number, z: number): number
	local lake = Map.areas.lake
	local d = math.sqrt((x - lake.x) ^ 2 + (z - lake.z) ^ 2) + math.noise(x / 40, z / 40, 0.3) * 14
	return smooth((lake.r - d) / 40)
end

local function riverDepth(x: number, z: number): number
	if math.abs(x) > 880 then
		return 0
	end
	return smooth((19 - math.abs(z - Map.riverAt(x)) + math.noise(x / 25, z / 25, 4.4) * 4) / 9)
end

-- the frontier: the big landforms beyond the old floor ------------------------

-- the gorge that runs down the east side
Map.canyon = {
	{ 2000, -2700 },
	{ 1800, -1300 },
	{ 2300, -100 },
	{ 2050, 1100 },
	{ 2600, 2300 },
	{ 2450, 3700 },
}
Map.greatLake = { x = -2700, z = 2300, r = 850, isle = 170 }
-- flat-topped heights worth flying up to: x, z, radius, height
Map.mesas = {
	{ -2500, -800, 300, 300 },
	{ -2000, -1900, 220, 420 },
	{ -3500, 200, 380, 240 },
	{ 700, 3100, 260, 260 },
	{ -700, 3600, 200, 340 },
	{ 3800, -900, 320, 360 },
	{ 3500, 1500, 240, 280 },
	{ 800, -2300, 230, 330 },
}

local function canyonDistance(x: number, z: number): number
	local best = math.huge
	for i = 1, #Map.canyon - 1 do
		local a, b = Map.canyon[i], Map.canyon[i + 1]
		local dx, dz = b[1] - a[1], b[2] - a[2]
		local t = math.clamp(((x - a[1]) * dx + (z - a[2]) * dz) / (dx * dx + dz * dz), 0, 1)
		best = math.min(best, math.sqrt((x - a[1] - dx * t) ^ 2 + (z - a[2] - dz * t) ^ 2))
	end
	return best + math.noise(x / 90, z / 90, 3.3) * 34 + math.noise(x / 28, z / 28, 1.7) * 9
end
Map.canyonDistance = canyonDistance

local function frontier(x: number, z: number): number
	local rolling = 34
		+ math.noise(x / 620, z / 620, 4.2) * 110
		+ math.noise(x / 210, z / 210, 8.8) * 42
		+ math.noise(x / 60, z / 60, 2.6) * 6
	local land = math.max(0, rolling)

	-- the great range across the north
	local north = smooth(1 - math.abs(z + 3600 + math.noise(x / 900, 0.4) * 500) / 1100)
	if north > 0 then
		local ridged = 1 - math.abs(math.noise(x / 420, z / 420, 6.1)) * 1.6
		land += north ^ 1.4 * (360 + 420 * math.max(0, ridged) + math.noise(x / 110, z / 110, 9) * 50)
	end

	for _, m in Map.mesas do
		local d = math.sqrt((x - m[1]) ^ 2 + (z - m[2]) ^ 2) + math.noise(x / 75, z / 75, 5) * 46
		local rise = smooth((m[3] - d) / 55)
		if rise > 0 then
			land = land + (m[4] - land) * rise
		end
	end

	-- highland cut by the gorge: cliffs down to a river
	local c = canyonDistance(x, z)
	if c < 1100 then
		local high = 250 + math.noise(x / 180, z / 180, 7) * 46
		local shoulder = smooth((1100 - c) / 500)
		land = land + (math.max(land, high) - land) * shoulder
		-- two steps down, so there are ledges to build on
		local lower = smooth((c - 190) / 36) * 0.55 + smooth((c - 135) / 30) * 0.45
		land = 8 + (land - 8) * lower
		if c < 62 then
			land = 8 - 18 * smooth((62 - c) / 20)
		end
	end

	local lake = Map.greatLake
	local d = math.sqrt((x - lake.x) ^ 2 + (z - lake.z) ^ 2)
		+ math.noise(x / 420, z / 420, 0.9) * 430
		+ math.noise(x / 130, z / 130, 2.9) * 110
	if d < lake.r + 260 then
		land = land * smooth((d - lake.r) / 260)
		if d < lake.r then
			land = -34 * smooth((lake.r - d) / 90)
			local isle = math.sqrt((x - lake.x) ^ 2 + (z - lake.z) ^ 2)
			land += 62 * smooth((lake.isle - isle) / 60)
		end
	end

	-- the rim of the world
	local edge = math.max(math.abs(x), math.abs(z))
	local rim = smooth((edge - 4500) / 420)
	if rim > 0 then
		land += rim * (420 + math.noise(x / 260, z / 260, 5.5) * 220)
	end
	return Map.GROUND + land
end

-- how much of the frontier applies here
local function outward(x: number, z: number): number
	return smooth((math.max(math.abs(x), math.abs(z)) - Map.CORE) / 500)
end

function Map.height(x: number, z: number): number
	local away = outward(x, z)
	if away >= 1 then
		return frontier(x, z)
	end
	local lake, river = lakeDepth(x, z), riverDepth(x, z)
	if lake > 0 then
		return Map.GROUND - lake * 14
	elseif river > 0 then
		return Map.GROUND - river * 8
	end
	local hills = math.max(0, math.noise(x / 170, z / 170, 0.7) + 0.35) * 38 + math.noise(x / 55, z / 55, 2.1) * 6
	local ridge = Map.areas.ridge
	local d = math.sqrt((x - ridge.x) ^ 2 + (z - ridge.z) ^ 2)
	local plateau = smooth((ridge.r + 70 - d) / 90) * 22
	local lift = math.max(math.max(0, hills) * wildness(x, z), plateau * smooth((Map.roadDistance(x, z) - 10) / 40))
	local core = Map.GROUND + lift
	if away > 0 then
		return core + (frontier(x, z) - core) * away
	end
	return core
end

-- an Enum.Material name
function Map.material(x: number, z: number): string
	if math.max(math.abs(x), math.abs(z)) > Map.CORE + 200 then
		local height = Map.height(x, z)
		if height < Map.GROUND - 2 then
			return "Water"
		elseif height < Map.GROUND + 3 and canyonDistance(x, z) > 62 then
			return "Sand"
		elseif height > Map.GROUND + 500 then
			return "Snow"
		elseif height > Map.GROUND + 380 then
			return "Rock"
		end
		return if math.noise(x / 160, z / 160, 9) > 0.18 then "LeafyGrass" else "Grass"
	end
	if lakeDepth(x, z) > 0.12 or riverDepth(x, z) > 0.2 then
		return "Water"
	elseif lakeDepth(x, z) > 0 or riverDepth(x, z) > 0 then
		return "Sand"
	end
	local height = Map.height(x, z)
	local road_ = Map.roadDistance(x, z)
	if Map.inCity(x, z) then
		-- bare stone under the halls, or grass pokes through their floors
		for _, hall in Map.halls do
			if math.abs(x - hall.x) < hall.hx + 4 and math.abs(z - hall.z) < hall.hz + 4 then
				return "Pavement"
			end
		end
		local plaza = Map.PLAZA
		if (x - plaza.x) ^ 2 + (z - plaza.z) ^ 2 < plaza.r ^ 2 then
			return "Pavement"
		elseif road_ < 7 then
			return "Cobblestone"
		end
		return if math.noise(x / 38, z / 38, 8) > 0.24 then "Grass" else "Limestone"
	end
	if road_ < 7 then
		return "Ground"
	end
	if height > Map.GROUND + 75 then
		return "Snow"
	elseif height > Map.GROUND + 40 then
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
	elseif inside("arena", 0.8) then
		return "Basalt"
	elseif inside("orchard", 0.7) and math.floor(x / 12) % 2 == 0 then
		return "Mud"
	elseif inside("woods") then
		return "LeafyGrass"
	elseif inside("ridge") then
		return if math.noise(x / 25, z / 25, 6) > 0 then "Rock" else "LeafyGrass"
	end
	return if math.noise(x / 45, z / 45, 9) > 0.32 then "LeafyGrass" else "Grass"
end

local function random(seed: number): () -> number
	return function()
		seed = (seed * 16807) % 2147483647
		return seed / 2147483647
	end
end

export type Building = { x: number, z: number, hx: number, hz: number, turn: number, storeys: number, style: number }

local built: { Building }? = nil
-- the houses you cannot enter: a row along every street, then the yards behind them
function Map.buildings(): { Building }
	if built then
		return built
	end
	local all: { Building } = {}
	local rand = random(91)
	local function free(x: number, z: number, hx: number, hz: number): boolean
		local c = Map.CITY
		if x - hx < c.x0 + 9 or x + hx > c.x1 - 9 or z - hz < c.z0 + 9 or z + hz > c.z1 - 9 then
			return false
		end
		for ix = -1, 1 do
			for iz = -1, 1 do
				if Map.roadDistance(x + ix * hx, z + iz * hz) < 8 then
					return false
				end
			end
		end
		local function clash(ox: number, oz: number, ohx: number, ohz: number): boolean
			return math.abs(x - ox) < hx + ohx and math.abs(z - oz) < hz + ohz
		end
		if
			Map.roadDistance(x, z) <= math.min(hx, hz) + 3 or clash(Map.PLAZA.x, Map.PLAZA.z, Map.PLAZA.r, Map.PLAZA.r)
		then
			return false
		end
		-- spawn square and training yard
		if clash(0, 752, 28, 34) or clash(52, 738, 30, 20) or clash(14, 276, 14, 14) then
			return false
		end
		for _, hall in Map.halls do
			if clash(hall.x, hall.z, hall.hx + 4, hall.hz + 4) then
				return false
			end
		end
		for _, other in all do
			if clash(other.x, other.z, other.hx + 0.6, other.hz + 0.6) then
				return false
			end
		end
		return true
	end
	local function add(x: number, z: number, wide: number, deep: number, turn: number)
		local sideways = math.abs(math.sin(turn)) > 0.5
		local hx, hz = (if sideways then deep else wide) / 2, (if sideways then wide else deep) / 2
		local storeys, style = if rand() < 0.15 then 3 elseif rand() < 0.6 then 2 else 1, math.floor(rand() * 1000)
		if free(x, z, hx, hz) then
			table.insert(all, { x = x, z = z, hx = hx, hz = hz, turn = turn, storeys = storeys, style = style })
		end
	end
	local c = Map.CITY
	for _, street in { 340, 430, 520, 610, 700, 270 } do
		for x = c.x0 + 22, c.x1 - 22, 27 do
			for _, side in { -1, 1 } do
				local wide, deep = 24 + rand() * 3, 22 + rand() * 3
				add(
					x,
					street + side * ((if street == 520 then 9 else 6.5) + 4 + deep / 2),
					wide,
					deep,
					if side == -1 then math.pi else 0
				)
			end
		end
	end
	for _, street in { -210, -105, 0, 105, 210 } do
		for z = c.z0 + 22, c.z1 - 22, 27 do
			for _, side in { -1, 1 } do
				local wide, deep = 24 + rand() * 3, 22 + rand() * 3
				add(
					street + side * ((if street == 0 then 11 else 6.5) + 4 + deep / 2),
					z,
					wide,
					deep,
					side * math.pi / 2
				)
			end
		end
	end
	for x = c.x0 + 20, c.x1 - 20, 7 do
		for z = c.z0 + 20, c.z1 - 20, 7 do
			local wide, deep = 20 + rand() * 4, 19 + rand() * 3
			add(x + (rand() - 0.5) * 6, z + (rand() - 0.5) * 6, wide, deep, math.floor(rand() * 4) * math.pi / 2)
		end
	end
	built = all
	return all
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
	local function near(x: number, z: number, id: string, extra: number): boolean
		local area = Map.areas[id]
		return (x - area.x) ^ 2 + (z - area.z) ^ 2 < (area.r + extra) ^ 2
	end
	local c = Map.CITY
	for gx = -880, 880, 27 do
		for gz = -880, 880, 27 do
			local x, z = gx + (rand() - 0.5) * 22, gz + (rand() - 0.5) * 22
			local roll, scale, turn = rand(), 0.75 + rand() * 0.6, rand() * math.pi * 2
			local nearCity = x > c.x0 - 16 and x < c.x1 + 16 and z > c.z0 - 16 and z < c.z1 + 16
			if nearCity or Map.roadDistance(x, z) <= 10 or lakeDepth(x, z) > 0 or riverDepth(x, z) > 0 then
				continue
			end
			local kind: string? = nil
			-- nothing grows inside the trunk, and only scrub in front of the gate
			if (x - Map.tower[1]) ^ 2 + (z - Map.tower[2]) ^ 2 < 280 ^ 2 then
				kind = nil
			elseif math.abs(x) < 340 and z < -420 then
				kind = if roll < 0.04 then "bush" elseif roll < 0.07 then "rock" else nil
			elseif near(x, z, "meadow", 0) then
				kind = if roll < 0.4 then "flowers" else nil
			elseif near(x, z, "woods", 20) then
				kind = if roll < 0.85 then "pine" elseif roll < 0.95 then "bush" else "rock"
			elseif near(x, z, "orchard", 0) then
				kind = if math.abs(x - Map.areas.orchard.x) > 40 and roll < 0.6 then "blossom" else nil
			elseif near(x, z, "quarry", 40) then
				kind = if roll < 0.5 and not near(x, z, "quarry", -40) then "rock" else nil
			elseif near(x, z, "cathedral", 0) or near(x, z, "cloister", 0) or near(x, z, "arena", 0) then
				kind = if roll < 0.12 then "bush" else nil
			elseif near(x, z, "ridge", 30) then
				kind = if roll < 0.3 then "pine" elseif roll < 0.55 then "rock" else nil
			elseif math.noise(x / 130, z / 130, 7.3) > 0.08 then
				kind = if roll < 0.75 then "tree" elseif roll < 0.88 then "bush" else "flowers"
			else
				kind = if roll < 0.14
					then "tree"
					elseif roll < 0.36 then "flowers"
					elseif roll < 0.46 then "bush"
					elseif roll < 0.52 then "rock"
					else nil
			end
			if kind then
				table.insert(props, { kind = kind, x = x, z = z, scale = scale, turn = turn })
			end
		end
	end
	-- woods out on the frontier: bigger trees, read from the air
	for gx = -4500, 4500, 46 do
		for gz = -4500, 4500, 46 do
			local x, z = gx + (rand() - 0.5) * 38, gz + (rand() - 0.5) * 38
			local roll, scale, turn = rand(), 1.3 + rand() * 1.1, rand() * math.pi * 2
			if math.max(math.abs(x), math.abs(z)) < 900 then
				continue
			end
			local wood = math.noise(x / 390, z / 390, 12.5)
			if roll > (if wood > 0.16 then 0.72 elseif wood > -0.1 then 0.05 else 0.012) then
				continue
			end
			local height = Map.height(x, z)
			local steep = math.abs(Map.height(x + 8, z) - height) + math.abs(Map.height(x, z + 8) - height)
			if height < Map.GROUND + 1 or height > Map.GROUND + 420 or steep > 7 then
				continue
			end
			if math.max(math.abs(x), math.abs(z)) < Map.CORE + 200 and Map.roadDistance(x, z) <= 10 then
				continue
			end
			if Map.material(x, z) == "Water" then
				continue
			end
			local kind = if height > Map.GROUND + 130 then "pine" elseif roll < 0.04 then "rock" else "tree"
			table.insert(props, { kind = kind, x = x, z = z, scale = scale, turn = turn })
		end
	end
	scattered = props
	return table.clone(props)
end

return Map
