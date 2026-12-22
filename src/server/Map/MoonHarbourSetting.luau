--!strict
-- The lantern harbour set into Moonmere's south-west shore as a cove cut into the mountain foot, fed by a
-- mountain river. Run from Studio, not at game start: require(MoonHarbourSetting).build()
local ServerStorage = game:GetService("ServerStorage")

local VibeBuild = require(script.Parent.VibeBuild) :: any
local MoonVibeBuild = require(script.Parent.MoonVibeBuild) :: any

local MoonHarbourSetting = {}

local ORIGIN = Vector3.new(1878, 0, 5006)
local YAW = -0.6435
local FRAME = CFrame.new(ORIGIN) * CFrame.Angles(0, YAW, 0)
MoonHarbourSetting.Origin = ORIGIN
MoonHarbourSetting.Frame = FRAME

local function backupFolder(): Instance
	local backup = ServerStorage:FindFirstChild("HomelandOld")
	if not backup then
		backup = Instance.new("Folder")
		backup.Name = "HomelandOld"
		backup.Parent = ServerStorage
	end
	return backup :: Instance
end

-- the dockside showcase built at ORIGIN, then turned so its mouth faces the lake
function MoonHarbourSetting.harbour(): Folder
	local backup = backupFolder()
	local current = workspace:FindFirstChild("MoonHarbour")
	if current then
		if current:GetAttribute("Setting") or backup:FindFirstChild("MoonHarbourV1") then
			current:Destroy()
		else
			current.Name = "MoonHarbourV1"
			current.Parent = backup
		end
	end
	local result = VibeBuild.build({ origin = ORIGIN, name = "MoonHarbour", onLake = true, noPeaks = true })
	local root: Folder = result.root
	local flat = CFrame.new(ORIGIN):Inverse()
	local moved = 0
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			d.CFrame = FRAME * (flat * d.CFrame)
			moved += 1
			if moved % 2000 == 0 then
				task.wait()
			end
		end
	end
	for _, m in root:GetDescendants() do
		if m:IsA("Model") then
			m.WorldPivot = (m:GetBoundingBox())
		end
	end
	local pick = Random.new(2026)
	for _, group in root:GetChildren() do
		for _, m in group:GetChildren() do
			MoonVibeBuild.tint(m, MoonVibeBuild.Roofs[pick:NextInteger(1, #MoonVibeBuild.Roofs)])
		end
	end
	root:SetAttribute("Setting", true)
	return root
end

-- ---------------------------------------------------------------- terrain
-- Everything below works on a 4-stud grid in the harbour's own frame: x across the cove (+x is the stair side,
-- toward the town), z from the mouth (-z, the lake) back into the mountain.

local G = 4
local X0, X1, Z0, Z1 = -264, 264, -176, 388
local NX, NZ = (X1 - X0) // G + 1, (Z1 - Z0) // G + 1
local NONE = -1e9
local SEA = 0

local function idx(ix: number, iz: number): number
	return ix * NZ + iz + 1
end

local function cellOf(x: number, z: number): (number, number)
	return math.floor((x - X0) / G + 0.5), math.floor((z - Z0) / G + 0.5)
end

local function fbm(x: number, z: number, seed: number): number
	return math.noise(x / 37, z / 41, seed) * 0.6 + math.noise(x / 13, z / 15, seed + 3.1) * 0.3 + math.noise(x / 5.3, z / 6.1, seed + 7.7) * 0.1
end

-- distance from p to segment ab, and how far along it (0..1)
local function segment(px: number, pz: number, ax: number, az: number, bx: number, bz: number): (number, number)
	local dx, dz = bx - ax, bz - az
	local len2 = dx * dx + dz * dz
	local t = if len2 > 0 then math.clamp(((px - ax) * dx + (pz - az) * dz) / len2, 0, 1) else 0
	local qx, qz = ax + dx * t - px, az + dz * t - pz
	return math.sqrt(qx * qx + qz * qz), t
end

-- the trail from the stair top over the stair cliff and down its landward shoulder to the meadow: x, z, height
local PATH = {
	{ 27, -75, 42.8 }, { 42, -71, 46 }, { 58, -58, 53 }, { 76, -46, 59 }, { 98, -40, 57 }, { 114, -28, 49 },
	{ 122, -4, 38 }, { 126, 24, 24 }, { 130, 52, 12.5 }, { 150, 76, 10.5 },
}
local PATH_HALF = 6

-- river pools from the high tarn down to the far tower's ledge: x, z, radius x, radius z, water level
local POOLS = {
	{ 46, 334, 22, 15, 208 },
	{ 34, 298, 12, 9, 160 },
	{ 22, 268, 11, 8, 104 },
	{ 6, 242, 9, 7, 52 },
	-- brook pools on the terraces behind the back cliffs, feeding falls 1, 2 and 3
	{ 24, 204, 8, 6, 84 },
	{ -70, 206, 12, 6, 64 },
	{ -74, 252, 8, 6, 120 },
}
-- which pool spills into which: from, to
local SPILLS = { { 1, 2 }, { 2, 3 }, { 3, 4 }, { 3, 5 }, { 7, 6 } }
MoonHarbourSetting.Pools = POOLS
MoonHarbourSetting.Spills = SPILLS
MoonHarbourSetting.Path = PATH

-- fractions along a spill where it leaves pool a and reaches pool b
local function lipAt(from: number, to: number): (number, number)
	local a, b = POOLS[from], POOLS[to]
	local dx, dz = b[1] - a[1], b[2] - a[2]
	local len = math.sqrt(dx * dx + dz * dz)
	local ux, uz = dx / len, dz / len
	local ra = 1 / math.sqrt((ux / a[3]) ^ 2 + (uz / a[4]) ^ 2)
	local rb = 1 / math.sqrt((ux / b[3]) ^ 2 + (uz / b[4]) ^ 2)
	return ra / len, 1 - rb / len
end
MoonHarbourSetting.lipAt = lipAt

local function pathAt(x: number, z: number): (number, number)
	local best, h = math.huge, 0
	for i = 1, #PATH - 1 do
		local a, b = PATH[i], PATH[i + 1]
		local d, t = segment(x, z, a[1], a[2], b[1], b[2])
		if d < best then
			best, h = d, a[3] + (b[3] - a[3]) * t
		end
	end
	return best, h
end

local function poolAt(x: number, z: number): (number, number)
	-- returns the pool index and its normalised radius (<1 inside)
	for i, p in POOLS do
		local u, v = (x - p[1]) / p[3], (z - p[2]) / p[4]
		local wobble = 1 + fbm(x, z, i * 3.7) * 0.25
		local r = math.sqrt(u * u + v * v) / wobble
		if r < 1 then
			return i, r
		end
	end
	return 0, 2
end

local function sampleWorld(): ({ number }, { boolean })
	local land, wet = table.create(NX * NZ, 0), table.create(NX * NZ, false)
	local solid = RaycastParams.new()
	solid.FilterType = Enum.RaycastFilterType.Include
	solid.FilterDescendantsInstances = { workspace.Terrain }
	solid.IgnoreWater = true
	local any = RaycastParams.new()
	any.FilterType = Enum.RaycastFilterType.Include
	any.FilterDescendantsInstances = { workspace.Terrain }
	for ix = 0, NX - 1 do
		for iz = 0, NZ - 1 do
			local p = FRAME:PointToWorldSpace(Vector3.new(X0 + ix * G, 0, Z0 + iz * G))
			local hit = workspace:Raycast(Vector3.new(p.X, 700, p.Z), Vector3.new(0, -760, 0), solid)
			local top = workspace:Raycast(Vector3.new(p.X, 700, p.Z), Vector3.new(0, -760, 0), any)
			local i = idx(ix, iz)
			land[i] = if hit then hit.Position.Y else -20
			wet[i] = top ~= nil and top.Material == Enum.Material.Water
		end
		if ix % 8 == 0 then
			task.wait()
		end
	end
	return land, wet
end

local function rasterise(root: Instance): ({ number }, { number })
	local rock, clear = table.create(NX * NZ, NONE), table.create(NX * NZ, -NONE)
	for _, d in root:GetDescendants() do
		if not d:IsA("BasePart") then
			continue
		end
		local group = d:FindFirstAncestorWhichIsA("Folder")
		local gname = if group then group.Name else ""
		if gname == "Water" or gname == "Greenery" or gname == "Trees" then
			continue
		end
		local model = d.Parent :: Instance
		if model.Name == "Ship" or model.Name == "Skiff" or d.Name == "Lamp" or d.Name == "Chimney" then
			continue
		end
		local isRock = gname == "Cliffs" and (d.Name == "Rock" or d.Name == "RockDark" or d.Name == "RockLight")
		if gname == "Cliffs" and not isRock then
			continue
		end
		if not isRock and d.Transparency >= 1 and d.Name ~= "Collider" then
			continue
		end
		local cf = FRAME:ToObjectSpace(d.CFrame)
		local half = d.Size / 2
		local ext = (cf.RightVector * half.X):Abs() + (cf.UpVector * half.Y):Abs() + (cf.LookVector * half.Z):Abs()
		local shrink = if isRock then 0.72 else 0.92
		local x0, z0 = cellOf(cf.X - ext.X * shrink, cf.Z - ext.Z * shrink)
		local x1, z1 = cellOf(cf.X + ext.X * shrink, cf.Z + ext.Z * shrink)
		local top, bottom = cf.Y + ext.Y, cf.Y - ext.Y
		for ix = math.max(x0, 0), math.min(x1, NX - 1) do
			for iz = math.max(z0, 0), math.min(z1, NZ - 1) do
				local i = idx(ix, iz)
				if isRock then
					if top > 3 then
						rock[i] = math.max(rock[i], top)
					end
				else
					clear[i] = math.min(clear[i], bottom)
				end
			end
		end
	end
	return rock, clear
end

-- 8-neighbour chamfer sweep; grow(cur, from, dist, i) returns the improved value or nil
local function sweep(field: { number }, step: (number, number, number) -> number?)
	local d1, d2 = G, G * math.sqrt(2)
	local fwd = { { -1, 0, d1 }, { 0, -1, d1 }, { -1, -1, d2 }, { -1, 1, d2 } }
	local back = { { 1, 0, d1 }, { 0, 1, d1 }, { 1, 1, d2 }, { 1, -1, d2 } }
	for pass = 1, 2 do
		local list = if pass == 1 then fwd else back
		local ixs, ixe, dir = if pass == 1 then 0 else NX - 1, if pass == 1 then NX - 1 else 0, if pass == 1 then 1 else -1
		for ix = ixs, ixe, dir do
			for iz = (if pass == 1 then 0 else NZ - 1), (if pass == 1 then NZ - 1 else 0), dir do
				local i = idx(ix, iz)
				for _, o in list do
					local jx, jz = ix + o[1], iz + o[2]
					if jx >= 0 and jx < NX and jz >= 0 and jz < NZ then
						local v = step(field[idx(jx, jz)], o[3], i)
						if v then
							field[i] = v
						end
					end
				end
			end
		end
	end
end

local function inBasinDomain(x: number, z: number): boolean
	if z >= -104 and z <= 146 and x >= -62 and x <= 40 then
		return true
	end
	return z > 140 and z <= 232 and x >= -40 and x <= 10
end

-- land added between the islet, the right cliffs and the old west shore
local function zoneHeight(x: number, z: number): number
	local h = NONE
	-- the low point joining the islet and the right cliffs to the west shore
	local d = math.huge
	for _, seg in { { -150, 10, -110, -50 }, { -110, -50, -78, -84 }, { -110, -50, -100, 0 } } do
		d = math.min(d, (segment(x, z, seg[1], seg[2], seg[3], seg[4])))
	end
	local reach = 34 + fbm(x, z, 12) * 10
	if d < reach then
		h = math.max(h, 5 + fbm(x, z, 13) * 2.5 - (d / reach) ^ 2 * 9)
	end
	return h
end

local function smoothstep(a: number, b: number, t: number): number
	local k = math.clamp((t - a) / (b - a), 0, 1)
	return k * k * (3 - 2 * k)
end

-- how much of the new shape applies here; 0 keeps the world as it was
local function weight(x: number, z: number): number
	local side = 1 - smoothstep(186, 232, math.abs(x + (if x > 0 then -8 else 0)))
	local front = smoothstep(-172, -140, z)
	local back = 1 - smoothstep(352, 384, z)
	return side * front * back
end

export type Fields = {
	T: { number },
	E: { number },
	W: { boolean },
	mat: { Enum.Material },
	water: { number },
	keep: { boolean },
	built: { number },
	slope: { number },
}

function MoonHarbourSetting.shape(root: Instance): Fields
	local E, wet = sampleWorld()
	local rock, clear = rasterise(root)
	local n = NX * NZ
	local X, Z = table.create(n, 0), table.create(n, 0)
	for ix = 0, NX - 1 do
		for iz = 0, NZ - 1 do
			local i = idx(ix, iz)
			X[i], Z[i] = X0 + ix * G, Z0 + iz * G
		end
	end

	-- the basin: flood from the cove through cells that are not rock and not new land
	local W = table.create(n, false)
	local queue = {}
	for _, seed in { { 0, 40 }, { -14, 216 }, { -10, -60 } } do
		local sx, sz = cellOf(seed[1], seed[2])
		table.insert(queue, idx(sx, sz))
	end
	local head = 1
	while head <= #queue do
		local i = queue[head]
		head += 1
		if W[i] then
			continue
		end
		local x, z = X[i], Z[i]
		if rock[i] > NONE or not inBasinDomain(x, z) or zoneHeight(x, z) > 0 then
			continue
		end
		W[i] = true
		local ix, iz = (i - 1) // NZ, (i - 1) % NZ
		for _, o in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
			local jx, jz = ix + o[1], iz + o[2]
			if jx >= 0 and jx < NX and jz >= 0 and jz < NZ and not W[idx(jx, jz)] then
				table.insert(queue, idx(jx, jz))
			end
		end
	end

	-- distance to the basin, for beaches
	local dW = table.create(n, math.huge)
	for i = 1, n do
		if W[i] then
			dW[i] = 0
		end
	end
	for _ = 1, 2 do
		sweep(dW, function(from, dist, i)
			local v = from + dist
			if v < dW[i] then
				return v
			end
			return nil
		end)
	end

	-- shoulders: land leaning on every cliff from the landward side; faces over the lake stay sea cliffs
	local S = table.create(n, NONE)
	for i = 1, n do
		if rock[i] > NONE then
			S[i] = rock[i] - 4 + fbm(X[i], Z[i], 21) * 3
		end
	end
	sweep(S, function(from, dist, i)
		if W[i] or rock[i] > NONE or wet[i] then
			return nil
		end
		local k = 0.55 * (1 + fbm(X[i], Z[i], 22) * 0.35)
		local v = from - k * dist
		if v > S[i] then
			return v
		end
		return nil
	end)

	-- clearance under and around everything built
	-- foundations sink into the rock, so a part's foot counts from the nearest rock top
	local C = table.create(n, -NONE)
	for ix = 0, NX - 1 do
		for iz = 0, NZ - 1 do
			local i = idx(ix, iz)
			if clear[i] < -NONE then
				local floor = -2
				for ox = -3, 3 do
					for oz = -3, 3 do
						local jx, jz = ix + ox, iz + oz
						if jx >= 0 and jx < NX and jz >= 0 and jz < NZ then
							floor = math.max(floor, rock[idx(jx, jz)] - 5)
						end
					end
				end
				C[i] = math.max(clear[i], floor) - 0.5
			end
		end
	end
	sweep(C, function(from, dist, i)
		local v = from + 1.6 * dist
		if v < C[i] then
			return v
		end
		return nil
	end)

	-- distance to anything built, rock included, for the dressing
	local built = table.create(n, math.huge)
	for i = 1, n do
		if clear[i] < -NONE or rock[i] > NONE then
			built[i] = 0
		end
	end
	for _ = 1, 2 do
		sweep(built, function(from, dist, i)
			local v = from + dist
			if v < built[i] then
				return v
			end
			return nil
		end)
	end

	-- inside a cliff the fill stays well behind any face that looks over water, so the rock pieces are the face
	local dWet = table.create(n, math.huge)
	for i = 1, n do
		if W[i] or (rock[i] == NONE and wet[i] and zoneHeight(X[i], Z[i]) <= 0) then
			dWet[i] = 0
		end
	end
	for _ = 1, 2 do
		sweep(dWet, function(from, dist, i)
			local v = from + dist
			if v < dWet[i] then
				return v
			end
			return nil
		end)
	end

	local T = table.create(n, 0)
	local mat = table.create(n, Enum.Material.Grass)
	local slopes = table.create(n, 0)
	local water = table.create(n, NONE)
	local keep = table.create(n, false)
	for i = 1, n do
		local x, z = X[i], Z[i]
		local t: number
		if W[i] then
			t = 0
		elseif rock[i] > NONE then
			t = math.min(rock[i] - 5, C[i], -20 + 1.5 * dWet[i])
		else
			local base = math.max(E[i], S[i], zoneHeight(x, z))
			if dW[i] < 44 then
				base = math.min(base, -2.5 + 0.8 * dW[i] + fbm(x, z, 32) * 2)
			end
			if dWet[i] < 60 and zoneHeight(x, z) <= 0 then
				base = math.min(base, 3 + 1.4 * dWet[i] + fbm(x, z, 34) * 4)
			end
			t = math.min(base, C[i])
		end
		T[i] = t
	end

	-- the basin floor deepens away from its edges
	local fromEdge = table.create(n, math.huge)
	for i = 1, n do
		if not W[i] then
			fromEdge[i] = 0
		end
	end
	sweep(fromEdge, function(from, dist, i)
		local v = from + dist
		if v < fromEdge[i] then
			return v
		end
		return nil
	end)
	for i = 1, n do
		if W[i] then
			T[i] = -2.5 - 11 * math.clamp(fromEdge[i] / 26, 0, 1) + fbm(X[i], Z[i], 33) * 2
		end
	end

	-- light smoothing of new land so the cone shapes of the shoulders soften
	for _ = 1, 2 do
		local copy = table.clone(T)
		for ix = 1, NX - 2 do
			for iz = 1, NZ - 2 do
				local i = idx(ix, iz)
				if not W[i] and rock[i] == NONE then
					local sum = 0
					for ox = -1, 1 do
						for oz = -1, 1 do
							sum += copy[idx(ix + ox, iz + oz)]
						end
					end
					T[i] = math.min(sum / 9, C[i])
				end
			end
		end
	end

	-- river: ravine slots between pools, then the pools themselves
	local onRiver = table.create(n, false)
	for i = 1, n do
		local x, z = X[i], Z[i]
		local cut = math.huge
		for _, sp in SPILLS do
			local a, b = POOLS[sp[1]], POOLS[sp[2]]
			local d, t = segment(x, z, a[1], a[2], b[1], b[2])
			local width = math.min(a[3], b[3]) * 0.55
			-- the slot holds the upper level to the pool's lip, then falls steeply to the lower pool
			local ta, tb = lipAt(sp[1], sp[2])
			local k = math.clamp((t - ta) / math.max(tb - ta, 0.01), 0, 1)
			local bed = a[5] + 0.3 + (b[5] + 1 - a[5] - 0.3) * math.sqrt(k)
			local wall = bed + math.max(0, d - width) * 1.15 + fbm(x, z, 41) * 3
			cut = math.min(cut, wall)
		end
		if cut < T[i] then
			T[i] = cut
			onRiver[i] = true
		end
		local p, r = poolAt(x, z)
		if p > 0 then
			local pool = POOLS[p]
			T[i] = pool[5] - 2.5 - (1 - r) * 4
			water[i] = pool[5]
			onRiver[i] = true
		end
	end
	-- every pool needs a rim at least at its water level, or the water shows as a wall
	for i = 1, n do
		if water[i] == NONE then
			local x, z = X[i], Z[i]
			for k, pool in POOLS do
				local u, v = (x - pool[1]) / pool[3], (z - pool[2]) / pool[4]
				local r = math.sqrt(u * u + v * v) / (1 + fbm(x, z, k * 3.7) * 0.25)
				if r < 1.6 then
					T[i] = math.max(T[i], pool[5] + 0.6 + math.max(0, r - 1.2) * 3)
				end
			end
		end
	end

	-- the walk and the open mouth
	local onPath = table.create(n, 0)
	for i = 1, n do
		local x, z = X[i], Z[i]
		local d, h = pathAt(x, z)
		if d < PATH_HALF + 4 then
			local k = 1 - smoothstep(PATH_HALF - 1, PATH_HALF + 4, d)
			T[i] = T[i] + (h - 0.4 - T[i]) * k
			onPath[i] = k
		end
		if z < -98 then
			local half = 24 + (-98 - z) * 0.8
			if math.abs(x + 17) < half and onPath[i] < 0.5 then
				T[i] = math.min(T[i], -7 + fbm(x, z, 51) * 1.5)
			end
		end
	end

	-- blend into the untouched world and pick materials
	for ix = 0, NX - 1 do
		for iz = 0, NZ - 1 do
			local i = idx(ix, iz)
			local x, z = X[i], Z[i]
			local w = weight(x, z)
			local t = E[i] + (T[i] - E[i]) * w
			T[i] = t
			if water[i] == NONE and t < SEA - 0.5 and (W[i] or wet[i] or t < E[i] - 0.5) then
				water[i] = SEA
			end
			if w < 0.02 or (math.abs(t - E[i]) < 0.8 and not W[i] and not onRiver[i] and onPath[i] < 0.3 and wet[i] == (water[i] ~= NONE)) then
				keep[i] = true
			end
		end
	end
	for ix = 0, NX - 1 do
		for iz = 0, NZ - 1 do
			local i = idx(ix, iz)
			local x, z = X[i], Z[i]
			local gx = T[idx(math.min(ix + 1, NX - 1), iz)] - T[idx(math.max(ix - 1, 0), iz)]
			local gz = T[idx(ix, math.min(iz + 1, NZ - 1))] - T[idx(ix, math.max(iz - 1, 0))]
			local slope = math.sqrt(gx * gx + gz * gz) / (2 * G)
			slopes[i] = slope
			local noise = fbm(x, z, 61)
			local t = T[i]
			local m: Enum.Material
			if water[i] ~= NONE and t < water[i] then
				local depth = water[i] - t
				m = if onRiver[i] then (if noise > 0 then Enum.Material.Slate else Enum.Material.Rock)
					elseif depth < 4 then (if noise > 0.15 then Enum.Material.Mud else Enum.Material.Sand)
					elseif depth < 9 then (if noise > 0 then Enum.Material.Slate else Enum.Material.Mud)
					else Enum.Material.Basalt
			elseif onPath[i] > 0.7 and slope < 0.75 then
				m = Enum.Material.Cobblestone
			elseif rock[i] > NONE then
				m = Enum.Material.Rock
			elseif onRiver[i] or slope > 1.45 + fbm(x, z, 62) * 0.5 then
				m = if noise > 0.25 then Enum.Material.Slate elseif noise < -0.3 then Enum.Material.Basalt else Enum.Material.Rock
			elseif t < 2.2 and math.min(dW[i], dWet[i]) < 7 then
				m = if slope > 0.5 or noise < -0.35 then Enum.Material.Slate elseif noise > 0.4 then Enum.Material.Sand else Enum.Material.Mud
			elseif slope > 0.7 then
				m = if noise > 0.22 then Enum.Material.Rock elseif noise > -0.2 then Enum.Material.LeafyGrass else Enum.Material.Grass
			else
				m = if noise > 0.12 then Enum.Material.LeafyGrass else Enum.Material.Grass
			end
			mat[i] = m
		end
	end
	return { T = T, E = E, W = W, mat = mat, water = water, keep = keep, built = built, slope = slopes }
end

local function bilinear(f: { number }, x: number, z: number): number
	local fx, fz = (x - X0) / G, (z - Z0) / G
	local ix, iz = math.clamp(math.floor(fx), 0, NX - 2), math.clamp(math.floor(fz), 0, NZ - 2)
	local ux, uz = math.clamp(fx - ix, 0, 1), math.clamp(fz - iz, 0, 1)
	local a, b = f[idx(ix, iz)], f[idx(ix + 1, iz)]
	local c, d = f[idx(ix, iz + 1)], f[idx(ix + 1, iz + 1)]
	return (a * (1 - ux) + b * ux) * (1 - uz) + (c * (1 - ux) + d * ux) * uz
end

local function worldBounds(): (Vector3, Vector3)
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, c in { { X0, Z0 }, { X1, Z0 }, { X0, Z1 }, { X1, Z1 } } do
		local p = FRAME:PointToWorldSpace(Vector3.new(c[1], 0, c[2]))
		lo, hi = lo:Min(p), hi:Max(p)
	end
	local function snap(v: number, up: boolean): number
		return if up then math.ceil(v / 4) * 4 else math.floor(v / 4) * 4
	end
	return Vector3.new(snap(lo.X, false), -32, snap(lo.Z, false)), Vector3.new(snap(hi.X, true), 320, snap(hi.Z, true))
end

-- the untouched terrain is kept as a TerrainRegion so the shape can be rebuilt from the same start
local function original()
	local backup = backupFolder()
	local lo, hi = worldBounds()
	local region = Region3int16.new(Vector3int16.new(lo.X / 4, lo.Y / 4, lo.Z / 4), Vector3int16.new(hi.X / 4 - 1, hi.Y / 4 - 1, hi.Z / 4 - 1))
	local saved = backup:FindFirstChild("MoonHarbourTerrainV1") :: TerrainRegion?
	if saved then
		workspace.Terrain:PasteRegion(saved, region.Min, true)
	else
		local copy = workspace.Terrain:CopyRegion(region)
		copy.Name = "MoonHarbourTerrainV1"
		copy.Parent = backup
	end
end

function MoonHarbourSetting.write(f: Fields)
	local terrain = workspace.Terrain
	local lo, hi = worldBounds()
	local CH = 64
	local toLocal = FRAME:Inverse()
	for cx = lo.X, hi.X - 1, CH do
		for cz = lo.Z, hi.Z - 1, CH do
			local sx, sz = math.min(CH, hi.X - cx), math.min(CH, hi.Z - cz)
			local cols = {}
			local any = false
			local top = 0
			for vx = 0, sx / 4 - 1 do
				cols[vx] = {}
				for vz = 0, sz / 4 - 1 do
					local wx, wz = cx + vx * 4 + 2, cz + vz * 4 + 2
					local l = toLocal * Vector3.new(wx, 0, wz)
					local inside = l.X >= X0 and l.X <= X1 and l.Z >= Z0 and l.Z <= Z1
					if inside then
						local ix, iz = cellOf(l.X, l.Z)
						local i = idx(math.clamp(ix, 0, NX - 1), math.clamp(iz, 0, NZ - 1))
						if not f.keep[i] then
							local t = bilinear(f.T, l.X, l.Z)
							local wl = f.water[i]
							cols[vx][vz] = { t, f.mat[i], wl }
							any = true
							top = math.max(top, t, f.E[i], if wl ~= NONE then wl else 0)
						end
					end
				end
			end
			if any then
				local ylo, yhi = -32, math.min(320, math.ceil((top + 8) / 4) * 4)
				local region = Region3.new(Vector3.new(cx, ylo, cz), Vector3.new(cx + sx, yhi, cz + sz))
				local mats, occs = terrain:ReadVoxels(region, 4)
				local size = mats.Size
				for vx = 1, size.X do
					local row = cols[vx - 1]
					for vz = 1, size.Z do
						local col = row and row[vz - 1]
						if col then
							local t, m, wl = col[1], col[2], col[3]
							for vy = 1, size.Y do
								local y0 = ylo + (vy - 1) * 4
								local fill = math.clamp((t - y0) / 4, 0, 1)
								if fill > 0.02 then
									mats[vx][vy][vz] = m
									occs[vx][vy][vz] = fill
								elseif wl ~= NONE and y0 < wl then
									mats[vx][vy][vz] = Enum.Material.Water
									occs[vx][vy][vz] = 1
								else
									mats[vx][vy][vz] = Enum.Material.Air
									occs[vx][vy][vz] = 0
								end
							end
						end
					end
				end
				terrain:WriteVoxels(region, 4, mats, occs)
				task.wait()
			end
		end
	end
end

function MoonHarbourSetting.terrain(root: Instance): Fields
	original()
	local f = MoonHarbourSetting.shape(root)
	MoonHarbourSetting.write(f)
	return f
end

-- ---------------------------------------------------------------- the town's loose dressing

local CRAG = Vector3.new(1958, 0, 4930)
local CRAG_SHIFT = Vector3.new(162, 0, -50)

-- the sea stack that stood in the new cove mouth moves out into open water; dressing the new ground no
-- longer fits (floating trees, rocks inside the hill) goes to HomelandOld
function MoonHarbourSetting.displace(f: Fields): (number, number)
	local town = workspace:FindFirstChild("MoonVibe")
	if not town then
		return 0, 0
	end
	local backup = backupFolder()
	local store = backup:FindFirstChild("MoonHarbourDisplaced")
	if not store then
		store = Instance.new("Folder")
		store.Name = "MoonHarbourDisplaced"
		store.Parent = backup
	end
	local shifted, removed = 0, 0
	local toLocal = FRAME:Inverse()
	for _, group in town:GetChildren() do
		for _, m in group:GetChildren() do
			if not m:IsA("Model") then
				continue
			end
			local from = m:GetAttribute("CragFrom")
			if typeof(from) == "CFrame" then
				m:PivotTo(from + CRAG_SHIFT)
				shifted += 1
				continue
			end
			local at = m:GetPivot().Position
			local flat = Vector3.new(at.X, 0, at.Z)
			if (flat - CRAG).Magnitude < 36 and (group.Name == "Cliffs" or group.Name == "Greenery" or group.Name == "Houses" or group.Name == "Trees") then
				m:SetAttribute("CragFrom", m:GetPivot())
				m:PivotTo(m:GetPivot() + CRAG_SHIFT)
				shifted += 1
				continue
			end
			local l = toLocal * flat
			if l.X < X0 or l.X > X1 or l.Z < Z0 or l.Z > Z1 then
				continue
			end
			if group.Name ~= "Trees" and group.Name ~= "Shore" and group.Name ~= "Greenery" and group.Name ~= "Cliffs" and group.Name ~= "Piers" then
				continue
			end
			local t, e = bilinear(f.T, l.X, l.Z), bilinear(f.E, l.X, l.Z)
			local ix, iz = cellOf(l.X, l.Z)
			local wl = f.water[idx(math.clamp(ix, 0, NX - 1), math.clamp(iz, 0, NZ - 1))]
			local afloat = group.Name == "Piers" and wl == NONE
			if math.abs(t - e) > 1.5 or afloat then
				m:SetAttribute("FromGroup", group.Name)
				m.Parent = store
				removed += 1
			end
		end
	end
	return shifted, removed
end

-- ---------------------------------------------------------------- the river's moving water

local FALL_TEXTURE = "rbxassetid://137011369076839"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"

local function at(x: number, y: number, z: number): Vector3
	return FRAME:PointToWorldSpace(Vector3.new(x, y, z))
end

local function holder(parent: Instance, name: string, pos: Vector3, size: Vector3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Transparency = 1
	part.Size = size
	part.CFrame = CFrame.new(pos)
	part.Parent = parent
	return part
end

local function attach(part: BasePart, cf: CFrame): Attachment
	local a = Instance.new("Attachment")
	a.Parent = part
	a.WorldCFrame = cf
	return a
end

local function fade(head: number, body: number, tail: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, head),
		NumberSequenceKeypoint.new(0.12, body),
		NumberSequenceKeypoint.new(0.85, body),
		NumberSequenceKeypoint.new(1, tail),
	})
end

-- a falling sheet from top to foot, leaving the lip along `out`
local function sheet(part: BasePart, top: Vector3, foot: Vector3, out: Vector3, w0: number, w1: number, color: Color3, alpha: number, speed: number, length: number, z: number)
	local beam = Instance.new("Beam")
	beam.Attachment0 = attach(part, CFrame.fromMatrix(top, out, Vector3.yAxis))
	beam.Attachment1 = attach(part, CFrame.fromMatrix(foot, -Vector3.yAxis, out))
	local run = ((foot - top) * Vector3.new(1, 0, 1)).Magnitude
	beam.CurveSize0 = math.max(run * 0.9, 2)
	beam.CurveSize1 = (top.Y - foot.Y) * 0.45
	beam.Segments = 14
	beam.FaceCamera = true
	beam.Texture = FALL_TEXTURE
	beam.TextureMode = Enum.TextureMode.Static
	beam.TextureLength = length
	beam.TextureSpeed = speed
	beam.Width0, beam.Width1 = w0, w1
	beam.Color = ColorSequence.new(color)
	beam.Transparency = fade(math.min(alpha + 0.2, 1), alpha, math.min(alpha + 0.35, 1))
	beam.LightInfluence = 0.55
	beam.LightEmission = 0.2
	beam.Brightness = 1.35
	beam.ZOffset = z
	beam.Parent = part
end

local function emitter(parent: Instance, rate: number, life: NumberRange, size: NumberSequence, alpha: number): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = SMOKE
	e.Rate = rate
	e.Lifetime = life
	e.Size = size
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, alpha),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Color = ColorSequence.new(Color3.fromRGB(226, 240, 255))
	e.LightInfluence = 0.7
	e.Parent = parent
	return e
