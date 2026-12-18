--!strict
-- Elderwood landform for the world-tree city: island-local x east (toward the dock), z south, centre at Shape.Centre.
-- A root plateau carries the Elder Tree; cliffs and falls on its south and west rims, terraces down to the east glade town,
-- a lake, Fernhollow meadow in the south, forested ridges in the north, an older harbour corner kept in the east.
local Shape = {}

Shape.Centre = Vector3.new(-5500, 0, 0)
Shape.Tree = Vector3.new(-300, 0, -60)
Shape.PlateauY = 150
Shape.Half = 1700

local TREE_X, TREE_Z = -300, -60
local PLATEAU_Y = 150

local function sm(a: number, b: number, x: number): number
	local t = math.clamp((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

local function lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

local function fbm(x: number, z: number, scale: number, seed: number, octaves: number): number
	local sum, amp, freq, norm = 0, 1, 1 / scale, 0
	for _ = 1, octaves do
		sum += math.noise(x * freq, z * freq, seed) * amp
		norm += amp
		amp *= 0.5
		freq *= 2.03
	end
	return sum / norm * 1.6
end

local function ridged(x: number, z: number, scale: number, seed: number): number
	local n = 1 - math.abs(math.noise(x / scale, z / scale, seed) * 1.6)
	local m = 1 - math.abs(math.noise(x / scale * 2.1, z / scale * 2.1, seed + 3) * 1.6)
	return math.clamp(n * n * 0.7 + m * m * 0.3, 0, 1)
end

-- rivers: points { x, z, water surface, half width }; fall = true on a segment means a drop with no water fill
type River = { pts: { { number } }, falls: { [number]: boolean } }
Shape.Rivers = {
	{
		pts = {
			{ -205, 62, 147, 22 }, { -140, 110, 146, 10 }, { -80, 160, 145, 11 }, { -40, 196, 144, 12 },
			{ -12, 232, 76, 16 }, { 30, 262, 74, 30 }, { 110, 312, 66, 12 }, { 190, 350, 58, 13 },
			{ 250, 372, 42, 14 }, { 330, 395, 41, 60 }, { 450, 420, 40, 16 }, { 560, 430, 34, 16 },
			{ 640, 440, 30, 15 }, { 700, 445, 16, 17 }, { 800, 430, 12, 18 }, { 920, 405, 6, 20 }, { 1010, 395, 1, 24 }, { 1140, 420, 0, 34 },
		},
		falls = { [4] = true, [8] = true, [13] = true },
	},
	{
		pts = {
			{ -430, -170, 146, 18 }, { -500, -150, 145, 9 }, { -560, -146, 144, 10 }, { -600, -150, 143, 11 },
			{ -650, -156, 38, 14 }, { -720, -160, 36, 44 }, { -820, -120, 30, 14 }, { -930, -80, 20, 15 },
			{ -1040, -60, 10, 16 }, { -1150, -50, 3, 18 }, { -1260, -40, 0, 26 },
		},
		falls = { [4] = true },
	},
} :: { River }

-- still water: centre x, z, surface, radius
Shape.Ponds = {
	{ 330, 395, 41, 125 },
	{ 25, 262, 74, 48 },
	{ -205, 62, 147, 30 },
	{ -430, -170, 146, 26 },
	{ -720, -160, 36, 52 },
	{ 120, -720, 124, 58 },
	{ 170, 650, 33, 34 },
	{ 400, 790, 31, 28 },
}

-- falls for the build: top centre x, z, top y, foot y, facing x, z, width
Shape.Falls = {
	{ -40, 196, 144, 75, 0.62, 0.78, 22 },
	{ 190, 350, 58, 42, 0.95, 0.3, 24 },
	{ 640, 440, 30, 17, 1, 0.1, 26 },
	{ -600, -150, 143, 37, -1, -0.1, 20 },
}

local function segDist(px: number, pz: number, ax: number, az: number, bx: number, bz: number): (number, number)
	local dx, dz = bx - ax, bz - az
	local l2 = dx * dx + dz * dz
	local t = if l2 > 0 then math.clamp(((px - ax) * dx + (pz - az) * dz) / l2, 0, 1) else 0
	local qx, qz = ax + dx * t - px, az + dz * t - pz
	return math.sqrt(qx * qx + qz * qz), t
end

local function coast(x: number, z: number): number
	local ang = math.atan2(z, x)
	local c, s = math.cos(ang), math.sin(ang)
	local r = 1290 + fbm(c * 300, s * 300, 260, 1.3, 3) * 150 + fbm(c * 900, s * 900, 160, 2.7, 2) * 40
	-- the east harbour corner keeps its old line
	local east = math.exp(-(ang / 0.42) ^ 2)
	r = lerp(r, 1180, east)
	return r - math.sqrt(x * x + z * z)
end

-- returns ground height, water surface (or -inf) and info for materials
function Shape.sample(x: number, z: number): (number, number, { [string]: number })
	local inl = coast(x, z) + fbm(x, z, 120, 4.1, 3) * 30
	local info = { inl = inl, plateau = 0, bank = 1e9, river = 1e9, cliff = 0, path = 0 }

	-- rolling forest land with forested ridges to the north and west
	local h = 46 + fbm(x, z, 420, 5.2, 3) * 22 + fbm(x, z, 140, 6.3, 3) * 9
	local north = sm(-380, -980, z) * sm(1500, 600, math.abs(x - 50))
	h += north * (70 + ridged(x, z, 260, 7.7) * 120 + fbm(x, z, 90, 8.1, 2) * 18)
	local west = sm(-650, -1100, x) * (1 - north)
	h += west * (30 + ridged(x, z, 200, 9.4) * 60)

	-- glade basin east of the plateau: gentle and even for the town
	local gb = 1 - sm(260, 430, math.sqrt((x - 250) ^ 2 + ((z - 20) * 1.15) ^ 2))
	h = lerp(h, 88 + fbm(x, z, 160, 10.2, 2) * 7, gb)
	-- Fernhollow meadow in the south, low and open
	local fh = 1 - sm(220, 430, math.sqrt(((x - 260) * 0.8) ^ 2 + (z - 720) ^ 2))
	h = lerp(h, 44 + fbm(x, z, 120, 11.6, 2) * 6, fh)
	-- the lake's hollow, eased so the town slopes down to it
	local lk = 1 - sm(150, 330, math.sqrt((x - 330) ^ 2 + (z - 395) ^ 2))
	h = lerp(h, 50 + fbm(x, z, 90, 12.3, 2) * 4, lk * 0.85)
	-- Mossvale: a hollow in the northern hills
	local mv = 1 - sm(120, 300, math.sqrt((x - 110) ^ 2 + ((z + 720) * 1.3) ^ 2))
	h = lerp(h, 132 + fbm(x, z, 80, 13.9, 2) * 8, mv)

	-- the root plateau: cliffs to the south and west, terraces to the east
	local dx, dz = x - TREE_X, z - TREE_Z
	local d = math.sqrt(dx * dx + dz * dz)
	local ang = math.atan2(dz, dx)
	local rim = 300 + fbm(math.cos(ang) * 200, math.sin(ang) * 200, 150, 14.4, 3) * 55
	local eastness = sm(0.15, 0.75, (dx * 0.9 - dz * 0.6) / math.max(d, 1))
	local top = PLATEAU_Y + fbm(x, z, 120, 15.5, 2) * 4 + 10 * (1 - sm(40, 170, d))
	if d < rim + 260 then
		-- terraces: four broad steps with short steep risers
		local tt = math.clamp((d - rim) / 240, 0, 1)
		local q = tt * 4
		local stepped = (math.floor(q) + sm(0.72, 1, q - math.floor(q))) / 4
		local terr = lerp(top, h, stepped)
		-- cliff: three ledges over thirty studs
		local cc = math.clamp((d - rim + fbm(x, z, 30, 16.1, 2) * 10) / 34, 0, 1)
		local cq = cc * 3
		local cstep = (math.floor(cq) + sm(0.55, 1, cq - math.floor(cq))) / 3
		local cliffH = lerp(top, math.min(h, top - 40), cstep)
		local edge = lerp(cliffH, terr, eastness)
		local inside = 1 - sm(rim - 4, rim, d)
		h = lerp(edge, top, inside)
		info.plateau = inside
		info.cliff = (1 - eastness) * (if cc > 0 and cc < 1 then 1 else 0)
	end

	-- coast: beaches in the south and east, sea cliffs in the north and west
	local cliffy = sm(-0.2, 0.35, fbm(x, z, 400, 17.3, 2) + (-z - x) / 2400)
	if inl < 160 then
		local beach = lerp(-2, h, sm(0, 150, inl))
		local scarp = if inl < 0 then -6 + inl * 0.5 else lerp(h * 0.85, h, sm(0, 60, inl))
		h = lerp(beach, scarp, cliffy)
		if inl < 0 then
			h = math.min(h, lerp(-6, -60, sm(0, 260, -inl)))
		end
	end
	info.cliff = math.max(info.cliff, if inl > 0 and inl < 20 then cliffy else 0)

	-- rivers: carve beds and banks, set the water level
	local water = -math.huge
	if inl < 0 then
		water = 0
	end
	-- rivers meander: the query point is warped, except near the falls so they stay where the build puts them
	local calm = 1
	for _, f in Shape.Falls do
		calm = math.min(calm, sm(40, 110, math.sqrt((x - f[1]) ^ 2 + (z - f[2]) ^ 2)))
	end
	local rx = x + fbm(x, z, 110, 20.4, 2) * 34 * calm
	local rz = z + fbm(x, z, 110, 21.7, 2) * 34 * calm
	for _, river in Shape.Rivers do
		local pts = river.pts
		for i = 1, #pts - 1 do
			local a, b = pts[i], pts[i + 1]
			local dd, t = segDist(rx, rz, a[1], a[2], b[1], b[2])
			local half = lerp(a[4], b[4], t) + fbm(x, z, 40, 18.2, 2) * 2.5
			if dd < half + 26 then
				local surface = lerp(a[3], b[3], t)
				if river.falls[i] then
					-- the notch the fall pours through
					local lip = lerp(a[3], b[3], sm(0.15, 0.85, t))
					local bed = lip - 3
					if dd < half then
						h = math.min(h, bed)
					else
						h = math.min(h, lerp(bed + 2, h, sm(half, half + 14, dd)))
					end
				else
					local depth = 5 + half * 0.06
					local bed = surface - depth * (1 - (dd / math.max(half, 1)) ^ 2)
					if dd < half then
						h = math.min(h, bed)
						water = math.max(water, surface)
					else
						h = math.min(h, lerp(surface + 0.8, h, sm(half, half + 22, dd)))
					end
				end
				info.river = math.min(info.river, dd - half)
			end
		end
	end
	for _, p in Shape.Ponds do
		local rr = math.sqrt((x - p[1]) ^ 2 + (z - p[2]) ^ 2) + fbm(x, z, 50, 19.1 + p[1] * 0.01, 2) * p[4] * 0.18
		if rr < p[4] + 30 then
			if rr < p[4] then
				local depth = math.min(4 + p[4] * 0.12, 16)
				h = math.min(h, p[3] - depth * (1 - (rr / p[4]) ^ 1.6) - 1)
				water = math.max(water, p[3])
			else
				h = math.min(h, lerp(p[3] + 0.8, h, sm(p[4], p[4] + 30, rr)))
			end
			info.river = math.min(info.river, rr - p[4])
		end
	end
	info.bank = info.river
	return h, water, info
end

return Shape
