--!strict
-- Floor 1's land as pure functions: height and material anywhere in the world
local Land = {}

Land.SIZE = 4000 -- half width of the world
Land.SEA = 2
Land.TOWN_BASE = 14
Land.TOWER_Y = 90

export type Point = { number }
export type Pad = { x: number, z: number, hx: number, hz: number, y: number?, fade: number? }

Land.town = {
	{ -1450, 2100 },
	{ -1350, 1720 },
	{ -900, 1620 },
	{ 500, 1620 },
	{ 950, 1760 },
	{ 1150, 2100 },
	{ 1100, 2600 },
	{ 880, 2900 },
	{ 600, 2960 },
	{ -100, 2980 },
	{ -850, 2920 },
	{ -1300, 2600 },
}
-- heights above the sea inside the walls; anything not listed is the town level
Land.levels = {
	{
		name = "harbour",
		height = 6,
		shape = { { 20, 2560 }, { 420, 2400 }, { 900, 2520 }, { 920, 2900 }, { 600, 2990 }, { 100, 3000 }, { 0, 2850 } },
	},
	{
		name = "precinct",
		height = 24,
		shape = { { 595, 1945 }, { 915, 1945 }, { 915, 2265 }, { 595, 2265 } },
	},
	{
		name = "castle",
		height = 80,
		shape = { { -1290, 1970 }, { -950, 1970 }, { -950, 2350 }, { -1290, 2350 } },
	},
}
-- streets climb between levels, so the land ramps along them and stands as a cliff elsewhere
Land.streets = {
	-- in at the gate and down to the great plaza
	{ { -260, 1620 }, { -260, 1760 }, { -260, 2000 }, { -285, 2160 }, { -290, 2200 }, { -300, 2350 }, { -300, 2418 } },
	-- the front lane, out to the fields
	{ { -260, 1760 }, { -620, 1760 }, { -900, 1775 }, { -1220, 1780 } },
	-- the castle ramp
	{ { -285, 2160 }, { -620, 2160 }, { -950, 2160 }, { -985, 2160 } },
	-- over the canal to the old square and the cathedral
	{ { -260, 1760 }, { 60, 1760 }, { 250, 1760 }, { 250, 1830 }, { 250, 1948 } },
	{ { 250, 1760 }, { 620, 1780 }, { 880, 1800 }, { 1020, 2050 } },
	{ { -260, 2000 }, { 60, 2000 }, { 198, 2000 } },
	{ { 302, 2000 }, { 440, 2000 }, { 560, 2100 }, { 650, 2100 } },
	{ { -300, 2350 }, { -80, 2355 }, { 250, 2300 }, { 250, 2200 }, { 250, 2052 } },
	-- round the square's fountain
	{ { 198, 2000 }, { 250, 1948 }, { 302, 2000 }, { 250, 2052 }, { 198, 2000 } },
	-- the harbour front
	{ { 250, 2300 }, { 500, 2370 }, { 850, 2430 }, { 1030, 2320 }, { 1020, 2050 } },
	{ { -300, 2542 }, { -300, 2720 }, { -150, 2870 }, { 10, 2830 } },
	-- the western quarters
	{ { -362, 2480 }, { -500, 2620 }, { -660, 2650 }, { -950, 2620 }, { -1220, 2500 } },
	{ { -660, 2650 }, { -620, 2420 }, { -620, 2160 } },
	{ { -620, 1760 }, { -640, 1950 }, { -620, 2160 } },
	{ { -660, 2650 }, { -760, 2830 } },
}
-- long straight runs get a kink so the lanes wind; the joints keep their places
for s, street in Land.streets do
	local bent = { street[1] }
	for i = 2, #street do
		local a, b = street[i - 1], street[i]
		local dx, dz = b[1] - a[1], b[2] - a[2]
		local long = math.sqrt(dx * dx + dz * dz)
		if long > 120 then
			local off = if (s + i) % 2 == 0 then 13 else -13
			table.insert(bent, { (a[1] + b[1]) / 2 - dz / long * off, (a[2] + b[2]) / 2 + dx / long * off })
		end
		table.insert(bent, b)
	end
	Land.streets[s] = bent
end
Land.canal = { { -80, 1500 }, { -80, 1850 }, { -108, 2150 }, { -70, 2400 }, { 70, 2580 }, { 200, 2700 } }
Land.CANAL_HALF = 22
Land.harbour =
	{ { 120, 2640 }, { 420, 2520 }, { 780, 2580 }, { 800, 2800 }, { 640, 3250 }, { 140, 3250 }, { 60, 2900 } }