end

local function splash(parent: Instance, pos: Vector3, width: number, big: boolean)
	local base = holder(parent, "Splash", pos, Vector3.new(width, 0.4, 3))
	local drops = emitter(base, 12, NumberRange.new(0.5, 1), NumberSequence.new(0.8, 2.2), 0.3)
	drops.Speed = NumberRange.new(8, 18)
	drops.SpreadAngle = Vector2.new(35, 35)
	drops.Acceleration = Vector3.new(0, -34, 0)
	drops.LightEmission = 0.3
	local foam = emitter(base, 4, NumberRange.new(2, 3), NumberSequence.new(width * 0.3, width * 0.7), 0.45)
	foam.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	foam.Speed = NumberRange.new(0.05, 0.1)
	foam.Rotation = NumberRange.new(0, 360)
	local mist = emitter(base, if big then 5 else 3, NumberRange.new(3.5, 5.5), NumberSequence.new(width * 0.6, width * (if big then 2.2 else 1.4)), 0.78)
	mist.Speed = NumberRange.new(1.5, 5)
	mist.SpreadAngle = Vector2.new(70, 70)
	mist.RotSpeed = NumberRange.new(-12, 12)
	mist.Rotation = NumberRange.new(0, 360)
end

local function cascade(parent: Instance, name: string, top: Vector3, foot: Vector3, width: number, seed: number)
	local out = ((foot - top) * Vector3.new(1, 0, 1)).Unit
	local part = holder(parent, name, (top + foot) / 2, Vector3.one)
	local r = Random.new(seed)
	sheet(part, top, foot, out, width * 0.9, width * 1.35, Color3.fromRGB(96, 196, 218), 0.15, 0.5, 40, 0)
	sheet(part, top - out * 0.3, foot + out * 0.6, out, width * 0.65, width, Color3.fromRGB(186, 232, 244), 0.1, 0.85, 26, 0.4)
	local side = out:Cross(Vector3.yAxis)
	for i = 1, 3 do
		local off = side * width * ((i - 2) * 0.3 + r:NextNumber(-0.08, 0.08))
		local thin = width * r:NextNumber(0.1, 0.2)
		sheet(part, top + off - out * 0.5, foot + off * 1.25 + out, out, thin, thin * 2.2, Color3.new(1, 1, 1), 0.05, r:NextNumber(1.1, 1.6), r:NextNumber(13, 22), 0.8 + i * 0.1)
	end
	splash(parent, foot + Vector3.new(0, 0.3, 0), width * 1.1, top.Y - foot.Y > 30)
