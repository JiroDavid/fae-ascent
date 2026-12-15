--!strict
-- the plan of Aster, after art/refs/city_plan.png: districts, house plots and where every little thing stands.
-- x grows east and z south; the tower is north, the sea south.
local Land = require("./Land")

local Town = {}

export type Landmark = {
	id: string,
	assets: { string },
	x: number,
	z: number,
	-- the point its front looks at
	fx: number,
	fz: number,
	r: number,
	scale: number?,
}

Town.landmarks = {
	{ id = "keep", assets = { "Citadel" }, x = -1110, z = 2160, fx = -900, fz = 2160, r = 140, scale = 1.15 },
	{ id = "cathedral", assets = { "Church" }, x = 755, z = 2105, fx = 520, fz = 2105, r = 100, scale = 1.45 },
	{ id = "lighthouse", assets = { "Beacon" }, x = 790, z = 3170, fx = 400, fz = 3000, r = 24 },
} :: { Landmark }

export type Rect = { x0: number, z0: number, x1: number, z1: number }
Town.castle = { x0 = -1290, z0 = 1970, x1 = -950, z1 = 2350 } :: Rect
Town.precinct = { x0 = 610, z0 = 1960, x1 = 900, z1 = 2250 } :: Rect
Town.square = { x0 = 60, z0 = 1830, x1 = 440, z1 = 2200 } :: Rect
Town.market = { x0 = -580, z0 = 1885, x1 = -330, z1 = 2010 } :: Rect
Town.farms = {
	{ x0 = -1240, z0 = 1790, x1 = -700, z1 = 1880 },
	{ x0 = -1270, z0 = 2385, x1 = -1010, z1 = 2475 },
	{ x0 = -1120, z0 = 2660, x1 = -800, z1 = 2820 },
} :: { Rect }
Town.pasture = { x0 = 560, z0 = 2620, x1 = 900, z1 = 2780 } :: Rect
-- the two round plazas: x, z, radius
Town.fountains = { { -300, 2480, 62 }, { 250, 2000, 52 } }
-- where the outer wall opens: x, z and the way out
Town.gates = { { -260, 1620, 0, -1 }, { -1400, 1910, -0.967, -0.254 }, { 1125, 2350, 0.995, 0.1 } }
Town.orchards =
	{ { x0 = 930, z0 = 2440, x1 = 1070, z1 = 2600 }, { x0 = -640, z0 = 1650, x1 = -500, z1 = 1730 } } :: { Rect }

export type Building = {
	x: number,
	z: number,
	hx: number,
	hz: number,
	turn: number,
	shape: number,
	style: number,
}

-- cottage models and their half width and depth
Town.HOMES = {
	{ "CotRed", 10, 10 },
	{ "CotBlue", 11, 10 },
	{ "CotPurple", 9, 10 },
	{ "CotTeal", 12, 11 },
	{ "CotOrange", 8, 9 },
	{ "CotGreen", 10, 9 },
	{ "CotEllRed", 14, 10 },
	{ "CotEllBlue", 14, 9 },
	{ "CotTower", 11, 11 },
	{ "CotShop", 11, 12 },
	{ "CotTall", 8, 9 },
	{ "CotBarn", 13, 10 },
} :: { any }

export type World = {
	height: (number, number) -> number,
	material: (number, number) -> string,
	roadDistance: (number, number) -> number,
	halls: { { x: number, z: number, hx: number, hz: number } },
}

local function random(seed: number): () -> number
	return function()
		seed = (seed * 16807) % 2147483647
		return seed / 2147483647
	end
end

local function inside(r: Rect, x: number, z: number, pad: number?): boolean
	local p = pad or 0
	return x > r.x0 - p and x < r.x1 + p and z > r.z0 - p and z < r.z1 + p
end
Town.inside = inside

-- on or beside a district's own wall
local function onEdge(r: Rect, x: number, z: number, reach: number): boolean
	return inside(r, x, z, reach) and not inside(r, x, z, -reach)
end

