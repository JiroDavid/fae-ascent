--!strict
-- Floor 1 as data: the world builder, the minimap and the game services all read this
local Map = {}

Map.SIZE = 1000 -- half width of the world
Map.GROUND = 2
Map.TOWN = 130
Map.POND = { x = 32, z = 4, r = 9.5 }

export type Area = { name: string, x: number, z: number, r: number, levels: string? }
Map.areas = {
	town = { name = "Sanctuary Town", x = 0, z = 0, r = 130 },
	meadow = { name = "Slime Meadow", x = 235, z = 205, r = 80, levels = "1-3" },
	orchard = { name = "Orchard Fields", x = 0, z = 310, r = 90 },
	woods = { name = "Boar Woods", x = -300, z = 280, r = 130, levels = "3-6" },
	quarry = { name = "Old Quarry", x = -360, z = 0, r = 85 },
	lake = { name = "Mirror Lake", x = 390, z = -20, r = 120 },
	ridge = { name = "Wolf Ridge", x = -350, z = -350, r = 130, levels = "6-8" },
	cathedral = { name = "Overgrown Cathedral", x = 0, z = -430, r = 110 },
	cloister = { name = "Ruined Cloister", x = 330, z = -340, r = 85, levels = "8-10" },
	arena = { name = "Tower Gate", x = 0, z = -720, r = 110 },
} :: { [string]: Area }

Map.roads = {
	{ { 0, 40 }, { 0, 130 }, { 0, 240 } },
	{ { 30, 120 }, { 140, 190 }, { 235, 205 } },
	{ { -30, 120 }, { -150, 210 }, { -300, 280 } },
	{ { -40, 0 }, { -200, -10 }, { -360, 0 } },
	{ { 45, 0 }, { 150, -30 }, { 262, -20 } },
	{ { 0, -90 }, { 0, -250 }, { 0, -430 }, { 0, -720 } },
	{ { 0, -250 }, { -180, -300 }, { -350, -350 } },
	{ { 0, -250 }, { 180, -290 }, { 330, -340 } },
} :: { { { number } } }

Map.npcs = {
	guide = { 5, -1 },
	blacksmith = { -15, -10 },
	cook = { 15, -12 },
	tower_keeper = { 6, -36 },
} :: { [string]: { number } }

Map.nodes = {
	{ item = "carrot", x = -14, z = 286 },
	{ item = "carrot", x = -6, z = 292 },
	{ item = "carrot", x = 4, z = 284 },
	{ item = "carrot", x = 14, z = 290 },
	{ item = "copper_ore", x = -350, z = -14 },
	{ item = "copper_ore", x = -372, z = 8 },
	{ item = "copper_ore", x = -356, z = 22 },
	{ item = "river_fish", x = 264, z = -22 },
	{ item = "river_fish", x = 270, z = 14 },
}

-- cottages in and around town, {x, z}
Map.cottages =
	{ { -78, 42 }, { -88, -44 }, { -52, 82 }, { 76, 46 }, { 88, -52 }, { 52, 84 }, { -58, -88 }, { 58, -90 } }

local function smooth(t: number): number
	t = math.clamp(t, 0, 1)
	return t * t * (3 - 2 * t)
end

function Map.roadDistance(x: number, z: number): number
	local best = math.huge
	for _, road in Map.roads do
		for i = 1, #road - 1 do
			local ax, az, bx, bz = road[i][1], road[i][2], road[i + 1][1], road[i + 1][2]
			local dx, dz = bx - ax, bz - az
			local t = math.clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1)
			best = math.min(best, math.sqrt((x - ax - dx * t) ^ 2 + (z - az - dz * t) ^ 2))
		end
	end
	return best
end

-- 0 inside an area that must stay flat, rising to 1 well outside it
local function wildness(x: number, z: number): number
	local wild = smooth((Map.roadDistance(x, z) - 14) / 60)
	for id, area in Map.areas do
		if id ~= "ridge" then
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

local function inPond(x: number, z: number): boolean
	return (x - Map.POND.x) ^ 2 + (z - Map.POND.z) ^ 2 < Map.POND.r ^ 2
end