end

-- water running across a flat stretch, scrolling the way it flows
local function runnel(parent: Instance, name: string, points: { Vector3 }, width: number)
	local part = holder(parent, name, points[1], Vector3.one)
	for i = 1, #points - 1 do
		local a, b = points[i], points[i + 1]
		local dir = ((b - a) * Vector3.new(1, 0, 1)).Unit
		for layer = 1, 2 do
			local beam = Instance.new("Beam")
			beam.Attachment0 = attach(part, CFrame.fromMatrix(a + Vector3.yAxis * (0.05 * layer), dir, Vector3.yAxis))
			beam.Attachment1 = attach(part, CFrame.fromMatrix(b + Vector3.yAxis * (0.05 * layer), dir, Vector3.yAxis))
			beam.FaceCamera = false
			beam.Segments = 6
			beam.Texture = FALL_TEXTURE
			beam.TextureMode = Enum.TextureMode.Static
			beam.TextureLength = if layer == 1 then 18 else 9
			beam.TextureSpeed = if layer == 1 then 0.35 else 0.7
			beam.Width0, beam.Width1 = width * (if layer == 1 then 1 else 0.6), width * (if layer == 1 then 1.1 else 0.7)
			beam.Color = ColorSequence.new(if layer == 1 then Color3.fromRGB(110, 200, 222) else Color3.fromRGB(220, 244, 250))
			beam.Transparency = fade(0.7, if layer == 1 then 0.35 else 0.55, 0.7)
			beam.LightInfluence = 0.6
			beam.LightEmission = 0.15
			beam.Parent = part
		end
	end