Land.gorge = {
	{ -4200, -900 },
	{ -2200, -520 },
	{ -900, -620 },
	{ 200, -420 },
	{ 1400, -600 },
	{ 2100, 100 },
	{ 1900, 900 },
	{ 2300, 1800 },
	{ 1900, 2500 },
	{ 1850, 2900 },
}
Land.GORGE_HALF = 210
-- the sea lies south of this line, west to east
Land.coast = {
	{ -4200, 4300 },
	{ -2200, 3300 },
	{ -1500, 3050 },
	{ -600, 3200 },
	{ 300, 3150 },
	{ 1050, 2850 },
	{ 1500, 2300 },
	{ 2400, 1800 },
	{ 4200, 1300 },
}
Land.lake = { x = -2700, z = 1330, r = 500, isle = 90 }
-- x, z, radius, height
Land.mesas = {
	{ -2300, -1500, 420, 380 },
	{ -1700, -2900, 300, 420 },
	{ 2300, -1900, 380, 340 },
	{ 1500, -1100, 250, 300 },
	{ -2900, -200, 330, 260 },
}
-- flat ground for buildings and fights; filled in by MapLayout
Land.pads = {} :: { Pad }

local function smooth(t: number): number
	t = math.clamp(t, 0, 1)
	return t * t * (3 - 2 * t)
end

local function lineDistance(line: { Point }, x: number, z: number): number
	local best = math.huge
	for i = 1, #line - 1 do
		local ax, az = line[i][1], line[i][2]
		local dx, dz = line[i + 1][1] - ax, line[i + 1][2] - az
		local t = math.clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1)
		local ex, ez = x - ax - dx * t, z - az - dz * t
		best = math.min(best, ex * ex + ez * ez)
	end
	return math.sqrt(best)
end

-- distance to the edge of a polygon, positive inside it
local function within(shape: { Point }, x: number, z: number): number
	local best, inside = math.huge, false
	local j = #shape
	for i = 1, #shape do
		local ax, az, bx, bz = shape[j][1], shape[j][2], shape[i][1], shape[i][2]
		local dx, dz = bx - ax, bz - az
		local t = math.clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1)
		local ex, ez = x - ax - dx * t, z - az - dz * t
		best = math.min(best, ex * ex + ez * ez)
		if (az > z) ~= (bz > z) and x < ax + dx * (z - az) / dz then
			inside = not inside
		end
		j = i
	end
	return if inside then math.sqrt(best) else -math.sqrt(best)
end

function Land.inTown(x: number, z: number): boolean
	return x > -1460 and x < 1160 and z > 1610 and z < 2990 and within(Land.town, x, z) > 0
end

local function streetDistance(x: number, z: number): number
	local best = math.huge
	for _, street in Land.streets do
		best = math.min(best, lineDistance(street, x, z))
	end
	return best
end

-- the walled city's height, continued a little past its walls
local function townLevel(x: number, z: number): number
	local height = Land.TOWN_BASE
	local ramp: number? = nil
	for _, level in Land.levels do
		local d = within(level.shape, x, z)
		if d > -220 then
			ramp = ramp or smooth((streetDistance(x, z) - 20) / 40)
			local wide = 400 + (12 - 400) * (ramp :: number)
			height += (level.height - height) * smooth((d + wide / 2) / wide)
		end
	end
	return Land.SEA + height
end