function Map.height(x: number, z: number): number
	if inPond(x, z) then
		return -2
	end
	if lakeDepth(x, z) > 0 then
		return Map.GROUND - lakeDepth(x, z) * 14
	end
	local hills = math.max(0, math.noise(x / 170, z / 170, 0.7) + 0.35) * 38 + math.noise(x / 55, z / 55, 2.1) * 6
	local ridge = Map.areas.ridge
	local d = math.sqrt((x - ridge.x) ^ 2 + (z - ridge.z) ^ 2)
	local plateau = smooth((ridge.r + 70 - d) / 90) * 22
	local lift = math.max(math.max(0, hills) * wildness(x, z), plateau * smooth((Map.roadDistance(x, z) - 10) / 40))
	local edge = math.max(math.abs(x), math.abs(z))
	local wall = smooth((edge - 850) / 130) * (90 + math.noise(x / 90, z / 90, 5.5) * 60)
	return Map.GROUND + lift + wall
end

-- an Enum.Material name
function Map.material(x: number, z: number): string
	local height = Map.height(x, z)
	if inPond(x, z) or lakeDepth(x, z) > 0.12 then
		return "Water"
	elseif lakeDepth(x, z) > 0 then
		return "Sand"
	end
	local road = Map.roadDistance(x, z)
	local town = math.sqrt(x * x + z * z)
	if road < 7 then
		return if town < Map.TOWN then "Cobblestone" else "Ground"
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
	elseif inside("arena", 0.7) then
		return "Basalt"
	elseif inside("orchard", 0.55) and math.floor(x / 12) % 2 == 0 then
		return "Mud"
	elseif inside("woods") then
		return "LeafyGrass"
	elseif inside("ridge") then
		return if math.noise(x / 25, z / 25, 6) > 0 then "Rock" else "LeafyGrass"
	elseif town < 46 and math.noise(x / 20, z / 20, 8) > -0.15 then
		return "Cobblestone"
	end
	return if math.noise(x / 45, z / 45, 9) > 0.32 then "LeafyGrass" else "Grass"
end

export type Prop = { kind: string, x: number, z: number, scale: number, turn: number }

local scattered: { Prop }? = nil
-- trees, rocks, bushes and flowers, identical on server and client
function Map.scatter(): { Prop }
	if scattered then
		return table.clone(scattered)
	end
	local props: { Prop } = {}
	local seed = 17
	local function rand(): number
		seed = (seed * 16807) % 2147483647
		return seed / 2147483647
	end
	local function near(x: number, z: number, id: string, extra: number): boolean
		local area = Map.areas[id]
		return (x - area.x) ^ 2 + (z - area.z) ^ 2 < (area.r + extra) ^ 2
	end
	for gx = -880, 880, 34 do
		for gz = -880, 880, 34 do
			local x, z = gx + (rand() - 0.5) * 28, gz + (rand() - 0.5) * 28
			local roll, scale, turn = rand(), 0.75 + rand() * 0.6, rand() * math.pi * 2
			if x * x + z * z <= (Map.TOWN + 12) ^ 2 or Map.roadDistance(x, z) <= 10 or lakeDepth(x, z) > 0 then
				continue
			end
			local kind: string? = nil
			if near(x, z, "meadow", 0) then
				kind = if roll < 0.35 then "flowers" else nil
			elseif near(x, z, "woods", 20) then
				kind = if roll < 0.85 then "pine" elseif roll < 0.95 then "bush" else "rock"
			elseif near(x, z, "orchard", 0) then
				kind = if math.abs(x) > 30 and roll < 0.6 then "blossom" else nil
			elseif near(x, z, "quarry", 40) then
				kind = if roll < 0.5 and not near(x, z, "quarry", -40) then "rock" else nil
			elseif near(x, z, "cathedral", 0) or near(x, z, "cloister", 0) or near(x, z, "arena", 0) then
				kind = if roll < 0.08 then "bush" else nil
			elseif near(x, z, "ridge", 30) then
				kind = if roll < 0.3 then "pine" elseif roll < 0.55 then "rock" else nil
			elseif math.noise(x / 130, z / 130, 7.3) > 0.12 then
				kind = if roll < 0.7 then "tree" elseif roll < 0.8 then "bush" else nil
			else
				kind = if roll < 0.08 then "tree" elseif roll < 0.2 then "flowers" elseif roll < 0.26 then "rock" else nil
			end
			if kind then
				table.insert(props, { kind = kind, x = x, z = z, scale = scale, turn = turn })
			end
		end
	end
	scattered = props
	return table.clone(props)
end

return Map