end

local function surface(x: number, z: number, above: number, only: { Instance }): Vector3
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = only
	local top = at(x, above, z)
	local hit = workspace:Raycast(top, Vector3.new(0, -above - 40, 0), params)
	return if hit then hit.Position else Vector3.new(top.X, 0, top.Z)
end

function MoonHarbourSetting.river(root: Instance): Folder
	local setting = root:FindFirstChild("Setting") or Instance.new("Folder")
	setting.Name = "Setting"
	setting.Parent = root
	local old = setting:FindFirstChild("River")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "River"
	folder.Parent = setting
	for k, sp in SPILLS do
		local a, b = POOLS[sp[1]], POOLS[sp[2]]
		local ta, tb = lipAt(sp[1], sp[2])
		ta = math.min(ta * 1.25, (ta + tb) / 2)
		local lx, lz = a[1] + (b[1] - a[1]) * ta, a[2] + (b[2] - a[2]) * ta
		local fx, fz = a[1] + (b[1] - a[1]) * (tb + 0.04), a[2] + (b[2] - a[2]) * (tb + 0.04)
		local width = math.min(a[3], b[3]) * 1.05
		runnel(folder, "Run" .. k, { at(a[1], a[5] + 0.15, a[2]), at(lx, a[5] + 0.25, lz) }, width * 0.8)
		cascade(folder, "Cascade" .. k, at(lx, a[5] + 0.4, lz), at(fx, b[5], fz), width, k * 17)
	end
	-- the brooks that feed the harbour's own falls, laid over the cliff tops
	local ground = { root:FindFirstChild("Cliffs") :: Instance, workspace.Terrain }
	local function over(x: number, z: number): Vector3
		return surface(x, z, 140, ground) + Vector3.yAxis * 0.35
	end
	local fallTop = function(name: string): Vector3
		local fall = (root:FindFirstChild("Water") :: Instance):FindFirstChild(name) :: BasePart
		local l = FRAME:PointToObjectSpace(fall.Position)
		return l
	end
	local f1, f2, f3, f4 = fallTop("Fall1"), fallTop("Fall2"), fallTop("Fall3"), fallTop("Fall4")
	local p4, p5, p6 = POOLS[4], POOLS[5], POOLS[6]
	runnel(folder, "BrookFall4", { at(p4[1], p4[5] + 0.15, p4[2]), over(-4, 236), over(f4.X, f4.Z + 6) }, 9)
	runnel(folder, "BrookFall1", { at(p5[1], p5[5] + 0.15, p5[2]), over(14, 184), over(18, 162), over(f1.X, f1.Z + 6) }, 7)
	runnel(folder, "BrookFall2", { at(p6[1], p6[5] + 0.15, p6[2]), over(-62, 184), over(f2.X, f2.Z + 6) }, 7)
	runnel(folder, "BrookFall3", { at(p6[1], p6[5] + 0.15, p6[2]), over(-80, 184), over(f3.X, f3.Z + 6) }, 6)
	-- mist hanging over the cove and in the ravine on still nights
	for _, spot in { { -10, 120, 6, 60 }, { 10, 250, 60, 40 }, { 30, 300, 150, 30 } } do
		local veil = holder(folder, "Mist", at(spot[1], spot[3], spot[2]), Vector3.new(spot[4], 1, spot[4]))
		local e = emitter(veil, 2, NumberRange.new(8, 12), NumberSequence.new(14, 30), 0.86)
		e.Speed = NumberRange.new(0.3, 1)
		e.SpreadAngle = Vector2.new(180, 180)
		e.RotSpeed = NumberRange.new(-4, 4)
		e.Rotation = NumberRange.new(0, 360)
	end
	return folder