local function reserved(world: World, x: number, z: number, reach: number): boolean
	if inside(Town.castle, x, z, reach + 14) or inside(Town.precinct, x, z, reach + 4) then
		return true
	end
	if
		inside(Town.market, x, z, reach)
		or inside(Town.pasture, x, z, reach)
		or onEdge(Town.square, x, z, reach + 3)
	then
		return true
	end
	-- the great tree, its platform and stair
	if (x - 122) ^ 2 + (z - 1908) ^ 2 < (36 + reach) ^ 2 then
		return true
	end
	for _, list in { Town.farms, Town.orchards } do
		for _, field in list do
			if inside(field, x, z, reach) then
				return true
			end
		end
	end
	for _, f in Town.fountains do
		if (x - f[1]) ^ 2 + (z - f[2]) ^ 2 < (f[3] + reach) ^ 2 then
			return true
		end
	end
	for _, hall in world.halls do
		if math.abs(hall.x - x) < hall.hx + reach + 2 and math.abs(hall.z - z) < hall.hz + reach + 4 then
			return true
		end
	end
	for _, mark in Town.landmarks do
		if (mark.x - x) ^ 2 + (mark.z - z) ^ 2 < (mark.r + reach) ^ 2 then
			return true
		end
	end
	return false
end

-- clear of walls, water and roads, and level enough to build on
local function level(world: World, x: number, z: number, hx: number, hz: number, turn: number): boolean
	if world.roadDistance(x, z) < 12 then
		return false
	end
	local cos, sin = math.cos(turn), math.sin(turn)
	local low, high = math.huge, -math.huge
	for _, s in { { -1, -1 }, { 0, -1 }, { 1, -1 }, { 1, 0 }, { 1, 1 }, { 0, 1 }, { -1, 1 }, { -1, 0 }, { 0, 0 } } do
		local lx, lz = s[1] * hx, s[2] * hz
		local px, pz = x + lx * cos + lz * sin, z - lx * sin + lz * cos
		for _, o in { { 12, 0 }, { -12, 0 }, { 0, 12 }, { 0, -12 } } do
			if not Land.inTown(px + o[1], pz + o[2]) then
				return false
			end
		end
		if world.roadDistance(px, pz) < 6 or Land.chasm(px, pz) or world.material(px, pz) == "Water" then
			return false
		end
		local h = world.height(px, pz)
		low, high = math.min(low, h), math.max(high, h)
	end
	return high - low < 4 and low > Land.SEA + 1
end

