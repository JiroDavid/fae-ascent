--!strict
-- Studio-only terrain generator for the sea and the three homeland islands (layout: art/plan/world_map.py).
local IslandsBuild = {}

local CELL = 4
local CHUNK = 64
local BOTTOM = -48

local Terrain = workspace.Terrain
local M = Enum.Material

export type Island = {
	name: string,
	x: number,
	z: number,
	rx: number,
	rz: number,
	seed: number,
	dock: number,
}

IslandsBuild.Islands = {
	Elderwood = { name = "Elderwood", x = -4690, z = 0, rx = 1250, rz = 1100, seed = 11, dock = 0 },
	Forge = { name = "Forge", x = 2060, z = -3900, rx = 1150, rz = 1150, seed = 23, dock = math.atan2(1140, -160) },
	Moonmere = { name = "Moonmere", x = 2060, z = 3900, rx = 1200, rz = 1050, seed = 37, dock = math.atan2(-1040, -150) },
} :: { [string]: Island }

local function smooth(a: number, b: number, v: number): number
	local t = math.clamp((v - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

local function lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

local function fbm(x: number, z: number, scale: number, seed: number, octaves: number): number
	local sum, amp, freq = 0, 1, 1 / scale
	for i = 1, octaves do
		sum += math.noise(x * freq, z * freq, seed + i * 7.13) * amp
		amp *= 0.5
		freq *= 2.05
	end
	return sum
end

local function angleGap(a: number, b: number): number
	return math.abs(math.atan2(math.sin(a - b), math.cos(a - b)))
end

local function blob(dx: number, dz: number, cx: number, cz: number, r: number): number
	return 1 - smooth(r * 0.65, r * 1.35, math.sqrt((dx - cx) ^ 2 + (dz - cz) ^ 2))
end

local function segment(px: number, pz: number, pts: { { number } }): (number, number)
	local best, along, total, run = math.huge, 0, 0, 0
	for i = 1, #pts - 1 do
		total += math.sqrt((pts[i + 1][1] - pts[i][1]) ^ 2 + (pts[i + 1][2] - pts[i][2]) ^ 2)
	end
	for i = 1, #pts - 1 do
		local ax, az, bx, bz = pts[i][1], pts[i][2], pts[i + 1][1], pts[i + 1][2]
		local vx, vz = bx - ax, bz - az
		local len = math.sqrt(vx * vx + vz * vz)
		local t = math.clamp(((px - ax) * vx + (pz - az) * vz) / (len * len), 0, 1)
		local d = math.sqrt((px - ax - vx * t) ^ 2 + (pz - az - vz * t) ^ 2)
		if d < best then
			best, along = d, (run + len * t) / total
		end
		run += len
	end
	return best, along
end

-- Returns the coast distance in studs (positive inland), the beach weight and the polar angle.
local function coast(isle: Island, dx: number, dz: number): (number, number, number)
	local a = math.atan2(dz / isle.rz, dx / isle.rx)
	local cx, cz = math.cos(a), math.sin(a)
	local wobble = fbm(cx * 100, cz * 100, 62, isle.seed, 4) * 0.2
	local bay = math.exp(-(angleGap(a, isle.dock) / 0.16) ^ 2)
	local radius = 1 + wobble - bay * 0.09
	local norm = math.sqrt((dx / isle.rx) ^ 2 + (dz / isle.rz) ^ 2)
	local inland = (radius - norm) * math.min(isle.rx, isle.rz) + fbm(dx, dz, 140, isle.seed + 3, 3) * 34
	local beach = math.max(smooth(-0.05, 0.3, math.noise(cx * 2.3, cz * 2.3, isle.seed * 1.7)), 1 - smooth(0.2, 0.55, angleGap(a, isle.dock)))
	return inland, beach, a
end

-- Shore shape shared by every island: a shallow shelf, then either a beach ramp or a rock cliff up to the plateau.
local function shore(inland: number, beach: number, top: number, dx: number, dz: number, seed: number): number
	if inland < 0 then
		return math.max(-40, -3 + inland * lerp(0.28, 0.1, beach))
	end
	local ramp = lerp(-3, top, smooth(0, 340, inland) ^ 1.25)
	if inland < 60 then
		ramp = lerp(-3, ramp + 5, smooth(0, 60, inland))
	end
	local ledge = fbm(dx, dz, 46, seed + 9, 3)
	local cliff = lerp(-3, top + 14, smooth(4 + ledge * 22, 62 + ledge * 36, inland))
	cliff += math.abs(fbm(dx, dz, 22, seed + 5, 2)) * 14 * (1 - smooth(20, 110, inland))
	return lerp(cliff, ramp, beach)
end

type Sample = (dx: number, dz: number) -> (number, Enum.Material, Enum.Material, number?)

local function elderwood(isle: Island): Sample
	local river = { { -150, 80 }, { 40, 330 }, { 330, 520 }, { 520, 820 }, { 640, 1200 } }
	local paths = {
		{ { 1180, 0 }, { 800, -60 }, { 420, -180 } },
		{ { 420, -180 }, { 300, 180 }, { -100, 520 } },
		{ { 420, -180 }, { 120, -200 }, { -150, -120 } },
		{ { -150, -120 }, { -480, 40 }, { -650, 150 } },
		{ { -150, -120 }, { -420, -330 }, { -620, -480 } },
	}
	return function(dx, dz)
		local inland, beach = coast(isle, dx, dz)
		local top = 46 + fbm(dx, dz, 420, isle.seed, 4) * 22
		top = lerp(top, 118 + fbm(dx, dz, 160, 4, 3) * 26, smooth(120, -560, dx + fbm(dx, dz, 200, 8, 2) * 120))
		top = lerp(top, 62, blob(dx, dz, 420, -180, 220))
		top = lerp(top, 58, blob(dx, dz, 300, 180, 170))
		top = lerp(top, 40 + fbm(dx, dz, 110, 6, 2) * 7, blob(dx, dz, -100, 520, 270))
		top += blob(dx, dz, -150, -120, 250) * 46
		top = lerp(top, 62, blob(dx, dz, -620, -480, 190))
		local h = shore(inland, beach, top, dx, dz, isle.seed)

		local surface, under = M.Grass, M.Rock
		if math.noise(dx / 130, dz / 130, 3.3) > 0.08 then
			surface = M.LeafyGrass
		end
		local pathDist = math.huge
		for _, p in paths do
			pathDist = math.min(pathDist, (segment(dx, dz, p)))
		end
		if pathDist < 11 + math.noise(dx / 37, dz / 37, 1) * 6 and inland > 30 then
			surface = M.Ground
		end
		local water: number? = nil
		local rd, along = segment(dx, dz, river)
		local width = 12 + along * 16
		if rd < width * 2.6 and inland > 0 then
			local bed = h - 12
			local bank = smooth(width * 0.7, width * 2.6, rd)
			local level = h - 6
			h = lerp(bed, h, bank)
			if rd < width then
				surface, under, water = M.Rock, M.Rock, level
			end
		end
		local pool = math.sqrt((dx + 150) ^ 2 + (dz - 90) ^ 2)
		if pool < 70 then
			h -= (1 - smooth(30, 70, pool)) * 16
			surface, water = M.Rock, 112
		end
		if inland < 70 and (beach > 0.5 or inland < 0) then
			surface, under = M.Sand, M.Sand
		end
		return h, surface, under, water
	end
end

local function forge(isle: Island): Sample
	local flows = {
		{ { 100, -250 }, { 330, -120 }, { 550, 60 }, { 620, 330 }, { 900, 480 }, { 1250, 640 } },
		{ { 100, -250 }, { -80, -470 }, { -40, -760 }, { -220, -1250 } },
		{ { 100, -250 }, { -220, -190 }, { -420, -330 }, { -820, -300 }, { -1250, -430 } },
	}
	return function(dx, dz)
		local inland, beach = coast(isle, dx, dz)
		beach = math.min(beach, 1 - smooth(0.35, 0.8, angleGap(math.atan2(dz, dx), isle.dock)))
		local top = 52 + fbm(dx, dz, 300, isle.seed, 4) * 30
		top += math.abs(fbm(dx, dz, 190, 2, 4)) * 70 * smooth(420, 800, math.sqrt(dx * dx + (dz - 300) ^ 2))
		local vx, vz = dx - 100, dz + 250
		local vd = math.sqrt(vx * vx + vz * vz) * (1 + fbm(dx, dz, 260, 31, 3) * 0.22)
		local ridge = math.abs(math.noise(math.atan2(vz, vx) * 5, vd / 420, 5.5))
		local cone = 640 * (1 - smooth(0, 640, vd)) ^ 1.45
		cone += ridge * 80 * smooth(80, 220, vd) * (1 - smooth(380, 620, vd))
		if vd < 150 then
			cone = math.min(cone, lerp(350, cone, smooth(70, 150, vd)))
		end
		top += cone
		top = lerp(top, 58, blob(dx, dz, -250, 420, 240))
		top = lerp(top, 58, blob(dx, dz, 150, 480, 180))
		top = lerp(top, 40, blob(dx, dz, -600, -50, 250))
		local h = shore(inland, beach, top, dx, dz, isle.seed)

		local surface, under = M.Basalt, M.Basalt
		local patch = fbm(dx, dz, 170, 12, 3)
		if patch > 0.16 then --forge
			surface = M.Cobblestone
		elseif patch < -0.2 then
			surface = M.Asphalt
		end
		for i, flow in flows do
			local d, along = segment(dx + fbm(dx, dz, 90, i, 2) * 40, dz + fbm(dx, dz, 90, i + 4, 2) * 40, flow)
			local width = 9 + along * 26
			if d < width * 2 and inland > 0 then
				h -= (1 - smooth(width * 0.4, width * 2, d)) * 13
				if d < width then
					surface, under = M.CrackedLava, M.CrackedLava
				end
			end
		end
		if vd < 100 then
			surface, under = M.CrackedLava, M.Basalt
		end
		if inland < 60 and (beach > 0.5 or inland < 0) then
			surface, under = M.Asphalt, M.Basalt
		end
		return h, surface, under, nil
	end
end

local function moonmere(isle: Island): Sample
	return function(dx, dz)
		local inland, beach = coast(isle, dx, dz)
		local top = 34 + fbm(dx, dz, 330, isle.seed, 4) * 24
		local ld = math.sqrt(dx * dx + dz * dz) * (1 + fbm(dx, dz, 210, 41, 3) * 0.3)
		top += math.max(0, fbm(dx, dz, 240, 44, 4)) * 190 * smooth(520, 820, ld) * smooth(300, 650, math.sqrt((dx + 330) ^ 2 + (dz + 760) ^ 2))
		top = lerp(top, 30, blob(dx, dz, -480, -380, 230))
		top = lerp(top, 36, blob(dx, dz, -180, -520, 170))
		local marsh = blob(dx, dz, -620, 250, 270)
		top = lerp(top, 17 + math.noise(dx / 46, dz / 46, 7) * 14, marsh)
		local ruins = blob(dx, dz, 520, 260, 300)
		top = lerp(top, 44 + math.floor(fbm(dx, dz, 120, 52, 2) * 5) * 9, ruins)
		top += blob(dx, dz, 450, -430, 230) * 90
		local h = shore(inland, beach, top, dx, dz, isle.seed)

		local surface, under = M.Grass, M.Slate
		if math.noise(dx / 150, dz / 150, 9.1) > 0.12 then
			surface = M.LeafyGrass
		end
		if h > 90 or ruins > 0.5 then
			surface = M.Slate
		end
		local water: number? = nil
		if marsh > 0.35 then
			surface, water = M.Mud, 18
		end
		if ld < 400 then
			local t = smooth(250, 400, ld)
			h = lerp(-22, h, t)
			water = 22
			surface = if ld > 320 then M.Limestone else M.Slate
		end
		local isl = math.sqrt(dx * dx + dz * dz)
		if isl < 80 then
			h = lerp(34, h, smooth(40, 80, isl))
			surface = M.Limestone
		end
		if inland < 70 and (beach > 0.5 or inland < 0) then
			surface, under = M.Limestone, M.Limestone
		end
		return h, surface, under, water
	end
end

local function column(h: number, surface: Enum.Material, under: Enum.Material, level: number, mats: any, occs: any, ix: number, iz: number, ny: number)
	for iy = 1, ny do
		local low = BOTTOM + (iy - 1) * CELL
		local occ = math.clamp((h - low) / CELL, 0, 1)
		local mat = M.Air
		if occ > 0.02 then
			mat = if h - low > 14 then under else surface
		elseif low < level then
			mat, occ = M.Water, math.clamp((level - low) / CELL, 0, 1)
		else
			occ = 0
		end
		mats[ix][iy][iz] = mat
		occs[ix][iy][iz] = occ
	end
end

local function snap(v: number): number
	return math.floor(v / CELL) * CELL
end

function IslandsBuild.island(name: string): string
	local isle = IslandsBuild.Islands[name]
	local make = ({ Elderwood = elderwood, Forge = forge, Moonmere = moonmere } :: { [string]: (Island) -> Sample })[name]
	local sample = make(isle)
	local x0, z0 = snap(isle.x - isle.rx * 1.36), snap(isle.z - isle.rz * 1.36)
	local x1, z1 = snap(isle.x + isle.rx * 1.36), snap(isle.z + isle.rz * 1.36)
	local size = CHUNK * CELL
	local written, peak = 0, 0

	for cx = x0, x1 - 1, size do
		for cz = z0, z1 - 1, size do
			local data = table.create(CHUNK)
			local high = 24
			for ix = 1, CHUNK do
				data[ix] = table.create(CHUNK)
				for iz = 1, CHUNK do
					local wx, wz = cx + (ix - 0.5) * CELL, cz + (iz - 0.5) * CELL
					local h, surface, under, water = sample(wx - isle.x, wz - isle.z)
					data[ix][iz] = { h, surface, under, water or 0 }
					high = math.max(high, h, water or 0)
				end
			end
			peak = math.max(peak, high)
			local ny = math.ceil((high - BOTTOM) / CELL) + 2
			local mats, occs = table.create(CHUNK), table.create(CHUNK)
			for ix = 1, CHUNK do
				mats[ix], occs[ix] = table.create(ny), table.create(ny)
				for iy = 1, ny do
					mats[ix][iy], occs[ix][iy] = table.create(CHUNK, M.Air), table.create(CHUNK, 0)
				end
				for iz = 1, CHUNK do
					local c = data[ix][iz]
					column(c[1], c[2], c[3], c[4], mats, occs, ix, iz, ny)
				end
			end
			local region = Region3.new(Vector3.new(cx, BOTTOM, cz), Vector3.new(cx + size, BOTTOM + ny * CELL, cz + size))
			Terrain:WriteVoxels(region, CELL, mats, occs)
			written += 1
			task.wait()
		end
	end
	return `{name}: {written} chunks, peak {math.floor(peak)}`
end

function IslandsBuild.sea()
	local size = 1024
	for x = -7168, 5120 - size, size do
		for z = -6144, 6144 - size, size do
			Terrain:FillBlock(CFrame.new(x + size / 2, BOTTOM / 2, z + size / 2), Vector3.new(size, -BOTTOM, size), M.Water)
			task.wait()
		end
	end
end

function IslandsBuild.colours()
	local set = {
		[M.Grass] = Color3.fromRGB(56, 110, 88),
		[M.LeafyGrass] = Color3.fromRGB(52, 124, 100),
		[M.Ground] = Color3.fromRGB(126, 98, 70),
		[M.Sand] = Color3.fromRGB(226, 204, 156),
		[M.Rock] = Color3.fromRGB(104, 106, 98),
		[M.Basalt] = Color3.fromRGB(44, 36, 38),
		[M.Slate] = Color3.fromRGB(74, 70, 96),
		[M.Asphalt] = Color3.fromRGB(30, 27, 30),
		[M.CrackedLava] = Color3.fromRGB(255, 98, 24),
		[M.Limestone] = Color3.fromRGB(188, 194, 220),
		[M.Mud] = Color3.fromRGB(46, 58, 82),
		[M.Cobblestone] = Color3.fromRGB(88, 54, 46),
	}
	for material, colour in set do
		Terrain:SetMaterialColor(material, colour)
	end
end

return IslandsBuild