end

-- ---------------------------------------------------------------- trees, rocks, reeds

function MoonHarbourSetting.dress(root: Instance, f: Fields): { [string]: number }
	local setting = root:FindFirstChild("Setting") or Instance.new("Folder")
	setting.Name = "Setting"
	setting.Parent = root
	for _, name in { "Trees", "Rocks", "Greenery" } do
		local old = setting:FindFirstChild(name)
		if old then
			old:Destroy()
		end
		local folder = Instance.new("Folder")
		folder.Name = name
		folder.Parent = setting
	end
	local kit = VibeBuild.loadKit()
	local rng = Random.new(4242)
	local terrainOnly = RaycastParams.new()
	terrainOnly.FilterType = Enum.RaycastFilterType.Include
	terrainOnly.FilterDescendantsInstances = { workspace.Terrain }
	terrainOnly.IgnoreWater = true
	local taken: { [number]: boolean } = {}
	local counts = { Trees = 0, Rocks = 0, Greenery = 0 }
	local placed = 0

	local function put(group: string, name: string, pos: Vector3, yaw: number, k: number)
		local model = VibeBuild.piece(kit, name, CFrame.new(pos) * CFrame.Angles(0, yaw, 0), Vector3.one * k, VibeBuild.Scale, "moon")
		MoonVibeBuild.tint(model, MoonVibeBuild.Roofs[1])
		model.WorldPivot = CFrame.new(pos) * CFrame.Angles(0, yaw, 0)
		model.Parent = setting:FindFirstChild(group)
		counts[group] += 1
		placed += 1
		if placed % 40 == 0 then
			task.wait()
		end
	end

	local function claim(x: number, z: number, r: number): boolean
		local cx, cz = math.floor(x / r), math.floor(z / r)
		local key = cx * 100000 + cz
		if taken[key] then
			return false
		end
		taken[key] = true
		return true
	end

	local function ground(x: number, z: number): RaycastResult?
		local p = at(x, 400, z)
		return workspace:Raycast(p, Vector3.new(0, -460, 0), terrainOnly)
	end

	local function cell(x: number, z: number): number
		local ix, iz = cellOf(x, z)
		return idx(math.clamp(ix, 0, NX - 1), math.clamp(iz, 0, NZ - 1))
	end

	local trees = { "OakB", "OakB", "OakB", "OakA", "OakA", "Sakura" }
	local vines = 0
	local bushes = { "BushA", "BushB", "BushB", "FlowersP", "FlowersW" }
	for _ = 1, 20000 do
		local x, z = rng:NextNumber(-230, 230), rng:NextNumber(-150, 360)
		local i = cell(x, z)
		if f.keep[i] or f.W[i] or f.water[i] ~= NONE or weight(x, z) < 0.5 then
			continue
		end
		local pd = pathAt(x, z)
		local slope, t, b = f.slope[i], f.T[i], f.built[i]
		local m = f.mat[i]
		local grassy = m == Enum.Material.Grass or m == Enum.Material.LeafyGrass
		local clump = fbm(x, z, 71)
		if grassy and slope < (if z > 150 then 1.45 else 1.0) and t > 3 and b > 16 and pd > 11 and clump > -0.25 and counts.Trees < 200 and claim(x, z, 13) then
			local hit = ground(x, z)
			if hit then
				put("Trees", trees[rng:NextInteger(1, #trees)], hit.Position - Vector3.yAxis * 0.6, rng:NextNumber(0, 6.28), rng:NextNumber(0.85, 1.5))
				for _ = 1, rng:NextInteger(1, 3) do
					local bx, bz = x + rng:NextNumber(-7, 7), z + rng:NextNumber(-7, 7)
					local under = ground(bx, bz)
					if under and pathAt(bx, bz) > 8 then
						put("Greenery", bushes[rng:NextInteger(1, #bushes)], under.Position, rng:NextNumber(0, 6.28), rng:NextNumber(0.7, 1.3))
					end
				end
			end
		elseif m ~= Enum.Material.Cobblestone and slope > 0.85 and slope < 1.6 and t > 2 and b > 8 and counts.Rocks < 45 and clump < 0.05 and claim(x + 3000, z, 18) then
			local hit = ground(x, z)
			if hit then
				local k = rng:NextNumber(1.6, 3)
				put("Rocks", "Rock" .. ({ "A", "B", "C" })[rng:NextInteger(1, 3)], hit.Position - Vector3.yAxis * (2.4 * k), rng:NextNumber(0, 6.28), k)
			end
		elseif slope > 1.4 and t > 10 and b > 6 and vines < 60 and claim(x + 15000, z, 14) then
			local hit = ground(x, z)
			if hit then
				local gx = f.T[cell(x + G, z)] - f.T[cell(x - G, z)]
				local gz = f.T[cell(x, z + G)] - f.T[cell(x, z - G)]
				local down = FRAME:VectorToWorldSpace(Vector3.new(-gx, 0, -gz))
				if down.Magnitude > 0.01 then
					down = down.Unit
					put("Greenery", if rng:NextNumber() < 0.6 then "VinesA" else "VinesB", hit.Position + Vector3.yAxis * 2 - down * 1.5, math.atan2(-down.X, -down.Z) + math.pi / 2, rng:NextNumber(1, 1.8))
					vines += 1
				end
			end
		elseif grassy and slope < 0.7 and b > 6 and pd > 7 and counts.Greenery < 300 and claim(x + 6000, z, 7) then
			local hit = ground(x, z)
			if hit then
				put("Greenery", bushes[rng:NextInteger(1, #bushes)], hit.Position, rng:NextNumber(0, 6.28), rng:NextNumber(0.7, 1.4))
			end
		end
	end

	-- boulders and reeds where the new ground meets the water, and around the river pools
	local edge = 0
	local edgeRocks = 0
	for _ = 1, 9000 do
		local x, z = rng:NextNumber(-230, 230), rng:NextNumber(-170, 360)
		local i = cell(x, z)
		if f.keep[i] or f.built[i] < 5 or weight(x, z) < 0.5 then
			continue
		end
		local t, wl = f.T[i], f.water[i]
		local level = if wl ~= NONE then wl else SEA
		local depth = level - t
		if depth > -1.5 and depth < 2.5 and edge < 160 then
			local hit = ground(x, z)
			if not hit then
				continue
			end
			local roll = rng:NextNumber()
			if roll < 0.3 and edgeRocks < 40 and claim(x + 9000, z, 10) then
				edgeRocks += 1
				local k = rng:NextNumber(1.1, 2.2)
				put("Rocks", "Rock" .. ({ "A", "B", "C" })[rng:NextInteger(1, 3)], hit.Position - Vector3.yAxis * (1.2 * k), rng:NextNumber(0, 6.28), k)
				edge += 1
			elseif depth > 0 and claim(x + 12000, z, 6) then
				local water = Vector3.new(hit.Position.X, level, hit.Position.Z)
				put("Greenery", if roll < 0.8 then "Reeds" else "Lilies", if roll < 0.8 then hit.Position else water, rng:NextNumber(0, 6.28), rng:NextNumber(0.7, 1.2))
				edge += 1
			end
		end
	end
	-- the trail leaves the stair top right above the water; stacked rock holds that edge like the cliffs beside it
	for _, spot in { { 20, -90 }, { 30, -91 }, { 40, -88 }, { 50, -83 }, { 60, -77 } } do
		local _, h = pathAt(spot[1], spot[2] + 8)
		local y = -9
		while y < h - 3 do
			local k = rng:NextNumber(0.65, 0.85)
			put("Rocks", "Rock" .. ({ "A", "B", "C" })[rng:NextInteger(1, 3)], at(spot[1] + rng:NextNumber(-2, 2), y, spot[2] + rng:NextNumber(-1.5, 1.5)), rng:NextNumber(0, 6.28), k)
			if rng:NextNumber() < 0.3 then
				put("Greenery", if rng:NextNumber() < 0.5 then "VinesB" else "BushB", at(spot[1], y + 4, spot[2] - 5), rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.2))
			end
			y += 7.5 * k
		end
	end

	-- big boulders at the foot of steep ground that runs down into water, so no smooth slab meets the lake
	local foot = 0
	for _ = 1, 6000 do
		if foot >= 30 then
			break
		end
		local x, z = rng:NextNumber(-230, 230), rng:NextNumber(-170, 360)
		local i = cell(x, z)
		if f.keep[i] or f.built[i] < 2 or f.slope[i] < 1.1 or f.T[i] > 45 or f.T[i] < -3 or weight(x, z) < 0.5 then
			continue
		end
		local nearWater = false
		for _, o in { { 12, 0 }, { -12, 0 }, { 0, 12 }, { 0, -12 }, { 8, 8 }, { -8, -8 }, { 8, -8 }, { -8, 8 } } do
			if f.water[cell(x + o[1], z + o[2])] ~= NONE then
				nearWater = true
			end
		end
		if nearWater and claim(x + 18000, z, 11) then
			local hit = ground(x, z)
			if hit then
				local k = rng:NextNumber(1.5, 2.5)
				put("Rocks", "Rock" .. ({ "A", "B", "C" })[rng:NextInteger(1, 3)], hit.Position - Vector3.yAxis * (1.8 * k), rng:NextNumber(0, 6.28), k)
				foot += 1
			end
		end
	end

	-- the old harbour site on the south shore is open lakeshore again: reeds, stones and a few trees
	local shore = RaycastParams.new()
	shore.FilterType = Enum.RaycastFilterType.Include
	shore.FilterDescendantsInstances = { workspace.Terrain }
	for _ = 1, 1400 do
		local p = Vector3.new(rng:NextNumber(2200, 2480), 300, rng:NextNumber(5140, 5222))
		local wet = workspace:Raycast(p, Vector3.new(0, -320, 0), shore)
		local dry = workspace:Raycast(p, Vector3.new(0, -320, 0), terrainOnly)
		if not wet or not dry then
			continue
		end
		local depth = wet.Position.Y - dry.Position.Y
		local roll = rng:NextNumber()
		if wet.Material == Enum.Material.Water and depth < 2.5 and claim(p.X + 30000, p.Z, 6) then
			put("Greenery", if roll < 0.75 then "Reeds" else "Lilies", if roll < 0.75 then dry.Position else wet.Position, rng:NextNumber(0, 6.28), rng:NextNumber(0.7, 1.2))
		elseif wet.Material ~= Enum.Material.Water and dry.Position.Y < 11.5 and p.Z < 5212 then
			local edge = workspace:Raycast(p + Vector3.new(0, 0, -9), Vector3.new(0, -320, 0), shore)
			local atWater = edge ~= nil and edge.Material == Enum.Material.Water
			if atWater and roll < 0.35 and claim(p.X + 33000, p.Z, 9) then
				local k = rng:NextNumber(0.9, 1.6)
				put("Rocks", "Rock" .. ({ "A", "B", "C" })[rng:NextInteger(1, 3)], dry.Position - Vector3.yAxis * (1.3 * k), rng:NextNumber(0, 6.28), k)
			elseif not atWater and roll < 0.06 and claim(p.X + 36000, p.Z, 26) then
				put("Trees", if roll < 0.045 then "OakB" else "Sakura", dry.Position - Vector3.yAxis * 0.6, rng:NextNumber(0, 6.28), rng:NextNumber(0.9, 1.3))
			elseif not atWater and roll < 0.2 and claim(p.X + 39000, p.Z, 8) then
				put("Greenery", bushes[rng:NextInteger(1, #bushes)], dry.Position, rng:NextNumber(0, 6.28), rng:NextNumber(0.7, 1.2))
			end
		end
	end
	return counts
end

-- the whole setting, from the showcase build to the last reed
function MoonHarbourSetting.build()
	local root = MoonHarbourSetting.harbour()
	local f = MoonHarbourSetting.terrain(root)
	local shifted, removed = MoonHarbourSetting.displace(f)
	MoonHarbourSetting.river(root)
	local counts = MoonHarbourSetting.dress(root, f)
	require(script.Parent.BlossomFill).run(root)
	require(script.Parent.PerfPassMoonmere).run()
	return { shifted = shifted, removed = removed, trees = counts.Trees, rocks = counts.Rocks, greenery = counts.Greenery }
end

return MoonHarbourSetting