function Town.houses(world: World): { Building }
	local rand = random(53)
	local built: { Building } = {}
	-- plots bucketed by 60 studs so overlap checks stay quick
	local cells: { [number]: { Building } } = {}
	local function key(x: number, z: number): number
		return math.floor(x / 60) * 10000 + math.floor(z / 60)
	end
	local function free(x: number, z: number, radius: number): boolean
		for dx = -60, 60, 60 do
			for dz = -60, 60, 60 do
				for _, other in cells[key(x + dx, z + dz)] or {} do
					local need = radius + (other.hx + other.hz) / 2
					if (other.x - x) ^ 2 + (other.z - z) ^ 2 < need ^ 2 then
						return false
					end
				end
			end
		end
		return true
	end
	local function try(x: number, z: number, toX: number, toZ: number, shape: number): boolean
		local home = Town.HOMES[shape]
		local hx, hz = home[2], home[3]
		-- the front, local -Z, looks at the street
		local turn = math.atan2(x - toX, z - toZ) + (rand() - 0.5) * 0.2
		if not free(x, z, (hx + hz) / 2 + 1.5) or reserved(world, x, z, math.max(hx, hz)) then
			return false
		end
		if not level(world, x, z, hx, hz, turn) then
			return false
		end
		local plot = { x = x, z = z, hx = hx, hz = hz, turn = turn, shape = shape, style = #built + shape }
		table.insert(built, plot)
		local k = key(x, z)
		cells[k] = cells[k] or {}
		table.insert(cells[k], plot)
		return true
	end
	local function pick(): number
		return 1 + math.floor(rand() * #Town.HOMES) % #Town.HOMES
	end
	-- along both sides of every street
	for _, street in Land.streets do
		for i = 1, #street - 1 do
			local ax, az = street[i][1], street[i][2]
			local dx, dz = street[i + 1][1] - ax, street[i + 1][2] - az
			local long = math.sqrt(dx * dx + dz * dz)
			dx, dz = dx / long, dz / long
			for _, side in { -1, 1 } do
				local d = 4 + rand() * 8
				while d < long do
					local shape = pick()
					local home = Town.HOMES[shape]
					local off = 10 + home[3] + rand() * 4
					local px, pz = ax + dx * d, az + dz * d
					if try(px - dz * off * side, pz + dx * off * side, px, pz, shape) then
						d += home[2] * 2 + 2 + rand() * 6
					else
						d += 5
					end
				end
			end
		end
	end
	-- lanes and courtyards behind, facing whichever street is nearest
	for gz = 1640, 2960, 28 do
		for gx = -1420, 1140, 28 do
			local x, z = gx + (rand() - 0.5) * 12, gz + (rand() - 0.5) * 12
			if rand() > 0.55 then
				continue
			end
			local best, toX, toZ = math.huge, x, z - 1
			for _, street in Land.streets do
				for _, point in street do
					local d = (point[1] - x) ^ 2 + (point[2] - z) ^ 2
					if d < best then
						best, toX, toZ = d, point[1], point[2]
					end
				end
			end
			try(x, z, toX, toZ, pick())
		end
	end
	return built
end

-- everything that is not a house --------------------------------------------------

export type Prop = {
	name: string,
	x: number,
	z: number,
	turn: number,
	scale: number?,
	-- a fixed height instead of the ground under it
	y: number?,
	-- which part of town, for streaming and shadows
	group: string,
}

-- the turn that makes local -Z look along (dx, dz)
local function facing(dx: number, dz: number): number
	return math.atan2(-dx, -dz)
end

local STALLS = { "StallFood", "StallCloth", "StallWares", "StallGold", "StallPurple", "StallTeal", "StallOrange" }
local FOLK = { "FolkRed", "FolkBlue", "FolkGreen", "FolkPlum" }
local CLUTTER = { "Bench2", "Cargo", "Cart", "Signpost" }
local CROPS = { "CropGreen", "CropGold", "CropRed" }

function Town.props(world: World, houses: { Building }): { Prop }
	local rand = random(71)
	local list: { Prop } = {}
	local city = Land.SEA + Land.TOWN_BASE
	local function put(group: string, name: string, x: number, z: number, turn: number?, y: number?, scale: number?)
		table.insert(list, { name = name, x = x, z = z, turn = turn or 0, y = y, scale = scale, group = group })
	end

	local function clearOfHouses(x: number, z: number, room: number): boolean
		for _, b in houses do
			if math.abs(b.x - x) < 40 and math.abs(b.z - z) < 40 then
				local need = math.max(b.hx, b.hz) + room
				if (b.x - x) ^ 2 + (b.z - z) ^ 2 < need ^ 2 then
					return false
				end
			end
		end
		return true
	end

	-- the outer wall, one edge at a time, with towers at the corners and along the runs
	local cx, cz = 0, 0
	for _, p in Land.town do
		cx += p[1] / #Land.town
		cz += p[2] / #Land.town
	end
	local function nearGate(x: number, z: number): boolean
		for _, gate in Town.gates do
			if (x - gate[1]) ^ 2 + (z - gate[2]) ^ 2 < 46 ^ 2 then
				return true
			end
		end
		return false
	end
	local count_ = #Land.town
	for i = 1, count_ do
		local a, b = Land.town[i], Land.town[i % count_ + 1]
		local dx, dz = b[1] - a[1], b[2] - a[2]
		local long = math.sqrt(dx * dx + dz * dz)
		local ux, uz = dx / long, dz / long
		local nx, nz = uz, -ux
		if nx * ((a[1] + b[1]) / 2 - cx) + nz * ((a[2] + b[2]) / 2 - cz) < 0 then
			nx, nz = -nx, -nz
		end
		local turn = facing(nx, nz)
		local pieces = math.max(1, math.floor(long / 40 + 0.5))
		local step = long / pieces
		local function open(x: number, z: number): boolean
			return world.material(x, z) == "Water" or Land.chasm(x, z) or nearGate(x, z)
		end
		for k = 1, pieces do
			local d = (k - 0.5) * step
			local x, z = a[1] + ux * d, a[2] + uz * d
			if not open(x, z) then
				put("Walls", "WallSeg", x, z, turn, city, step / 40)
			end
			local tx, tz = a[1] + ux * k * step, a[2] + uz * k * step
			if k < pieces and k % 4 == 0 and not open(tx, tz) then
				put("Walls", "WallTurret", tx, tz, turn, city)
			end
		end
		if world.material(a[1], a[2]) ~= "Water" then
			put("Walls", "WallTurret", a[1], a[2], turn, city)
		end
	end
	for _, gate in Town.gates do
		put("Walls", "GateHouse", gate[1], gate[2], facing(gate[3], gate[4]), city)
	end
	put("Walls", "WaterGate", Land.canal[2][1], 1620, facing(0, -1), city)

	-- district walls: a low wall with a gate at each listed spot
	local function ring(r: Rect, y: number, gates: { { number } })
		local edges = {
			{ r.x0, r.z0, r.x1, r.z0, 0, -1 },
			{ r.x1, r.z0, r.x1, r.z1, 1, 0 },
			{ r.x1, r.z1, r.x0, r.z1, 0, 1 },
			{ r.x0, r.z1, r.x0, r.z0, -1, 0 },
		}
		for _, e in edges do
			local dx, dz = e[3] - e[1], e[4] - e[2]
			local long = math.sqrt(dx * dx + dz * dz)
			local pieces = math.max(1, math.floor(long / 24 + 0.5))
			for k = 1, pieces do
				local t = (k - 0.5) / pieces
				local x, z = e[1] + dx * t, e[2] + dz * t
				local open = Land.chasm(x, z) or world.roadDistance(x, z) < 8
				for _, g in gates do
					open = open or (x - g[1]) ^ 2 + (z - g[2]) ^ 2 < 26 ^ 2
				end
				if not open then
					put("Walls", "LowWall", x, z, facing(e[5], e[6]), y, long / pieces / 24)
				end
			end
		end
		for _, g in gates do
			put("Walls", "LowGate", g[1], g[2], facing(g[3], g[4]), y)
		end
	end
	ring(Town.precinct, world.height(700, 2105), { { 610, 2100, -1, 0 } })
	ring(Town.square, city, { { 250, 1830, 0, -1 }, { 60, 2000, -1, 0 }, { 440, 2000, 1, 0 }, { 250, 2200, 0, 1 } })

	-- the rock under the castle, and what stands in its court
	local castle = Town.castle
	local rim = {
		{ castle.x0, castle.z0, castle.x1, castle.z0, 0, -1 },
		{ castle.x1, castle.z0, castle.x1, castle.z1, 1, 0 },
		{ castle.x1, castle.z1, castle.x0, castle.z1, 0, 1 },
		{ castle.x0, castle.z1, castle.x0, castle.z0, -1, 0 },
	}
	for _, e in rim do
		local dx, dz = e[3] - e[1], e[4] - e[2]
		local long = math.sqrt(dx * dx + dz * dz)
		local pieces = math.max(1, math.floor(long / 40 + 0.5))
		for k = 1, pieces do
			local t = (k - 0.5) / pieces
			local x, z = e[1] + dx * t, e[2] + dz * t
			-- the ramp comes up through the east face
			if math.abs(z - 2160) > 40 or e[5] ~= 1 then
				put("Walls", "RockWall", x + e[5] * 7, z + e[6] * 7, facing(e[5], e[6]), city, long / pieces / 40)
			end
		end
	end
	-- barracks and lodgings packed round the keep
	local north, south = castle.z0 + 30, castle.z1 - 30
	for i, x in { -1258, -1208, -1158, -1108, -1058, -1008 } do
		put("Court", "Town" .. (1 + i % 8), x, north, facing(0, 1))
		put("Court", "Town" .. (1 + (i + 4) % 8), x, south, facing(0, -1))
	end
	for i, z in { 2062, 2112, 2162, 2212, 2262 } do
		put("Court", "Town" .. (1 + (i * 3) % 8), castle.x0 + 30, z, facing(1, 0))
	end
	for _, spot in { { -972, 2050 }, { -972, 2095 }, { -972, 2225 }, { -972, 2270 } } do
		put("Court", "Cargo", spot[1], spot[2], rand() * 6)
		put("Court", "FolkRed", spot[1] - 8, spot[2] + 6, rand() * 6)
		put("Court", "Wood1", spot[1] + 4, spot[2] - 16, rand() * 6, nil, 0.3)
	end

	-- the cathedral precinct: cloisters on three sides, graves, hedged gardens and blossom
	local close = Town.precinct
	for x = close.x0 + 30, close.x1 - 30, 30 do
		put("Precinct", "CloisterSeg", x, close.z0 + 14, facing(0, 1))
		put("Precinct", "CloisterSeg", x, close.z1 - 14, facing(0, -1))
	end
	for z = close.z0 + 45, close.z1 - 45, 30 do
		put("Precinct", "CloisterSeg", close.x1 - 14, z, facing(-1, 0))
	end
	for _, z in { 2008, 2034, 2176, 2202 } do
		for x = 626, 706, 20 do
			local bed = if z == 2008 or z == 2202 then "FlowerBed" else "Hedge"
			put("Precinct", bed, x, z)
		end
		put("Precinct", "Graves", 850, z)
		put("Precinct", "Graves", 820, if z < 2105 then z - 10 else z + 10)
	end
	for _, x in { 735, 765, 795 } do
		for _, z in { 2008, 2202 } do
			put("Precinct", "Wood2", x, z, rand() * 6, nil, 0.34)
		end
	end
	for x = 624, 660, 18 do
		put("Precinct", "StreetLamp", x, 2086, facing(0, 1))
		put("Precinct", "StreetLamp", x, 2124, facing(0, -1))
		put("Precinct", "Shrub2", x + 9, 2066, rand() * 6, nil, 0.5)
		put("Precinct", "Shrub2", x + 9, 2144, rand() * 6, nil, 0.5)
	end

	-- the old square: fountain, white tower and the great tree
	put("Square", "Fountain2", 250, 2000)
	put("Square", "ClockTower", 385, 1885, facing(-1, 1))
	put("Square", "Elder6", 122, 1892, 0, nil, 0.34)
	for i = 0, 7 do
		local a = i * math.pi / 4 + 0.4
		local turn = facing(-math.cos(a), -math.sin(a))
		put(
			"Square",
			if i % 2 == 0 then "Bench2" else "StreetLamp",
			250 + math.cos(a) * 36,
			2000 + math.sin(a) * 36,
			turn
		)
		put(
			"Square",
			if i % 2 == 0 then "Bench2" else "FlowerBed",
			-300 + math.cos(a) * 48,
			2480 + math.sin(a) * 48,
			turn
		)
	end

	-- the market: rows of stalls facing each other, carts and goods between
	local m = Town.market
	for row, z in { m.z0 + 12, m.z0 + 46, m.z0 + 76, m.z0 + 110 } do
		for x = m.x0 + 12, m.x1 - 12, 21 do
			if rand() < 0.88 then
				put(
					"Market",
					STALLS[1 + math.floor(rand() * #STALLS) % #STALLS],
					x,
					z,
					facing(0, if row % 2 == 1 then 1 else -1)
				)
			end
			if rand() < 0.3 then
				put("Market", if rand() < 0.5 then "Cargo" else "Cart", x + 10, z + (rand() - 0.5) * 8, rand() * 6)
			end
		end
	end

	-- fields, pasture, hay and fences
	for f, farm in Town.farms do
		local k = f
		for x = farm.x0 + 18, farm.x1 - 16, 34 do
			for z = farm.z0 + 14, farm.z1 - 12, 26 do
				k += 1
				if k % 7 == 0 then
					put("Fields", "Haystack", x - 6, z)
					put("Fields", "Haystack", x + 6, z + 4)
				else
					put("Fields", CROPS[1 + (k // 2) % 3], x, z)
				end
			end
		end
		for x = farm.x0 + 10, farm.x1 - 10, 20 do
			put("Fields", "RailFence", x, farm.z0 - 2)
			put("Fields", "RailFence", x, farm.z1 + 2)
		end
	end
	local p = Town.pasture
	for x = p.x0 + 10, p.x1 - 10, 20 do
		put("Fields", "RailFence", x, p.z0)
		put("Fields", "RailFence", x, p.z1)
	end
	for z = p.z0 + 10, p.z1 - 10, 20 do
		put("Fields", "RailFence", p.x0, z, math.pi / 2)
		put("Fields", "RailFence", p.x1, z, math.pi / 2)
	end
	for i = 1, 26 do
		local x, z = p.x0 + 20 + rand() * (p.x1 - p.x0 - 40), p.z0 + 18 + rand() * (p.z1 - p.z0 - 36)
		put("Fields", if i % 4 == 0 then "Cow" else "Sheep", x, z, rand() * 6)
	end

	-- canal banks on both sides, and bridges where the streets cross
	local crossings: { { number } } = {}
	for _, street in Land.streets do
		for i = 1, #street - 1 do
			local ax, az = street[i][1], street[i][2]
			local dx, dz = street[i + 1][1] - ax, street[i + 1][2] - az
			local long = math.sqrt(dx * dx + dz * dz)
			for j = 1, #Land.canal - 1 do
				local c, d = Land.canal[j], Land.canal[j + 1]
				local ex, ez = d[1] - c[1], d[2] - c[2]
				local cross = dx * ez - dz * ex
				if math.abs(cross) > 1 then
					local t = ((c[1] - ax) * ez - (c[2] - az) * ex) / cross
					local u = ((c[1] - ax) * dz - (c[2] - az) * dx) / cross
					if t >= 0 and t <= 1 and u >= 0 and u < 1 then
						table.insert(crossings, { ax + dx * t, az + dz * t, dx / long, dz / long })
					end
				end
			end
		end
	end
	table.insert(crossings, { -80, 1885, 1, 0 })
	table.insert(crossings, { -102, 2180, 1, 0 })
	table.sort(crossings, function(a, b)
		return a[2] < b[2]
	end)
	for i, spot in crossings do
		-- a bridge runs along its local Z
		put(
			"Canal",
			if i == 3 then "TimberBridge" else "StoneBridge",
			spot[1],
			spot[2],
			math.atan2(spot[3], spot[4]),
			city
		)
	end
	for j = 1, #Land.canal - 1 do
		local c, d = Land.canal[j], Land.canal[j + 1]
		local ex, ez = d[1] - c[1], d[2] - c[2]
		local long = math.sqrt(ex * ex + ez * ez)
		ex, ez = ex / long, ez / long
		for s = 12, long - 6, 24 do
			for _, side in { -1, 1 } do
				local nx, nz = -ez * side, ex * side
				local x, z = c[1] + ex * s + nx * Land.CANAL_HALF, c[2] + ez * s + nz * Land.CANAL_HALF
				local under = false
				for _, spot in crossings do
					under = under or (x - spot[1]) ^ 2 + (z - spot[2]) ^ 2 < 24 ^ 2
				end
				if not under and Land.inTown(x, z) and world.height(x + nx * 3, z + nz * 3) > Land.SEA + 1 then
					put("Canal", "BankSeg", x, z, facing(-nx, -nz), city)
				end
			end
		end
		-- boats moored along it
		put(
			"Canal",
			"Rowboat",
			c[1] + ex * long * 0.35 - ez * 9,
			c[2] + ez * long * 0.35 + ex * 9,
			math.atan2(ex, ez),
			Land.SEA - 1
		)
	end

	-- the harbour: piers, cranes, warehouses and ships
	local edge = Land.harbour
	for i = 1, 3 do
		local a, b = edge[i], edge[i + 1]
		local dx, dz = b[1] - a[1], b[2] - a[2]
		local long = math.sqrt(dx * dx + dz * dz)
		local ux, uz = dx / long, dz / long
		-- out of the water, away from the middle of the basin
		local nx, nz = uz, -ux
		if nx * (430 - a[1]) + nz * (2860 - a[2]) > 0 then
			nx, nz = -nx, -nz
		end
		for s = 40, long - 30, 74 do
			local x, z = a[1] + ux * s, a[2] + uz * s
			put("Harbour", "PierSeg", x - nx * 16, z - nz * 16, facing(nx, nz), Land.SEA + 4)
			put("Harbour", "PierSeg", x - nx * 48, z - nz * 48, facing(nx, nz), Land.SEA + 4)
			put("Harbour", "Cargo", x + nx * 12, z + nz * 12, rand() * 6)
			local boat = if rand() < 0.5 then "Sloop" else "Rowboat"
			put("Harbour", boat, x - nx * 36 + ux * 22, z - nz * 36 + uz * 22, math.atan2(nx, nz), Land.SEA)
		end
		for s = 60, long - 40, 130 do
			local x, z = a[1] + ux * s, a[2] + uz * s
			local wx, wz = x + nx * 54, z + nz * 54
			put("Harbour", "Crane", x + nx * 16 + ux * 30, z + nz * 16 + uz * 30, facing(-nx, -nz))
			if Land.inTown(wx, wz) and clearOfHouses(wx, wz, 14) then
				put("Harbour", "Warehouse", wx, wz, facing(-nx, -nz))
			end
		end
	end
	for i, spot in { { 300, 2900 }, { 520, 2760 }, { 380, 3330 }, { 80, 3480 }, { -520, 3420 }, { 900, 3380 } } do
		put("Harbour", "Galleon", spot[1], spot[2], i * 1.7, Land.SEA)
	end
	for i = 1, 10 do
		put("Harbour", "Rowboat", 180 + rand() * 500, 2680 + rand() * 420, i, Land.SEA)
	end

	-- orchards in rows, and the platform round the square's great tree
	for _, yard_ in Town.orchards do
		for x = yard_.x0 + 14, yard_.x1 - 10, 28 do
			for z = yard_.z0 + 14, yard_.z1 - 10, 28 do
				put("Fields", "Wood" .. (1 + (x + z) // 28 % 2), x, z, rand() * 6, nil, 0.24)
			end
		end
		for x = yard_.x0 + 10, yard_.x1 - 10, 20 do
			put("Fields", "RailFence", x, yard_.z0)
			put("Fields", "RailFence", x, yard_.z1)
		end
	end
	put("Square", "TreeDeck", 122, 1892, math.pi)

	-- outside the walls
	put("Outside", "Windmill", -520, 1530, facing(1, -1))
	put("Outside", "Signpost", -232, 1570)

	-- along every street: lamps, then signs, benches, carts and people
	local k = 0
	for _, street in Land.streets do
		for i = 1, #street - 1 do
			local ax, az = street[i][1], street[i][2]
			local dx, dz = street[i + 1][1] - ax, street[i + 1][2] - az
			local long = math.sqrt(dx * dx + dz * dz)
			dx, dz = dx / long, dz / long
			for d = 14, long - 10, 21 do
				k += 1
				local side = if k % 2 == 0 then 1 else -1
				local x, z = ax + dx * d - dz * 10.5 * side, az + dz * d + dx * 10.5 * side
				if Land.chasm(x, z) or not Land.inTown(x, z) or inside(Town.castle, x, z, 4) then
					continue
				end
				local turn = facing(dz * side, -dx * side)
				local roll = k % 6
				if roll == 0 or roll == 3 then
					put("Streets", "StreetLamp", x, z, turn)
				elseif roll == 1 or roll == 5 then
					put("Streets", FOLK[1 + k % 4], x + dz * side * 3, z - dx * side * 3, rand() * 6)
				elseif roll == 4 then
					put("Streets", CLUTTER[1 + (k // 6) % 4], x, z, turn)
				end
			end
		end
	end

	-- every gap left: trees, bushes and flower beds
	for gz = 1640, 2960, 24 do
		for gx = -1420, 1140, 24 do
			local x, z = gx + (rand() - 0.5) * 14, gz + (rand() - 0.5) * 14
			local roll, turn = rand(), rand() * 6
			if not Land.inTown(x, z) or not Land.inTown(x + 14, z) or not Land.inTown(x - 14, z) then
				continue
			end
			if Land.chasm(x, z) or world.material(x, z) == "Water" or world.roadDistance(x, z) < 14 then
				continue
			end
			if reserved(world, x, z, 7) or not clearOfHouses(x, z, 5) then
				continue
			end
			if roll < 0.2 then
				put("Green", "Wood" .. (1 + math.floor(turn) % 4), x, z, turn, nil, 0.26 + rand() * 0.14)
			elseif roll < 0.48 then
				put("Green", "Shrub" .. (1 + math.floor(turn) % 3), x, z, turn, nil, 0.45 + rand() * 0.3)
			elseif roll < 0.54 then
				put("Green", "FlowerBed", x, z, turn, nil, 0.7)
			end
		end
	end
	return list
end

return Town