local function coastAt(x: number): number
	local line = Land.coast
	for i = 1, #line - 1 do
		if x <= line[i + 1][1] then
			local t = math.clamp((x - line[i][1]) / (line[i + 1][1] - line[i][1]), 0, 1)
			return line[i][2] + (line[i + 1][2] - line[i][2]) * t
		end
	end
	return line[#line][2]
end

function Land.gorgeDistance(x: number, z: number): number
	return lineDistance(Land.gorge, x, z) + math.noise(x / 90, z / 90, 3.3) * 34 + math.noise(x / 28, z / 28, 1.7) * 9
end

-- where a road needs a bridge: over the canal or the gorge
function Land.chasm(x: number, z: number): boolean
	return lineDistance(Land.canal, x, z) < Land.CANAL_HALF + 6 or Land.gorgeDistance(x, z) < Land.GORGE_HALF
end

local function wilds(x: number, z: number): number
	local land = 26
		+ math.noise(x / 620, z / 620, 4.2) * 46
		+ math.noise(x / 200, z / 200, 8.8) * 20
		+ math.noise(x / 60, z / 60, 2.6) * 5
	-- the forest rolls in steep little hills
	local forest = smooth((700 - math.abs(z - 500)) / 400)
	if forest > 0 then
		land += forest * math.max(0, math.noise(x / 260, z / 260, 12.5) + 0.2) * 90
	end
	land = math.max(6, land)

	local north = smooth((-500 - z) / 500)
	if north > 0 then
		land += north * (60 + math.max(0, math.noise(x / 420, z / 420, 6.1)) * 150)
	end

	for _, m in Land.mesas do
		local d = math.sqrt((x - m[1]) ^ 2 + (z - m[2]) ^ 2)
		if d < m[3] + 80 then
			local rise = smooth((m[3] - d - math.noise(x / 75, z / 75, 5) * 46) / 55)
			land += math.max(0, m[4] - land) * rise
		end
	end

	-- the rim of the world
	local edge = math.max(math.abs(x), math.abs(z))
	if edge > 3600 then
		-- just enough of a lip to hide where the ground stops, inside the fog
		land += smooth((edge - 3600) / 300) * (70 + math.noise(x / 260, z / 260, 5.5) * 40)
	end

	local lake = Land.lake
	local d = math.sqrt((x - lake.x) ^ 2 + (z - lake.z) ^ 2)
	if d < lake.r + 500 then
		d += math.noise(x / 300, z / 300, 0.9) * 220 + math.noise(x / 110, z / 110, 2.9) * 70
		if d < lake.r + 200 then
			land *= smooth((d - lake.r) / 200)
			if d < lake.r then
				land = -34 * smooth((lake.r - d) / 90)
				local isle = math.sqrt((x - lake.x) ^ 2 + (z - lake.z) ^ 2)
				land += 56 * smooth((lake.isle - isle) / 50)
			end
		end
	end
	return land
end

-- everything outside the works of people: hills, gorge and sea, without pads or town
local function natural(x: number, z: number): number
	local land = wilds(x, z)

	local c = Land.gorgeDistance(x, z)
	if c < 800 then
		-- highland along the gorge, sinking toward the sea
		local high = 150 + math.noise(x / 180, z / 180, 7) * 40
		high = land + (math.max(land, high) - land) * smooth((1600 - z) / 700)
		land += (high - land) * smooth((800 - c) / 450)
		-- two steps down, so there are ledges to build on
		local lower = smooth((c - 180) / 34) * 0.55 + smooth((c - 125) / 30) * 0.45
		land = 8 + (land - 8) * lower
		if c < 58 then
			land = 8 - 20 * smooth((58 - c) / 20)
		end
	end

	local shore = z - coastAt(x) + math.noise(x / 170, z / 170, 3.1) * 70
	if shore > -170 then
		land += (math.min(land, 4) - land) * smooth((shore + 170) / 170)
		if shore > 0 then
			land = math.min(land, 4 - 34 * smooth(shore / 120))
		end
	end
	return Land.SEA + land
end

local function shaped(x: number, z: number): number
	if x < -1950 or x > 1650 or z < 1100 or z > 3480 then
		return natural(x, z)
	end
	local inside = within(Land.town, x, z)
	if inside > 0 then
		return townLevel(x, z)
	end
	local out = natural(x, z)
	-- a level strip outside the walls, so no hill buries them
	if inside > -450 and out > Land.SEA then
		local edge = townLevel(x, z)
		return edge + (out - edge) * smooth((-inside - 90) / 360)
	end
	return out
end

function Land.height(x: number, z: number): number
	-- the flat court under the tower gate
	local court = math.sqrt((x / 1.3) ^ 2 + (z + 2480) ^ 2)
	local height: number
	if court < 420 then
		height = Land.SEA + Land.TOWER_Y
	else
		height = shaped(x, z)
		if court < 800 then
			height = Land.SEA + Land.TOWER_Y + (height - Land.SEA - Land.TOWER_Y) * smooth((court - 420) / 380)
		end
	end

	for _, pad in Land.pads do
		local dx, dz = math.abs(x - pad.x) - pad.hx, math.abs(z - pad.z) - pad.hz
		local fade = pad.fade or 60
		if dx < fade and dz < fade then
			local y = pad.y
			if not y then
				y = shaped(pad.x, pad.z)
				pad.y = y
			end
			height += ((y :: number) - height) * smooth(1 - math.sqrt(math.max(dx, 0) ^ 2 + math.max(dz, 0) ^ 2) / fade)
		end
	end

	-- water cut through the town
	if x > -200 and x < 860 and z > 1480 and z < 3320 then
		if z < 2830 and lineDistance(Land.canal, x, z) < Land.CANAL_HALF then
			height = Land.SEA - 10
		elseif within(Land.harbour, x, z) > 0 then
			height = Land.SEA - 14
		end
	end
	-- the sandbar the lighthouse stands on
	local bar = math.sqrt(((x - 790) / 1.7) ^ 2 + (z - 3170) ^ 2)
	if bar < 70 then
		height = math.max(height, Land.SEA - 14 + 19 * smooth((70 - bar) / 36))
	end
	return height
end

return Land
