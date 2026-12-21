--!strict
-- The lantern harbour (the dockside showcase) set into Elderwood's east coast where the river from the lake
-- reaches the sea: a cove cut into a wooded coastal ridge on the river's south bank, fed by forest brooks,
-- rethemed to living wood, cream plaster, gold lamps and teal. Run from Studio, not at game start:
-- require(ElderHarbour).build(). ElderVibeBuild.build() runs it with { fresh = true } after its own terrain.
local ServerStorage = game:GetService("ServerStorage")

local VibeBuild = require(script.Parent.VibeBuild) :: any

local ElderHarbour = {}

local ORIGIN = Vector3.new(-4454, 0, 560)
local YAW = -math.pi / 2
local FRAME = CFrame.new(ORIGIN) * CFrame.Angles(0, YAW, 0)
ElderHarbour.Origin = ORIGIN
ElderHarbour.Frame = FRAME

local function backupFolder(): Instance
	local backup = ServerStorage:FindFirstChild("HomelandOld")
	if not backup then
		backup = Instance.new("Folder")
		backup.Name = "HomelandOld"
		backup.Parent = ServerStorage
	end
	return backup :: Instance
end

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- ---------------------------------------------------------------- the Elderwood look

local LAMP = rgb(255, 184, 104)
local GLOW = rgb(240, 172, 92)
local RETHEME: { [string]: Color3 } = {
	Stone = rgb(214, 204, 180),
	StoneDark = rgb(150, 148, 128),
	Cobble = rgb(178, 168, 142),
	Plank = rgb(192, 146, 98),
	Timber = rgb(116, 82, 56),
	Plaster = rgb(228, 216, 186),
	Bark = rgb(150, 118, 88),
	Moss = rgb(104, 150, 58),
	Rock = rgb(112, 118, 98),
	RockLight = rgb(142, 144, 118),
	RockDark = rgb(78, 86, 74),
	Sail = rgb(240, 232, 204),
}
-- roof colour by who holds the building: the harbour is trade, so teal; fisher cottages are unclaimed brown
local TEAL = { rgb(58, 140, 142), rgb(48, 124, 134), rgb(70, 152, 140) }
local BROWN = { rgb(116, 88, 62), rgb(98, 78, 58) }
-- the ship: living-wood hull, pale timber deck, cream and gold sails, teal band and pennants
local SHIP: { [string]: { Color3 | Enum.Material } } = {
	Timber = { rgb(150, 118, 88), Enum.Material.Wood },
	Plank = { rgb(212, 190, 150), Enum.Material.WoodPlanks },
	Bark = { rgb(212, 200, 176), Enum.Material.Wood },
	StoneDark = { rgb(48, 124, 134), Enum.Material.SmoothPlastic },
	Sail = { rgb(242, 234, 208), Enum.Material.Fabric },
	Plaster = { rgb(236, 206, 130), Enum.Material.Fabric },
	SlateRed = { rgb(58, 140, 142), Enum.Material.Fabric },
}

local function retheme(root: Instance)
	local pick = Random.new(2112)
	for _, group in root:GetChildren() do
		for _, m in group:GetChildren() do
			if not m:IsA("Model") then
				continue
			end
			local isShip = m.Name == "Ship" or m.Name == "Skiff"
			local roofs = if m.Name == "Tower"
					or m.Name == "HouseC"
					or m.Name == "HouseA"
				then TEAL
				elseif m.Name == "HouseB" and pick:NextNumber() < 0.42 then BROWN
				else TEAL
			local roof = roofs[pick:NextInteger(1, #roofs)]
			for _, d in m:GetDescendants() do
				if d:IsA("PointLight") then
					d.Color = LAMP
				elseif d:IsA("BasePart") then
					local n = d.Name
					if n == "Glow" then
						d.Color = GLOW
					elseif isShip and SHIP[n] then
						d.Color = SHIP[n][1] :: Color3
						if n ~= "Timber" and n ~= "Plank" and n ~= "Bark" then
							d.Material = SHIP[n][2] :: Enum.Material
							d.MaterialVariant = ""
						end
					elseif n == "Slate" or n == "SlateRed" then
						d.Color = roof
					elseif n == "Plaster" then
						d.Color = RETHEME.Plaster
						d.Material = Enum.Material.Plaster
					elseif RETHEME[n] then
						d.Color = RETHEME[n]
					end
				end
			end
		end
	end
end
ElderHarbour.retheme = retheme

-- the dockside showcase built at ORIGIN, then turned so its mouth faces the sea
function ElderHarbour.harbour(): Folder
	local current = workspace:FindFirstChild("ElderHarbour")
	if current then
		current:Destroy()
	end
	local result =
		VibeBuild.build({ origin = ORIGIN, name = "ElderHarbour", onLake = true, noPeaks = true, home = "elder" })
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
	retheme(root)
	root:SetAttribute("Setting", true)
	root:SetAttribute("Homeland", "Elderwood")
	return root
end

-- ---------------------------------------------------------------- terrain
-- A 4-stud grid in the harbour's own frame: x across the cove (+x is the stair side, world south),
-- z from the mouth (-z, the sea to the east) back inland (world west).

local G = 4
local X0, X1, Z0, Z1 = -300, 264, -176, 440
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
	return math.noise(x / 37, z / 41, seed) * 0.6
		+ math.noise(x / 13, z / 15, seed + 3.1) * 0.3
		+ math.noise(x / 5.3, z / 6.1, seed + 7.7) * 0.1
end

local function segment(px: number, pz: number, ax: number, az: number, bx: number, bz: number): (number, number)
	local dx, dz = bx - ax, bz - az
	local len2 = dx * dx + dz * dz
	local t = if len2 > 0 then math.clamp(((px - ax) * dx + (pz - az) * dz) / len2, 0, 1) else 0
	local qx, qz = ax + dx * t - px, az + dz * t - pz
	return math.sqrt(qx * qx + qz * qz), t
end

local function smoothstep(a: number, b: number, t: number): number
	local k = math.clamp((t - a) / (b - a), 0, 1)
	return k * k * (3 - 2 * k)
end

-- the river from the lake, on the old course: x, z, water level, half width. It arrives at the foot of
-- Elderwood's own fall (kept as it was) and runs along the harbour's north cliffs to the sea.
local RIVER = {
	{ -115, 350, 16, 13 },
	{ -122, 300, 15, 14 },
	{ -130, 246, 12, 15 },
	{ -142, 186, 9, 15 },
	{ -155, 126, 6, 16 },
	{ -163, 70, 3, 18 },
	{ -165, 30, 1, 21 },
	{ -155, -40, 0, 26 },
	{ -140, -110, 0, 34 },
	{ -132, -180, 0, 40 },
}
-- Elderwood's fall above the harbour: the ground round it stays exactly as the island build left it
local FALL_KEEP = { -118, 392, 40 }

-- the trail: stair top, over the stair cliff, up the south rim behind the houses, round the back of the ridge,
-- over the river on a rope bridge and down to the end of Osier Lane in Eastmarsh
local PATH = {
	{ 27, -75 },
	{ 42, -71 },
	{ 58, -58 },
	{ 76, -46 },
	{ 98, -38 },
	{ 112, -12 },
	{ 118, 30 },
	{ 120, 80 },
	{ 120, 130 },
	{ 122, 180 },
	{ 128, 230 },
	{ 126, 290 },
	{ 106, 338 },
	{ 60, 362 },
	{ 0, 366 },
	{ -52, 352 },
	{ -82, 320 },
	{ -91, 302 },
	{ -156, 290 },
	{ -180, 286 },
	{ -210, 276 },
	{ -246, 262 },
	{ -282, 250 },
}
local PATH_HALF = 6
local BRIDGE = { 18, 19 }
ElderHarbour.Path = PATH

-- the wooded ridge behind the cove: crest box x0, x1, z0, z1 and height
local RIDGE = { -70, 96, 252, 320, 104 }

-- forest pools on the ridge and the terraces behind the back cliffs: x, z, radius x, radius z, water level
local POOLS = {
	{ 34, 292, 20, 13, 100 },
	{ 24, 204, 8, 6, 84 },
	{ 6, 248, 9, 7, 54 },
	{ -70, 206, 12, 6, 64 },
	{ -48, 272, 10, 7, 94 },
}
local SPILLS = { { 1, 2 }, { 1, 3 }, { 5, 4 } }
ElderHarbour.Pools = POOLS

local function lipAt(from: number, to: number): (number, number)
	local a, b = POOLS[from], POOLS[to]
	local dx, dz = b[1] - a[1], b[2] - a[2]
	local len = math.sqrt(dx * dx + dz * dz)
	local ux, uz = dx / len, dz / len
	local ra = 1 / math.sqrt((ux / a[3]) ^ 2 + (uz / a[4]) ^ 2)
	local rb = 1 / math.sqrt((ux / b[3]) ^ 2 + (uz / b[4]) ^ 2)
	return ra / len, 1 - rb / len
end

-- distance to the river's water edge (negative inside), and the water level there
local function riverAt(x: number, z: number): (number, number)
	local best, level = math.huge, 0
	for i = 1, #RIVER - 1 do
		local a, b = RIVER[i], RIVER[i + 1]
		local d, t = segment(x, z, a[1], a[2], b[1], b[2])
		local half = a[4] + (b[4] - a[4]) * t + fbm(x, z, 81) * 2.5
		if d - half < best then
			best, level = d - half, a[3] + (b[3] - a[3]) * t
		end
	end
	return best, level
end

local function pathAt(x: number, z: number): (number, number)
	local best, seg, tt = math.huge, 1, 0
	for i = 1, #PATH - 1 do
		local a, b = PATH[i], PATH[i + 1]
		local d, t = segment(x, z, a[1], a[2], b[1], b[2])
		if d < best then
			best, seg, tt = d, i, t
		end
	end
	return best, seg + tt
end

local function poolAt(x: number, z: number): (number, number)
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

local function ridgeHeight(x: number, z: number): number
	local dx = math.max(RIDGE[1] - x, 0, x - RIDGE[2])
	local dz = math.max(RIDGE[3] - z, 0, z - RIDGE[4])
	local d = math.sqrt(dx * dx + dz * dz) + fbm(x, z, 91) * 12
	return RIDGE[5] + fbm(x, z, 92) * 6 - d * 0.72
end

local function sampleWorld(): ({ number }, { boolean }, { boolean })
	local land, wet, old = table.create(NX * NZ, 0), table.create(NX * NZ, false), table.create(NX * NZ, false)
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
			local water = top ~= nil and top.Material == Enum.Material.Water
			-- only the sea counts as standing water; the old river bed is rebuilt along RIVER
			wet[i] = water and (top :: RaycastResult).Position.Y < 1.5 and land[i] < -1.5
			old[i] = water and not wet[i]
		end
		if ix % 8 == 0 then
			task.wait()
		end
	end
	return land, wet, old
end

-- cells near anything Elderwood built (houses, walls, lamps, stairs) keep their ground
local function protected(): { boolean }
	local mark = table.create(NX * NZ, false)
	local toLocal = FRAME:Inverse()
	local skip = { Trees = true, Flora = true, Rocks = true, Canopy = true, Water = true, Tree = true }
	for _, name in { "ElderVibe", "ElderwoodVillage", "ElderwoodDock" } do
		local top = workspace:FindFirstChild(name)
		if not top then
			continue
		end
		for _, group in top:GetChildren() do
			if skip[group.Name] then
				continue
			end
			-- giant-tree crowns have huge bounds; only their low colliders (trunk, stair) hold the ground
			local canopy = group.Name == "CanopyBridges"
			for _, d in group:GetDescendants() do
				if
					d:IsA("BasePart") and d.Transparency < 1
					or canopy and d:IsA("BasePart") and d.Name == "Collider"
				then
					if canopy and not (d.Name == "Collider" and d.CanCollide and d.Position.Y < 80) then
						continue
					end
					local l = toLocal * d.Position
					if l.X > X0 - 20 and l.X < X1 + 20 and l.Z > Z0 - 20 and l.Z < Z1 + 20 then
						local half = if canopy then math.max(d.Size.X, d.Size.Z) / 2 else d.Size.Magnitude / 2
						local x0, z0 = cellOf(l.X - half, l.Z - half)
						local x1, z1 = cellOf(l.X + half, l.Z + half)
						for ix = math.max(x0, 0), math.min(x1, NX - 1) do
							for iz = math.max(z0, 0), math.min(z1, NZ - 1) do
								mark[idx(ix, iz)] = true
							end
						end
					end
				end
			end
		end
	end
	return mark
end

local function rasterise(root: Instance): ({ number }, { number })
	local rock, clear = table.create(NX * NZ, NONE), table.create(NX * NZ, -NONE)
	for _, d in root:GetDescendants() do
		if not d:IsA("BasePart") then
			continue
		end
		local group = d:FindFirstAncestorWhichIsA("Folder")
		local gname = if group then group.Name else ""
		if gname == "Water" or gname == "Greenery" or gname == "Trees" or gname == "Setting" then
			continue
		end
		if d:FindFirstAncestor("Setting") then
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

local function sweep(field: { number }, step: (number, number, number) -> number?)
	local d1, d2 = G, G * math.sqrt(2)
	local fwd = { { -1, 0, d1 }, { 0, -1, d1 }, { -1, -1, d2 }, { -1, 1, d2 } }
	local back = { { 1, 0, d1 }, { 0, 1, d1 }, { 1, 1, d2 }, { 1, -1, d2 } }
	for pass = 1, 2 do
		local list = if pass == 1 then fwd else back
		local ixs, ixe, dir =
			if pass == 1 then 0 else NX - 1, if pass == 1 then NX - 1 else 0, if pass == 1 then 1 else -1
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

local function distanceField(seed: { boolean }): { number }
	local n = NX * NZ
	local f = table.create(n, math.huge)
	for i = 1, n do
		if seed[i] then
			f[i] = 0
		end
	end
	for _ = 1, 2 do
		sweep(f, function(from, dist, i)
			local v = from + dist
			if v < f[i] then
				return v
			end
			return nil
		end)
	end
	return f
end

local function inBasinDomain(x: number, z: number): boolean
	if z >= -104 and z <= 146 and x >= -62 and x <= 40 then
		return true
	end
	return z > 140 and z <= 232 and x >= -40 and x <= 10
end

-- the low land joining the islet and the right cliffs to the shore, short of the river's south bank
local function zoneHeight(x: number, z: number): number
	local h = NONE
	local d = math.huge
	for _, seg in { { -110, -50, -78, -84 }, { -110, -50, -100, 0 } } do
		d = math.min(d, (segment(x, z, seg[1], seg[2], seg[3], seg[4])))
	end
	local reach = 26 + fbm(x, z, 12) * 8
	if d < reach then
		h = math.max(h, 5 + fbm(x, z, 13) * 2.5 - (d / reach) ^ 2 * 9)
	end
	return h
end

local protect: { number } = {}

-- how much of the new shape applies here; 0 keeps the world as it was
local function weight(x: number, z: number, i: number?): number
	local side = if x > 0 then 1 - smoothstep(196, 240, x) else 1 - smoothstep(258, 296, -x)
	local front = smoothstep(-172, -140, z)
	local back = 1 - smoothstep(404, 436, z)
	local fx, fz = x - FALL_KEEP[1], z - FALL_KEEP[2]
	local fall = smoothstep(FALL_KEEP[3], FALL_KEEP[3] + 34, math.sqrt(fx * fx + fz * fz))
	local w = side * front * back * fall
	if i then
		w *= smoothstep(6, 26, protect[i])
	end
	return w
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
	onPath: { number },
	onRiver: { boolean },
	pathY: { number },
}

function ElderHarbour.shape(root: Instance): Fields
	local E, wet, old = sampleWorld()
	local rock, clear = rasterise(root)
	protect = distanceField(protected())
	local n = NX * NZ
	local X, Z = table.create(n, 0), table.create(n, 0)
	for ix = 0, NX - 1 do
		for iz = 0, NZ - 1 do
			local i = idx(ix, iz)
			X[i], Z[i] = X0 + ix * G, Z0 + iz * G
		end
	end

	-- the old river bed is filled to the ground beside it; the river is cut again below
	local dry = table.create(n, false)
	for i = 1, n do
		dry[i] = not old[i] and not wet[i]
	end
	local dDry = distanceField(dry)
	for _ = 1, 3 do
		local copy = table.clone(E)
		for ix = 1, NX - 2 do
			for iz = 1, NZ - 2 do
				local i = idx(ix, iz)
				if old[i] then
					local best = copy[i]
					for _, o in { { 2, 0 }, { -2, 0 }, { 0, 2 }, { 0, -2 }, { 1, 1 }, { -1, -1 }, { 1, -1 }, { -1, 1 } } do
						local jx, jz = math.clamp(ix + o[1], 0, NX - 1), math.clamp(iz + o[2], 0, NZ - 1)
						best = math.max(best, copy[idx(jx, jz)] - 1.5 * dDry[i] / 8)
					end
					E[i] = best
				end
			end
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
	local dW = distanceField(W)

	-- the river channel, for the wet tests below
	local riverD, riverL = table.create(n, 0), table.create(n, 0)
	local inRiver = table.create(n, false)
	for i = 1, n do
		riverD[i], riverL[i] = riverAt(X[i], Z[i])
		inRiver[i] = riverD[i] < 0
	end

	-- shoulders: land leaning on every cliff from the landward side
	local S = table.create(n, NONE)
	for i = 1, n do
		if rock[i] > NONE then
			S[i] = rock[i] - 4 + fbm(X[i], Z[i], 21) * 3
		end
	end
	sweep(S, function(from, dist, i)
		if W[i] or rock[i] > NONE or wet[i] or inRiver[i] then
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

	local builtSeed = table.create(n, false)
	for i = 1, n do
		builtSeed[i] = clear[i] < -NONE or rock[i] > NONE
	end
	local built = distanceField(builtSeed)

	local wetSeed = table.create(n, false)
	for i = 1, n do
		wetSeed[i] = W[i] or inRiver[i] or (rock[i] == NONE and wet[i] and zoneHeight(X[i], Z[i]) <= 0)
	end
	local dWet = distanceField(wetSeed)

	local T = table.create(n, 0)
	for i = 1, n do
		local x, z = X[i], Z[i]
		local t: number
		if W[i] then
			t = 0
		elseif rock[i] > NONE then
			t = math.min(rock[i] - 5, C[i], -20 + 1.5 * dWet[i])
		else
			local ridge = ridgeHeight(x, z)
			ridge = math.min(ridge, riverL[i] + 2 + math.max(riverD[i], 0) * 1.3)
			local base = math.max(E[i], S[i], zoneHeight(x, z), ridge)
			if dW[i] < 44 then
				base = math.min(base, -2.5 + 0.8 * dW[i] + fbm(x, z, 32) * 2)
			end
			if dWet[i] < 60 and zoneHeight(x, z) <= 0 and not inRiver[i] and wet[i] == false and riverD[i] > 60 then
				base = math.min(base, 3 + 1.4 * dWet[i] + fbm(x, z, 34) * 4)
			end
			t = math.min(base, C[i])
		end
		T[i] = t
	end

	local edgeSeed = table.create(n, false)
	for i = 1, n do
		edgeSeed[i] = not W[i]
	end
	local fromEdge = distanceField(edgeSeed)
	for i = 1, n do
		if W[i] then
			T[i] = -2.5 - 11 * math.clamp(fromEdge[i] / 26, 0, 1) + fbm(X[i], Z[i], 33) * 2
		end
	end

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

	-- the river: a bed under the water, banks rising steeply to the land beside it
	local onRiver = table.create(n, false)
	local water = table.create(n, NONE)
	for i = 1, n do
		local d, level = riverD[i], riverL[i]
		if d < 18 and rock[i] == NONE and not W[i] then
			local half = 14
			local bed = if d < 0
				then level - 4 - math.min(-d, half) * 0.25
				else level + 0.6 + d * 1.6 + fbm(X[i], Z[i], 83) * 2
			if bed < T[i] then
				T[i] = bed
				onRiver[i] = true
			end
			if d < 0 then
				water[i] = level
				onRiver[i] = true
			end
		end
	end

	-- the brooks: ravine slots between pools, then the pools
	for i = 1, n do
		local x, z = X[i], Z[i]
		local cut = math.huge
		for _, sp in SPILLS do
			local a, b = POOLS[sp[1]], POOLS[sp[2]]
			local d, t = segment(x, z, a[1], a[2], b[1], b[2])
			local width = math.min(a[3], b[3]) * 0.55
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

	-- the old low tongue of coast in front of the cove is cut back to a cliffed shore, so no slab slides into the sea
	for i = 1, n do
		local x, z = X[i], Z[i]
		if rock[i] == NONE and not W[i] and built[i] > 6 then
			local zc = -46 + fbm(x, z * 0.5, 95) * 16 + math.max(0, math.abs(x + 11) - 150) * 0.12
			if z < zc + 30 then
				local pd = pathAt(x, z)
				local cliff = -9 + math.max(0, z - zc) * 2.4 + fbm(x, z, 96) * 3 + math.max(0, 44 - pd) * 3
				T[i] = math.min(T[i], cliff)
			end
		end
	end

	-- the trail follows the shaped ground, smoothed and held to a walkable grade; the stair top is fixed
	local samples: { { number } } = {}
	for s = 1, #PATH - 1 do
		local a, b = PATH[s], PATH[s + 1]
		local len = math.sqrt((b[1] - a[1]) ^ 2 + (b[2] - a[2]) ^ 2)
		local steps = math.max(1, math.ceil(len / 4))
		for k = 0, steps - 1 do
			local t = k / steps
			local x, z = a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t
			local ix, iz = cellOf(x, z)
			local i = idx(math.clamp(ix, 0, NX - 1), math.clamp(iz, 0, NZ - 1))
			local w = weight(x, z)
			table.insert(samples, { s + t, E[i] + (T[i] - E[i]) * w, len / steps })
		end
	end
	local last = PATH[#PATH]
	do
		local ix, iz = cellOf(last[1], last[2])
		local i = idx(math.clamp(ix, 0, NX - 1), math.clamp(iz, 0, NZ - 1))
		table.insert(samples, { #PATH, E[i], 0 })
	end
	-- samples over the river take a straight line between the banks before smoothing, so the water does not drag the banks down
	local rawA, rawB, uA, uB = nil :: number?, nil :: number?, 0, 0
	for k = 1, #samples do
		local u = samples[k][1]
		if u < BRIDGE[1] then
			rawA, uA = samples[k][2], u
		elseif u > BRIDGE[2] and not rawB then
			rawB, uB = samples[k][2], u
		end
	end
	if rawA and rawB then
		for k = 1, #samples do
			local u = samples[k][1]
			if u >= BRIDGE[1] and u <= BRIDGE[2] then
				samples[k][2] = rawA + (rawB - rawA) * (u - uA) / (uB - uA)
			end
		end
	end
	local hs = {}
	for k = 1, #samples do
		local sum, cnt = 0, 0
		for j = math.max(1, k - 8), math.min(#samples, k + 8) do
			sum += samples[j][2]
			cnt += 1
		end
		hs[k] = sum / cnt
	end
	-- the climb from the stair top over the stair cliff is pinned, like the moon cove's
	local PIN = { 42.8, 46, 53, 59, 59, 60 }
	local function pin()
		for k = 1, #samples do
			local u = samples[k][1]
			if u <= #PIN then
				local i = math.floor(u)
				local a, b = PIN[i], PIN[math.min(i + 1, #PIN)]
				hs[k] = a + (b - a) * (u - i)
			end
		end
	end
	pin()
	for _ = 1, 2 do
		for k = 2, #samples do
			local run = samples[k - 1][3]
			hs[k] = math.clamp(hs[k], hs[k - 1] - run * 0.36, hs[k - 1] + run * 0.36)
		end
		for k = #samples - 1, 1, -1 do
			local run = samples[k][3]
			hs[k] = math.clamp(hs[k], hs[k + 1] - run * 0.36, hs[k + 1] + run * 0.36)
		end
		pin()
	end
	-- the bridge runs straight from the trail height at one bank to the trail height at the other
	local kA, kB = 1, #samples
	for k = 1, #samples do
		local u = samples[k][1]
		if u <= BRIDGE[1] then
			kA = k
		end
		if u >= BRIDGE[2] and kB == #samples then
			kB = k
		end
	end
	local deckA, deckB = hs[kA], hs[kB]
	for k = kA + 1, kB - 1 do
		local u = samples[k][1]
		hs[k] = deckA + (deckB - deckA) * (u - samples[kA][1]) / (samples[kB][1] - samples[kA][1])
	end
	ElderHarbour.DeckA, ElderHarbour.DeckB = deckA, deckB
	ElderHarbour.Deck = (deckA + deckB) / 2
	local function heightAlong(u: number): number
		local lo, hi = 1, #samples
		while hi - lo > 1 do
			local mid = (lo + hi) // 2
			if samples[mid][1] <= u then
				lo = mid
			else
				hi = mid
			end
		end
		local a, b = samples[lo], samples[hi]
		local t = if b[1] > a[1] then math.clamp((u - a[1]) / (b[1] - a[1]), 0, 1) else 0
		return hs[lo] + (hs[hi] - hs[lo]) * t
	end
	ElderHarbour.heightAlong = heightAlong

	local onPath = table.create(n, 0)
	local pathY = table.create(n, NONE)
	for i = 1, n do
		local x, z = X[i], Z[i]
		local d, u = pathAt(x, z)
		if d < PATH_HALF + 5 then
			local h = heightAlong(u)
			pathY[i] = h
			local overRiver = u > BRIDGE[1] - 0.02 and u < BRIDGE[2] + 0.02
			if not overRiver then
				local k = 1 - smoothstep(PATH_HALF - 1, PATH_HALF + 5, d)
				T[i] = T[i] + (h - 0.4 - T[i]) * k
				onPath[i] = k
			end
		end
		if z < -98 then
			local half = 24 + (-98 - z) * 0.8
			if math.abs(x + 17) < half and onPath[i] < 0.5 then
				T[i] = math.min(T[i], -7 + fbm(x, z, 51) * 1.5)
			end
		end
	end

	local keep = table.create(n, false)
	for i = 1, n do
		local x, z = X[i], Z[i]
		local w = weight(x, z, i)
		local t = E[i] + (T[i] - E[i]) * w
		T[i] = t
		if water[i] == NONE and t < SEA - 0.5 and (W[i] or wet[i] or t < E[i] - 0.5) then
			water[i] = SEA
		end
		if water[i] ~= NONE and t > water[i] then
			water[i] = NONE
		end
		if
			w < 0.02
			or (
				math.abs(t - E[i]) < 0.8
				and not W[i]
				and not onRiver[i]
				and not old[i]
				and onPath[i] < 0.3
				and wet[i] == (water[i] ~= NONE)
			)
		then
			keep[i] = true
		end
	end

	local mat = table.create(n, Enum.Material.Grass)
	local slopes = table.create(n, 0)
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
				m = if onRiver[i]
					then (if noise > 0 then Enum.Material.Slate else Enum.Material.Mud)
					elseif depth < 4 then (if noise > 0.15 then Enum.Material.Mud else Enum.Material.Sand)
					elseif depth < 9 then (if noise > 0 then Enum.Material.Slate else Enum.Material.Mud)
					else Enum.Material.Basalt
			elseif onPath[i] > 0.7 and slope < 0.75 then
				m = Enum.Material.Ground
			elseif rock[i] > NONE then
				m = Enum.Material.Rock
			elseif slope > 1.45 + fbm(x, z, 62) * 0.5 then
				m = if noise > 0.3
					then Enum.Material.Slate
					elseif noise < -0.05 then Enum.Material.LeafyGrass
					else Enum.Material.Rock
			elseif onRiver[i] and t < riverL[i] + 3 then
				m = if noise > 0 then Enum.Material.Mud else Enum.Material.LeafyGrass
			elseif t < 2.2 and math.min(dW[i], dWet[i]) < 7 then
				m = if slope > 0.5 or noise < -0.35
					then Enum.Material.Slate
					elseif noise > 0.4 then Enum.Material.Sand
					else Enum.Material.Mud
			elseif slope > 0.7 then
				m = if noise > 0.3 then Enum.Material.Rock else Enum.Material.LeafyGrass
			else
				m = if noise > 0.05
					then Enum.Material.Grass
					elseif noise < -0.55 then Enum.Material.Ground
					else Enum.Material.LeafyGrass
			end
			mat[i] = m
		end
	end
	return {
		T = T,
		E = E,
		W = W,
		mat = mat,
		water = water,
		keep = keep,
		built = built,
		slope = slopes,
		onPath = onPath,
		onRiver = onRiver,
		pathY = pathY,
	}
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
	return Vector3.new(snap(lo.X, false), -64, snap(lo.Z, false)), Vector3.new(snap(hi.X, true), 320, snap(hi.Z, true))
end

-- the untouched terrain is kept as a TerrainRegion so the shape can be rebuilt from the same start;
-- fresh (after an island rebuild) takes a new copy instead
local function original(fresh: boolean?)
	local backup = backupFolder()
	local lo, hi = worldBounds()
	local region = Region3int16.new(
		Vector3int16.new(lo.X / 4, lo.Y / 4, lo.Z / 4),
		Vector3int16.new(hi.X / 4 - 1, hi.Y / 4 - 1, hi.Z / 4 - 1)
	)
	local saved = backup:FindFirstChild("ElderHarbourTerrainV1") :: TerrainRegion?
	if saved and not fresh then
		workspace.Terrain:PasteRegion(saved, region.Min, true)
	else
		if saved then
			saved:Destroy()
		end
		local copy = workspace.Terrain:CopyRegion(region)
		copy.Name = "ElderHarbourTerrainV1"
		copy.Parent = backup
	end
end

-- Elderwood's terrain slots, so the cove's ground matches the island's colours
local function slotOf(m: Enum.Material, path: boolean): number
	local SLOT = (require(script.Parent.ElderVibeBuild) :: any).Slot
	if m == Enum.Material.Grass then
		return SLOT.grass
	elseif m == Enum.Material.LeafyGrass then
		return SLOT.moss
	elseif m == Enum.Material.Ground then
		return if path then SLOT.path else SLOT.loam
	elseif m == Enum.Material.Rock then
		-- the cove's bare faces take the island's darker mossy cliff slot; the pale rock slot read as concrete there
		return SLOT.cliff
	elseif m == Enum.Material.Slate then
		return SLOT.cliff
	elseif m == Enum.Material.Sand then
		return SLOT.sand
	elseif m == Enum.Material.Mud then
		return SLOT.mud
	elseif m == Enum.Material.Cobblestone then
		return SLOT.pebble
	end
	return SLOT.sand
end

function ElderHarbour.write(f: Fields)
	local terrain = workspace.Terrain
	local SLOT = (require(script.Parent.ElderVibeBuild) :: any).Slot;
	(require(script.Parent.ElderVibeBuild) :: any).slots()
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
							local slope = f.slope[i]
							cols[vx][vz] = {
								t,
								slotOf(f.mat[i], f.onPath[i] > 0.7),
								wl,
								if slope > 0.7 then SLOT.cliff else SLOT.soil,
							}
							any = true
							top = math.max(top, t, f.E[i], if wl ~= NONE then wl else 0)
						end
					end
				end
			end
			if any then
				local ylo, yhi = -64, math.min(320, math.ceil((top + 8) / 4) * 4)
				local region = Region3.new(Vector3.new(cx, ylo, cz), Vector3.new(cx + sx, yhi, cz + sz))
				local ch =
					terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy", "LiquidOccupancy" })
				local mats, occs, liq = ch.SolidMaterialIndex, ch.SolidOccupancy, ch.LiquidOccupancy
				local size = Vector3.new(#mats, #mats[1], #mats[1][1])
				for vx = 1, size.X do
					local row = cols[vx - 1]
					for vz = 1, size.Z do
						local col = row and row[vz - 1]
						if col then
							local t, m, wl, deep = col[1], col[2], col[3], col[4]
							for vy = 1, size.Y do
								local y0 = ylo + (vy - 1) * 4
								local fill = math.clamp((t - y0) / 4, 0, 1)
								if fill > 0.02 then
									mats[vx][vy][vz] = if t - y0 < 9 then m else deep
									occs[vx][vy][vz] = fill
								else
									mats[vx][vy][vz] = 0
									occs[vx][vy][vz] = 0
								end
								local wet = if wl ~= NONE then math.clamp((wl - y0) / 4, 0, 1) else 0
								liq[vx][vy][vz] = if wet > 0 and fill < 1 then wet else 0
							end
						end
					end
				end
				terrain:WriteVoxelChannels(
					region,
					4,
					{ SolidMaterialIndex = mats, SolidOccupancy = occs, LiquidOccupancy = liq }
				)
				task.wait()
			end
		end
	end
end

function ElderHarbour.terrain(root: Instance, fresh: boolean?): Fields
	original(fresh)
	local f = ElderHarbour.shape(root)
	ElderHarbour.write(f)
	return f
end

-- ---------------------------------------------------------------- Elderwood's loose dressing

-- island trees, flowers and rocks standing where the ground changed, in the water or inside the harbour go to HomelandOld
function ElderHarbour.displace(f: Fields): number
	local town = workspace:FindFirstChild("ElderVibe")
	if not town then
		return 0
	end
	local backup = backupFolder()
	local store = backup:FindFirstChild("ElderHarbourDisplaced")
	if not store then
		store = Instance.new("Folder")
		store.Name = "ElderHarbourDisplaced"
		store.Parent = backup
	end
	local removed = 0
	local toLocal = FRAME:Inverse()
	for _, group in town:GetChildren() do
		if
			group.Name ~= "Trees"
			and group.Name ~= "Flora"
			and group.Name ~= "Rocks"
			and group.Name ~= "Canopy"
			and group.Name ~= "Props"
		then
			continue
		end
		for _, m in group:GetChildren() do
			if not m:IsA("Model") and not m:IsA("BasePart") then
				continue
			end
			local at = (m :: any):GetPivot().Position
			local l = toLocal * Vector3.new(at.X, 0, at.Z)
			if l.X < X0 or l.X > X1 or l.Z < Z0 or l.Z > Z1 then
				continue
			end
			local ix, iz = cellOf(l.X, l.Z)
			local i = idx(math.clamp(ix, 0, NX - 1), math.clamp(iz, 0, NZ - 1))
			local t = bilinear(f.T, l.X, l.Z)
			local e = bilinear(f.E, l.X, l.Z)
			if math.abs(t - e) > 1.5 or f.water[i] ~= NONE or f.built[i] < 8 or f.onPath[i] > 0.2 or at.Y < t - 6 then
				m:SetAttribute("FromGroup", group.Name)
				m.Parent = store
				removed += 1
			end
		end
	end
	return removed
end

-- the showcase's cliff rocks, oaks and bushes stood where the trail now climbs over the stair cliff: rocks poking into
-- the trail are pushed off to the side (or sunk below the trail where the side is closed), plants on it are stored
function ElderHarbour.clearTrail(root: Instance): { pushed: number, sunk: number, stored: number }
	local backup = backupFolder()
	local store = backup:FindFirstChild("ElderHarbourTrailCleared") or Instance.new("Folder")
	store.Name = "ElderHarbourTrailCleared"
	store:ClearAllChildren()
	store.Parent = backup
	local probe = Instance.new("Part")
	probe.Anchored = true
	probe.CanCollide = false
	probe.CanQuery = false
	probe.Transparency = 1
	probe.Parent = workspace
	local groups = {
		root:FindFirstChild("Cliffs") :: Instance,
		root:FindFirstChild("Trees") :: Instance,
		root:FindFirstChild("Greenery") :: Instance,
	}
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = groups
	local res = { pushed = 0, sunk = 0, stored = 0 }
	for s = 1, #PATH - 1 do
		if s == BRIDGE[1] then
			continue
		end
		local a, b = PATH[s], PATH[s + 1]
		local len = math.sqrt((b[1] - a[1]) ^ 2 + (b[2] - a[2]) ^ 2)
		local dir = FRAME:VectorToWorldSpace(Vector3.new(b[1] - a[1], 0, b[2] - a[2])).Unit
		local side = dir:Cross(Vector3.yAxis)
		for d = 0, len, 3 do
			local t = d / len
			local u = s + t
			local x, z = a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t
			local y = ElderHarbour.heightAlong(u)
			probe.Size = Vector3.new(PATH_HALF * 2 - 1, 7, 3)
			local centre = FRAME:PointToWorldSpace(Vector3.new(x, y + 4.5, z))
			probe.CFrame = CFrame.lookAt(centre, centre + dir)
			for _ = 1, 14 do
				local hits = workspace:GetPartsInPart(probe, op)
				local moved: { [Instance]: boolean } = {}
				for _, hit in hits do
					local m = hit:FindFirstAncestorWhichIsA("Model")
					if not m or moved[m] or not m.Parent then
						continue
					end
					moved[m] = true
					local group = (m:FindFirstAncestorWhichIsA("Folder") :: Folder).Name
					if group ~= "Cliffs" then
						m.Parent = store
						res.stored += 1
						continue
					end
					local tries = (m:GetAttribute("TrailPush") or 0) :: number
					m:SetAttribute("TrailPush", tries + 1)
					if tries < 6 then
						local off = (m:GetPivot().Position - probe.Position):Dot(side)
						m:PivotTo(m:GetPivot() + side * (if off >= 0 then 2.5 else -2.5))
						res.pushed += 1
					else
						m:PivotTo(m:GetPivot() - Vector3.yAxis * 3)
						res.sunk += 1
					end
				end
				if next(moved) == nil then
					break
				end
			end
		end
		task.wait()
	end
	probe:Destroy()
	-- showcase bushes the new ground swallowed whole (mostly under the trail) only add parts and poke leaf tips through
	local ground = RaycastParams.new()
	ground.FilterType = Enum.RaycastFilterType.Include
	ground.FilterDescendantsInstances = { workspace.Terrain }
	ground.IgnoreWater = true
	for _, m in (root:FindFirstChild("Greenery") :: Instance):GetChildren() do
		if not m:IsA("Model") or not (m.Name:match("^Bush") or m.Name:match("^Flowers")) then
			continue
		end
		local cf, size = m:GetBoundingBox()
		local hit = workspace:Raycast(Vector3.new(cf.X, 400, cf.Z), Vector3.new(0, -500, 0), ground)
		if hit and cf.Y + size.Y / 2 < hit.Position.Y + 0.6 then
			m.Parent = store
			res.stored += 1
		end
	end
	return res
end

-- ---------------------------------------------------------------- moving water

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

local function sheet(
	part: BasePart,
	top: Vector3,
	foot: Vector3,
	out: Vector3,
	w0: number,
	w1: number,
	color: Color3,
	alpha: number,
	speed: number,
	length: number,
	z: number
)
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

local function emitter(
	parent: Instance,
	rate: number,
	life: NumberRange,
	size: NumberSequence,
	alpha: number
): ParticleEmitter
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
	e.Color = ColorSequence.new(Color3.fromRGB(226, 244, 236))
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
	local mist = emitter(
		base,
		if big then 5 else 3,
		NumberRange.new(3.5, 5.5),
		NumberSequence.new(width * 0.6, width * (if big then 2.2 else 1.4)),
		0.78
	)
	mist.Speed = NumberRange.new(1.5, 5)
	mist.SpreadAngle = Vector2.new(70, 70)
	mist.RotSpeed = NumberRange.new(-12, 12)
	mist.Rotation = NumberRange.new(0, 360)
end

local function cascade(parent: Instance, name: string, top: Vector3, foot: Vector3, width: number, seed: number)
	local out = ((foot - top) * Vector3.new(1, 0, 1)).Unit
	local part = holder(parent, name, (top + foot) / 2, Vector3.one)
	local r = Random.new(seed)
	sheet(part, top, foot, out, width * 0.9, width * 1.35, Color3.fromRGB(96, 196, 200), 0.15, 0.5, 40, 0)
	sheet(
		part,
		top - out * 0.3,
		foot + out * 0.6,
		out,
		width * 0.65,
		width,
		Color3.fromRGB(186, 236, 232),
		0.1,
		0.85,
		26,
		0.4
	)
	local side = out:Cross(Vector3.yAxis)
	for i = 1, 3 do
		local off = side * width * ((i - 2) * 0.3 + r:NextNumber(-0.08, 0.08))
		local thin = width * r:NextNumber(0.1, 0.2)
		sheet(
			part,
			top + off - out * 0.5,
			foot + off * 1.25 + out,
			out,
			thin,
			thin * 2.2,
			Color3.new(1, 1, 1),
			0.05,
			r:NextNumber(1.1, 1.6),
			r:NextNumber(13, 22),
			0.8 + i * 0.1
		)
	end
	splash(parent, foot + Vector3.new(0, 0.3, 0), width * 1.1, top.Y - foot.Y > 30)
end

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
			beam.Width0, beam.Width1 =
				width * (if layer == 1 then 1 else 0.6), width * (if layer == 1 then 1.1 else 0.7)
			beam.Color =
				ColorSequence.new(if layer == 1 then Color3.fromRGB(110, 200, 200) else Color3.fromRGB(220, 244, 240))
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

local function setting(root: Instance, name: string): Folder
	local s = root:FindFirstChild("Setting") or Instance.new("Folder")
	s.Name = "Setting"
	s.Parent = root
	local old = s:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = name
	folder.Parent = s
	return folder
end

function ElderHarbour.river(root: Instance): Folder
	local folder = setting(root, "River")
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
	-- forest brooks from the pools to the harbour's own falls, laid over the cliff tops
	local ground = { root:FindFirstChild("Cliffs") :: Instance, workspace.Terrain }
	local function over(x: number, z: number): Vector3
		return surface(x, z, 160, ground) + Vector3.yAxis * 0.35
	end
	local function fallTop(name: string): Vector3
		local fall = (root:FindFirstChild("Water") :: Instance):FindFirstChild(name) :: BasePart
		return FRAME:PointToObjectSpace(fall.Position)
	end
	local f1, f2, f3, f4 = fallTop("Fall1"), fallTop("Fall2"), fallTop("Fall3"), fallTop("Fall4")
	local p2, p3, p4 = POOLS[2], POOLS[3], POOLS[4]
	runnel(folder, "BrookFall4", { at(p3[1], p3[5] + 0.15, p3[2]), over(-4, 238), over(f4.X, f4.Z + 6) }, 9)
	runnel(
		folder,
		"BrookFall1",
		{ at(p2[1], p2[5] + 0.15, p2[2]), over(14, 184), over(18, 162), over(f1.X, f1.Z + 6) },
		7
	)
	runnel(folder, "BrookFall2", { at(p4[1], p4[5] + 0.15, p4[2]), over(-62, 184), over(f2.X, f2.Z + 6) }, 7)
	runnel(folder, "BrookFall3", { at(p4[1], p4[5] + 0.15, p4[2]), over(-80, 184), over(f3.X, f3.Z + 6) }, 6)
	-- the river: a slow surface sheen along its course, and rapids where it steps down
	local pts = {}
	for _, r in RIVER do
		table.insert(pts, at(r[1], r[3] + 0.2, r[2]))
	end
	for i = 1, #pts - 1 do
		runnel(folder, "River" .. i, { pts[i], pts[i + 1] }, RIVER[i][4] * 1.2)
	end
	for _, spot in { { -10, 120, 6, 60 }, { 20, 260, 70, 40 }, { -150, 200, 14, 40 } } do
		local veil = holder(folder, "Mist", at(spot[1], spot[3], spot[2]), Vector3.new(spot[4], 1, spot[4]))
		local e = emitter(veil, 2, NumberRange.new(8, 12), NumberSequence.new(14, 30), 0.86)
		e.Speed = NumberRange.new(0.3, 1)
		e.SpreadAngle = Vector2.new(180, 180)
		e.RotSpeed = NumberRange.new(-4, 4)
		e.Rotation = NumberRange.new(0, 360)
	end
	return folder
end

-- ---------------------------------------------------------------- elven touches

local Elder: any = nil
local function elder(): any
	if not Elder then
		Elder = require(script.Parent.ElderVibeBuild) :: any
		Elder.prepare()
	end
	return Elder
end

local function piece(parent: Instance, name: string, cf: CFrame, k: any): Model
	local m = elder().piece(name, cf, k)
	m.Parent = parent
	return m
end

local function ropeBridge(parent: Instance, a: Vector3, b: Vector3)
	local seg = 8 * 1.6
	local span = (b - a).Magnitude
	local sag = span * 0.035
	-- segments at least kit length, so the deck stays wide enough for a radius-2 path
	local n = math.max(2, math.floor(span / seg))
	local function along(t: number): Vector3
		return a:Lerp(b, t) - Vector3.yAxis * sag * 4 * t * (1 - t)
	end
	for i = 0, n - 1 do
		local p, q = along(i / n), along((i + 1) / n)
		local x = (q - p).Unit
		local y = (Vector3.yAxis - x * x.Y).Unit
		local m = piece(parent, "ERopeBridge", CFrame.fromMatrix((p + q) / 2, x, y), (q - p).Magnitude / seg + 0.02)
		m:SetAttribute("Size", (q - p).Magnitude / seg + 0.02)
	end
	local dir = ((b - a) * Vector3.new(1, 0, 1)).Unit
	for _, e in { { a, dir }, { b, -dir } } do
		local side = Vector3.new(-e[2].Z, 0, e[2].X)
		local yaw = math.atan2(-side.X, -side.Z)
		piece(parent, "EBridgePost", CFrame.new(e[1] - e[2] * 0.6) * CFrame.Angles(0, yaw, 0), 1)
	end
end

local function part(
	parent: Instance,
	name: string,
	size: Vector3,
	cf: CFrame,
	color: Color3,
	material: Enum.Material,
	variant: string?
): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanTouch = false
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material
	if variant then
		p.MaterialVariant = variant
	end
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

-- the stone bridge between the towers becomes a living-wood rope bridge over the falls
local function replaceBridge(root: Instance, out: Folder): boolean
	local buildings = root:FindFirstChild("Buildings") :: Instance
	local bridge = buildings and buildings:FindFirstChild("Bridge") :: Model?
	if not bridge then
		return false
	end
	local cf, size = bridge:GetBoundingBox()
	local l = FRAME:ToObjectSpace(cf)
	local long = if size.X > size.Z then cf.RightVector else cf.LookVector
	local half = math.max(size.X, size.Z) / 2
	local topY = cf.Position.Y + size.Y / 2 - 3
	local a = Vector3.new(cf.Position.X, topY, cf.Position.Z) - long * half
	local b = Vector3.new(cf.Position.X, topY, cf.Position.Z) + long * half
	local backup = backupFolder()
	local store = backup:FindFirstChild("ElderHarbourBridgeV") or Instance.new("Folder")
	store.Name = "ElderHarbourBridgeV"
	store.Parent = backup
	for _, c in store:GetChildren() do
		c:Destroy()
	end
	bridge.Parent = store
	ropeBridge(out, a, b)
	out:SetAttribute("BridgeLocal", l.Position)
	return true
end

-- pier piles wrapped in roots, moss on top
local function rootPiles(root: Instance, out: Folder): number
	local props = root:FindFirstChild("Props") :: Instance
	local n = 0
	local rng = Random.new(77)
	local bark = RETHEME.Bark
	for _, m in props:GetChildren() do
		if m.Name ~= "PostBare" and m.Name ~= "PostLamp" then
			continue
		end
		local cf, size = (m :: Model):GetBoundingBox()
		local base = cf.Position - Vector3.yAxis * size.Y / 2
		local group = Instance.new("Model")
		group.Name = "RootPile"
		for k = 1, 3 do
			local ang = k / 3 * math.pi * 2 + rng:NextNumber(-0.4, 0.4)
			local outward = Vector3.new(math.cos(ang), 0, math.sin(ang))
			local topP = base + Vector3.yAxis * rng:NextNumber(5, 8) + outward * 0.6
			local foot = base + outward * rng:NextNumber(3, 5) - Vector3.yAxis * 2.5
			local len = (topP - foot).Magnitude
			local r = part(
				group,
				"Root",
				Vector3.new(len, 0.9, 0.9),
				CFrame.lookAt((topP + foot) / 2, topP) * CFrame.Angles(0, math.pi / 2, 0),
				bark,
				Enum.Material.Wood,
				"FA_bark"
			)
			r.Shape = Enum.PartType.Cylinder
			r.CanCollide = false
			r.CanQuery = false
		end
		local cap = part(
			group,
			"Moss",
			Vector3.new(0.45, 1.5, 1.5),
			CFrame.new(base + Vector3.yAxis * (size.Y + 0.05)) * CFrame.Angles(0, 0, math.pi / 2),
			rgb(92, 128, 56),
			Enum.Material.LeafyGrass
		)
		cap.Shape = Enum.PartType.Cylinder
		cap.CanCollide = false
		cap.CanQuery = false
		group.Parent = out
		n += 1
	end
	return n
end

-- strings of small gold lanterns across the cove between the houses; glow only, the house lamps light the water
-- the Unity Square globe (art/aster_lantern.py, asset 121836962074849) on the harbour lantern lines: a ribbed glow
-- globe named Glow under gold caps named Gold, hung from the rope point; false falls back to the ball and cage
local globeKit: { [string]: MeshPart }? = nil
local function globe(model: Model, p: Vector3, colour: Color3): boolean
	if not globeKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(121836962074849)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		globeKit = found
	end
	local kit = globeKit :: { [string]: MeshPart }
	if not (kit.ALanternGlobe and kit.ALanternGold) then
		return false
	end
	local k = 0.85
	local c = p - Vector3.yAxis * 0.71
	for _, spec in { { "ALanternGlobe", 0, "Glow", colour, Enum.Material.Neon }, { "ALanternGold", -0.0375, "Gold", rgb(230, 190, 98), Enum.Material.Metal } } do
		local q = kit[spec[1] :: string]:Clone()
		q.Name = spec[3] :: string
		q.Anchored = true
		q.CanCollide = false
		q.CanQuery = false
		q.CanTouch = false
		q.CastShadow = false
		q.TextureID = ""
		q.Size = q.Size * k
		q.Color = spec[4] :: Color3
		q.Material = spec[5] :: Enum.Material
		q.CFrame = CFrame.new(c + Vector3.yAxis * (spec[2] :: number) * k)
		q.Parent = model
	end
	return true
end

local function lanternLines(out: Folder): number
	local lines = {
		{ { -58, 46, 44 }, { 40, 40, 46 } },
		{ { -60, 96, 50 }, { 52, 100, 52 } },
		{ { -50, 0, 34 }, { 40, -8, 38 } },
		{ { -66, 146, 58 }, { 36, 140, 64 } },
	}
	local made = 0
	for li, line in lines do
		local a = at(line[1][1], line[1][3], line[1][2])
		local b = at(line[2][1], line[2][3], line[2][2])
		local model = Instance.new("Model")
		model.Name = "LanternLine"
		local span = (b - a).Magnitude
		local sag = span * 0.08
		local n = math.floor(span / 7)
		local prev = a
		for i = 1, n do
			local t = i / n
			local p = a:Lerp(b, t) - Vector3.yAxis * sag * 4 * t * (1 - t)
			local rope = part(
				model,
				"Rope",
				Vector3.new(0.18, 0.18, (p - prev).Magnitude),
				CFrame.lookAt((p + prev) / 2, p),
				rgb(168, 140, 96),
				Enum.Material.Fabric
			)
			rope.CanCollide = false
			rope.CanQuery = false
			rope.CastShadow = false
			if i < n and globe(model, p, if (i + li) % 4 == 0 then rgb(126, 236, 206) else GLOW) then
				prev = p
				continue
			end
			if i < n then
				local cage = part(
					model,
					"Gold",
					Vector3.new(0.9, 0.2, 0.9),
					CFrame.new(p - Vector3.yAxis * 0.5),
					rgb(230, 190, 98),
					Enum.Material.Metal
				)
				cage.CanCollide = false
				cage.CanQuery = false
				local glow = part(
					model,
					"Glow",
					Vector3.new(0.7, 1, 0.7),
					CFrame.new(p - Vector3.yAxis * 1.1),
					if (i + li) % 4 == 0 then rgb(126, 236, 206) else GLOW,
					Enum.Material.Neon
				)
				glow.CanCollide = false
				glow.CanQuery = false
				glow.CastShadow = false
				glow.Shape = Enum.PartType.Ball
			end
			prev = p
		end
		model.Parent = out
		made += 1
	end
	return made
end

-- a tree on the slope below the trail holds its crown (about 7 to 36 studs up, 18 across) right in the walkers' faces
local function crownClear(x: number, z: number, base: number): boolean
	local d, u = pathAt(x, z)
	if d > 36 then
		return true
	end
	local h = ElderHarbour.heightAlong(u)
	return base > h - 6 or base < h - 38
end

-- Elderwood trees growing up behind and between the houses so their crowns lean over the roofs
local function treesOverHouses(root: Instance, out: Folder): number
	local buildings = root:FindFirstChild("Buildings") :: Instance
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain, root:FindFirstChild("Cliffs") :: Instance }
	params.IgnoreWater = true
	local rng = Random.new(31)
	local kinds = { "ETreeA", "ETreeB", "ETreeC", "ETreeD" }
	local made = 0
	for _, house in buildings:GetChildren() do
		if not house:IsA("Model") or not house.Name:match("^House") then
			continue
		end
		if rng:NextNumber() > 0.75 then
			continue
		end
		local cf, size = house:GetBoundingBox()
		local l = FRAME:PointToObjectSpace(cf.Position)
		-- behind the house is away from the cove's centre line
		local away = FRAME:VectorToWorldSpace(Vector3.new(if l.X > -10 then 1 else -1, 0, 0.35)).Unit
		local spot = cf.Position + away * (math.max(size.X, size.Z) / 2 + rng:NextNumber(5, 9))
		local hit = workspace:Raycast(spot + Vector3.yAxis * 200, Vector3.new(0, -320, 0), params)
		local spotLocal = FRAME:PointToObjectSpace(spot)
		if
			hit
			and hit.Position.Y > 6
			and pathAt(spotLocal.X, spotLocal.Z) > 20
			and crownClear(spotLocal.X, spotLocal.Z, hit.Position.Y)
		then
			local m = piece(
				out,
				kinds[rng:NextInteger(1, #kinds)],
				CFrame.new(hit.Position - Vector3.yAxis * 0.8) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0),
				rng:NextNumber(1.05, 1.4)
			)
			m:SetAttribute("Grown", true)
			made += 1
		end
	end
	return made
end

local function questPost(root: Instance): Part
	local old = root:FindFirstChild("QuestPost_Harbour")
	if old then
		old:Destroy()
	end
	local stall = (root:FindFirstChild("Buildings") :: Instance):FindFirstChild("Stall") :: Model?
	local pos = at(16, 5, 50)
	if stall then
		local cf = stall:GetBoundingBox()
		pos = cf.Position
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { stall :: Instance }
	local hit = workspace:Raycast(pos + Vector3.yAxis * 6, Vector3.new(0, -30, 0))
	local p = Instance.new("Part")
	p.Name = "QuestPost_Harbour"
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Transparency = 1
	p.Size = Vector3.new(2, 5, 2)
	local ground = if hit then hit.Position.Y else pos.Y
	p.CFrame = CFrame.new(pos.X, ground + 2.5, pos.Z)
	p:SetAttribute("Homeland", "Elderwood")
	p:SetAttribute("Label", "Harbour master")
	p:SetAttribute("GroundY", ground)
	p.Parent = root
	return p
end

function ElderHarbour.elven(root: Instance): { [string]: number }
	local bridges = setting(root, "Bridges")
	local swapped = replaceBridge(root, bridges)
	-- the trail's crossing of the river
	local a1, b1 = PATH[BRIDGE[1]], PATH[BRIDGE[2]]
	ropeBridge(bridges, at(a1[1], ElderHarbour.DeckA or 44, a1[2]), at(b1[1], ElderHarbour.DeckB or 44, b1[2]))
	local roots = rootPiles(root, setting(root, "Roots"))
	local lines = lanternLines(setting(root, "Lanterns"))
	local trees = treesOverHouses(root, setting(root, "GrownTrees"))
	questPost(root)
	return { bridgeSwapped = if swapped then 1 else 0, roots = roots, lines = lines, grown = trees }
end

-- ---------------------------------------------------------------- trees, rocks, ferns

function ElderHarbour.dress(root: Instance, f: Fields): { [string]: number }
	local folders = {}
	for _, name in { "Trees", "Rocks", "Greenery" } do
		folders[name] = setting(root, name)
	end
	local rng = Random.new(4242)
	local terrainOnly = RaycastParams.new()
	terrainOnly.FilterType = Enum.RaycastFilterType.Include
	terrainOnly.FilterDescendantsInstances = { workspace.Terrain }
	terrainOnly.IgnoreWater = true
	local taken: { [number]: boolean } = {}
	local counts = { Trees = 0, Rocks = 0, Greenery = 0 }
	local placed = 0

	local function put(group: string, name: string, pos: Vector3, yaw: number, k: number)
		local m = piece(folders[group], name, CFrame.new(pos) * CFrame.Angles(0, yaw, 0), k)
		m:SetAttribute("Size", k)
		if group == "Rocks" then
			-- some rock pieces have their pivot well off the stone; centre the stone on the chosen spot
			local box = m:GetBoundingBox()
			m:PivotTo(m:GetPivot() - Vector3.new(box.X - pos.X, 0, box.Z - pos.Z))
		end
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
		return workspace:Raycast(at(x, 400, z), Vector3.new(0, -460, 0), terrainOnly)
	end

	local function cell(x: number, z: number): number
		local ix, iz = cellOf(x, z)
		return idx(math.clamp(ix, 0, NX - 1), math.clamp(iz, 0, NZ - 1))
	end

	local trees = { "ETreeA", "ETreeB", "ETreeB", "ETreeC", "ETreeD", "ETreeD", "EFir", "EFir" }
	local under = { "EFern", "EFernB", "EBushE", "EGrass", "EFern" }
	local rocks = { "EMossRockA", "EMossRockB", "EMossRockA", "EMossRockB", "EMossRockC" }
	for _ = 1, 22000 do
		local x, z = rng:NextNumber(-290, 250), rng:NextNumber(-150, 430)
		local i = cell(x, z)
		if f.keep[i] or f.W[i] or f.water[i] ~= NONE or weight(x, z, i) < 0.5 then
			continue
		end
		local pd = pathAt(x, z)
		local slope, t, b = f.slope[i], f.T[i], f.built[i]
		local m = f.mat[i]
		local soft = m == Enum.Material.Grass or m == Enum.Material.LeafyGrass or m == Enum.Material.Ground
		local clump = fbm(x, z, 71)
		local rd = riverAt(x, z)
		-- crowns and their hanging vines reach about 16 studs, so trees stand back from the trail
		if
			soft
			and slope < 1.2
			and t > 3
			and b > 14
			and pd > 20
			and rd > 6
			and clump > -0.2
			and counts.Trees < 150
			and claim(x, z, 14)
		then
			local hit = ground(x, z)
			if hit and crownClear(x, z, hit.Position.Y) then
				put(
					"Trees",
					trees[rng:NextInteger(1, #trees)],
					hit.Position - Vector3.yAxis * 0.6,
					rng:NextNumber(0, 6.28),
					rng:NextNumber(0.9, 1.45)
				)
				for _ = 1, rng:NextInteger(1, 3) do
					local bx, bz = x + rng:NextNumber(-7, 7), z + rng:NextNumber(-7, 7)
					local h2 = ground(bx, bz)
					if h2 and pathAt(bx, bz) > 8 then
						put(
							"Greenery",
							under[rng:NextInteger(1, #under)],
							h2.Position,
							rng:NextNumber(0, 6.28),
							rng:NextNumber(0.8, 1.3)
						)
					end
				end
			end
		elseif
			slope > 0.85
			and slope < 1.7
			and t > 2
			and b > 8
			and pd > 22
			and counts.Rocks < 34
			and clump < 0.05
			and claim(x + 3000, z, 16)
		then
			local hit = ground(x, z)
			if hit then
				local k = rng:NextNumber(0.8, 1.4)
				-- a moss boulder spans about 26 studs per unit of scale
				if pd < k * 13 + 8 then
					continue
				end
				put(
					"Rocks",
					rocks[rng:NextInteger(1, 3)],
					hit.Position - Vector3.yAxis * (0.6 * k),
					rng:NextNumber(0, 6.28),
					k
				)
			end
		elseif soft and slope < 0.8 and b > 6 and pd > 7 and counts.Greenery < 420 and claim(x + 6000, z, 7) then
			local hit = ground(x, z)
			if hit then
				local roll = rng:NextNumber()
				local name = if roll < 0.12
					then "EGlowShroom"
					elseif roll < 0.2 then "EGlowFlower"
					elseif roll < 0.24 then "ELog"
					else under[rng:NextInteger(1, #under)]
				put("Greenery", name, hit.Position, rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.4))
			end
		end
	end

	-- boulders, ferns and lily pads where the new ground meets water
	local edge = 0
	for _ = 1, 9000 do
		local x, z = rng:NextNumber(-260, 230), rng:NextNumber(-170, 400)
		local i = cell(x, z)
		if f.keep[i] or f.built[i] < 5 or weight(x, z, i) < 0.5 then
			continue
		end
		local t, wl = f.T[i], f.water[i]
		local _, rl = riverAt(x, z)
		local level = if wl ~= NONE then wl elseif riverAt(x, z) < 6 then rl else SEA
		local depth = level - t
		if depth > -1.5 and depth < 2.5 and edge < 200 and pathAt(x, z) > PATH_HALF + 8 then
			local hit = ground(x, z)
			if not hit then
				continue
			end
			local roll = rng:NextNumber()
			if roll < 0.3 and pathAt(x, z) > 22 and counts.Rocks < 56 and claim(x + 9000, z, 10) then
				local k = rng:NextNumber(0.7, 1.2)
				if pathAt(x, z) < k * 13 + 8 then
					continue
				end
				put(
					"Rocks",
					rocks[rng:NextInteger(1, 3)],
					hit.Position - Vector3.yAxis * (0.5 * k),
					rng:NextNumber(0, 6.28),
					k
				)
				edge += 1
			elseif depth > 0.3 and level > SEA + 0.5 and claim(x + 12000, z, 7) then
				put(
					"Greenery",
					"ELilyPads",
					Vector3.new(hit.Position.X, level + 0.05, hit.Position.Z),
					rng:NextNumber(0, 6.28),
					rng:NextNumber(0.8, 1.3)
				)
				edge += 1
			elseif depth <= 0.3 and claim(x + 15000, z, 6) then
				put(
					"Greenery",
					if roll < 0.7 then "EFern" else "EGrass",
					hit.Position,
					rng:NextNumber(0, 6.28),
					rng:NextNumber(0.8, 1.2)
				)
				edge += 1
			end
		end
	end
	-- lily pads on the calm water inside the cove
	local pads = 0
	for _ = 1, 600 do
		local x, z = rng:NextNumber(-60, 38), rng:NextNumber(-30, 140)
		local i = cell(x, z)
		if f.W[i] and f.built[i] > 4 and pads < 16 and claim(x + 21000, z, 9) then
			put("Greenery", "ELilyPads", at(x, 0.05, z), rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.2))
			pads += 1
		end
	end
	counts.Pads = pads
	return counts
end

-- the trail's lamps: an Elderwood lamp post every 40 studs, on the uphill side
function ElderHarbour.trail(root: Instance): number
	local folder = setting(root, "Trail")
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	params.IgnoreWater = true
	local n = 0
	local run = 0
	for s = 1, #PATH - 1 do
		local a, b = PATH[s], PATH[s + 1]
		local len = math.sqrt((b[1] - a[1]) ^ 2 + (b[2] - a[2]) ^ 2)
		if s == BRIDGE[1] then
			run = 0
			continue
		end
		local dx, dz = (b[1] - a[1]) / len, (b[2] - a[2]) / len
		local d = 20 - run
		while d < len do
			local x, z = a[1] + dx * d - dz * (PATH_HALF + 1.5), a[2] + dz * d + dx * (PATH_HALF + 1.5)
			local hit = workspace:Raycast(at(x, 300, z), Vector3.new(0, -400, 0), params)
			-- on a bend the uphill side of one leg can fall on the next leg's tread
			if hit and pathAt(x, z) > PATH_HALF + 0.5 then
				local face = FRAME:VectorToWorldSpace(Vector3.new(dz, 0, -dx))
				piece(folder, "ESLamp", CFrame.new(hit.Position) * CFrame.Angles(0, math.atan2(-face.X, -face.Z), 0), 1)
				n += 1
			end
			d += 40
		end
		run = len - (d - 40)
	end
	return n
end

-- steep bare faces the reshape cut (the shore cliffs, the gorge sides) get the cove's own mossy cliff rock against them
local CLAD_MAX = 150
local VINE_MAX = 220
function ElderHarbour.clad(root: Instance, f: Fields): number
	local cliffs = root:FindFirstChild("Cliffs") :: Instance
	local sources: { Model } = {}
	for _, m in cliffs:GetChildren() do
		if m:IsA("Model") then
			table.insert(sources, m)
		end
	end
	local folder = setting(root, "Cladding")
	local near = OverlapParams.new()
	near.FilterType = Enum.RaycastFilterType.Include
	near.FilterDescendantsInstances =
		{ cliffs, root:FindFirstChild("Buildings") :: Instance, root:FindFirstChild("Props") :: Instance, folder }
	local avoid = OverlapParams.new()
	avoid.FilterType = Enum.RaycastFilterType.Include
	local town = workspace:FindFirstChild("ElderVibe")
	avoid.FilterDescendantsInstances = if town then { town } else {}
	local rng = Random.new(919)
	local taken: { [number]: boolean } = {}
	local made, vines = 0, 0
	type VineKind = { part: BasePart, thin: string, up: string, wide: string }
	local vineKinds: { VineKind } = {}
	for _, m in (root:FindFirstChild("Greenery") :: Instance):GetChildren() do
		local p = m:FindFirstChildWhichIsA("BasePart")
		if m.Name:match("^Vines") and p and #vineKinds < 6 then
			-- kit meshes keep Y up; the curtain's thin axis is the smaller of X and Z
			local thin = if p.Size.X <= p.Size.Z then "X" else "Z"
			table.insert(vineKinds, { part = p, thin = thin, up = "Y", wide = if thin == "X" then "Z" else "X" })
		end
	end
	for ix = 1, NX - 2 do
		for iz = 1, NZ - 2 do
			local i = idx(ix, iz)
			local x, z = X0 + ix * G, Z0 + iz * G
			if
				made >= CLAD_MAX
				or f.keep[i]
				or f.slope[i] < 1.4
				or f.T[i] < 1
				or f.built[i] < 6
				or weight(x, z, i) < 0.6
			then
				continue
			end
			-- beside the trail a rock may only stand on the slope below it, its top under the trail surface
			local pd, pu = pathAt(x, z)
			local ceiling = if pd < PATH_HALF + 15 then ElderHarbour.heightAlong(pu) - 11 else math.huge
			if pd < PATH_HALF + 3 then
				continue
			end
			local key = (ix // 4) * 1000 + iz // 4
			local vineKey = 5000000 + (ix // 2) * 1000 + iz // 2
			if taken[key] and taken[vineKey] then
				continue
			end
			local rockCell = not taken[key]
			taken[key] = true
			taken[vineKey] = true
			local lo, hi = math.huge, -math.huge
			for ox = -1, 1 do
				for oz = -1, 1 do
					local t = f.T[idx(ix + ox, iz + oz)]
					lo, hi = math.min(lo, t), math.max(hi, t)
				end
			end
			-- out from the face, downhill, so a good part of each rock stands proud of the wall instead of a dark patch
			local gx = f.T[idx(ix + 1, iz)] - f.T[idx(ix - 1, iz)]
			local gz = f.T[idx(ix, iz + 1)] - f.T[idx(ix, iz - 1)]
			local g = math.sqrt(gx * gx + gz * gz)
			local ox, oz = if g > 0 then -gx / g * 3 else 0, if g > 0 then -gz / g * 3 else 0
			-- fallen rock at the foot of the face only; stacked up the wall it read as stones glued on
			local y = math.max(lo, SEA - 2) + 4
			local rows = 0
			while rockCell and y < math.min(hi + 2, ceiling) and made < CLAD_MAX and rows < 2 do
				local centre = at(x + ox, y, z + oz)
				if
					#workspace:GetPartBoundsInRadius(centre, 8, near) == 0
					and #workspace:GetPartBoundsInRadius(centre, 10, avoid) == 0
				then
					local m = sources[rng:NextInteger(1, #sources)]:Clone()
					m:ScaleTo(m:GetScale() * rng:NextNumber(0.6, 0.9))
					m:PivotTo(CFrame.new(centre) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0))
					m.Parent = folder
					made += 1
				end
				rows += 1
				y += 10
			end
			-- a curtain of the cove's own vines hangs from the top edge down the face
			if g > 0 and hi - lo > 8 and vines < VINE_MAX and #vineKinds > 0 then
				local top = math.min(hi - 0.5, ceiling + 10)
				local kind = vineKinds[rng:NextInteger(1, #vineKinds)]
				local v = kind.part:Clone()
				local k = rng:NextNumber(0.8, 1.2)
				v.Size *= k
				local h = v.Size[kind.up]
				local outward = FRAME:VectorToWorldSpace(Vector3.new(ox, 0, oz)).Unit
				local centre = at(x + ox * 0.6, top - h / 2, z + oz * 0.6)
				-- the thin axis faces out of the wall, Y hangs down it
				local xAxis = if kind.thin == "X" then outward else outward:Cross(Vector3.yAxis)
				v.CFrame = CFrame.fromMatrix(centre, xAxis, Vector3.yAxis)
				if #workspace:GetPartBoundsInRadius(centre, 6, near) == 0 then
					v.Parent = folder
					vines += 1
				else
					v:Destroy()
				end
			end
		end
		if ix % 6 == 0 then
			task.wait()
		end
	end
	return made + vines
end

export type Door = { house: Model, cf: CFrame, size: Vector3, out: Vector3 }

-- the kit houses have no door data: a doorway is a gap of 3 studs or more in a ground-storey wall collider line.
-- Each door gets the 7 wide by 6 deep clearance box in front of it, from a step above the floor to head height.
function ElderHarbour.doors(root: Instance): { Door }
	local list: { Door } = {}
	for _, m in (root:FindFirstChild("Buildings") :: Instance):GetChildren() do
		local plaster = m:FindFirstChild("Plaster") :: BasePart?
		if not m:IsA("Model") or not m.Name:match("^House") or not plaster then
			continue
		end
		local turn = CFrame.new(plaster.Position) * plaster.CFrame.Rotation
		local floor = math.huge
		for _, c in m:GetChildren() do
			if c.Name == "Collider" and c:IsA("BasePart") then
				floor = math.min(floor, turn:ToObjectSpace(c.CFrame).Y - c.Size.Y / 2)
			end
		end
		local lines: { [string]: { along: string, at: number, segs: { { number } } } } = {}
		for _, c in m:GetChildren() do
			if c.Name ~= "Collider" or not c:IsA("BasePart") then
				continue
			end
			local l = turn:ToObjectSpace(c.CFrame)
			if l.Y - c.Size.Y / 2 > floor + 3 or c.Size.Y < 6 then
				continue
			end
			local along, line0, lo, hi
			if c.Size.X > c.Size.Z and c.Size.Z <= 2 then
				along, line0, lo, hi = "x", l.Z, l.X - c.Size.X / 2, l.X + c.Size.X / 2
			elseif c.Size.Z > c.Size.X and c.Size.X <= 2 then
				along, line0, lo, hi = "z", l.X, l.Z - c.Size.Z / 2, l.Z + c.Size.Z / 2
			else
				continue
			end
			local key = along .. math.floor(line0 + 0.5)
			lines[key] = lines[key] or { along = along, at = line0, segs = {} }
			table.insert(lines[key].segs, { lo, hi })
		end
		for _, line in lines do
			table.sort(line.segs, function(a, b)
				return a[1] < b[1]
			end)
			for k = 1, #line.segs - 1 do
				local g0, g1 = line.segs[k][2], line.segs[k + 1][1]
				if g1 - g0 >= 3 then
					local mid = (g0 + g1) / 2
					local sign = if line.at > 0 then 1 else -1
					local y = floor + 0.5 + 1.5 + 2.75
					local centre, size, normal
					if line.along == "x" then
						centre, size, normal =
							Vector3.new(mid, y, line.at + sign * 3.8), Vector3.new(7, 5.5, 6), Vector3.new(0, 0, sign)
					else
						centre, size, normal =
							Vector3.new(line.at + sign * 3.8, y, mid), Vector3.new(6, 5.5, 7), Vector3.new(sign, 0, 0)
					end
					table.insert(list, {
						house = m,
						cf = turn * CFrame.new(centre),
						size = size,
						out = turn:VectorToWorldSpace(normal),
					})
				end
			end
		end
	end
	return list
end

local LOOSE_PROPS = { PostBare = true, Barrel = true, Crate = true }

local function blockers(door: Door, probe: BasePart, op: OverlapParams): { BasePart }
	probe.CFrame = door.cf
	probe.Size = door.size
	op.FilterDescendantsInstances = { door.house, probe }
	return workspace:GetPartsInPart(probe, op)
end

-- the showcase placed its cliff rocks for the view, so several doors opened onto stone: rocks, trees and loose posts
-- in a door's box are pushed out along the door's facing until the box is clear
function ElderHarbour.clearDoors(root: Instance): { doors: number, blocked: number, moved: number }
	local probe = Instance.new("Part")
	probe.Anchored = true
	probe.CanCollide = false
	probe.CanQuery = false
	probe.Transparency = 1
	probe.Parent = workspace
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.RespectCanCollide = true
	local movable = { Cliffs = true, Trees = true, GrownTrees = true, Rocks = true, Cladding = true, Greenery = true }
	local doors = ElderHarbour.doors(root)
	local moved, blocked = 0, 0
	for _, door in doors do
		for _ = 1, 8 do
			local hits = blockers(door, probe, op)
			if #hits == 0 then
				break
			end
			local done: { [Instance]: boolean } = {}
			for _, hit in hits do
				local model = hit:FindFirstAncestorWhichIsA("Model")
				local group = model and model:FindFirstAncestorWhichIsA("Folder")
				local loose = group and group.Name == "Props" and model and LOOSE_PROPS[model.Name]
				if model and group and (movable[group.Name] or loose) and not done[model] then
					done[model] = true
					local away = (model:GetPivot().Position - door.cf.Position) * Vector3.new(1, 0, 1)
					local side = away - door.out * away:Dot(door.out)
					local push = door.out + (if side.Magnitude > 0.1 then side.Unit else Vector3.zero)
					model:PivotTo(model:GetPivot() + push.Unit * 2)
					moved += 1
				end
			end
			if next(done) == nil then
				break
			end
		end
		if #blockers(door, probe, op) > 0 then
			blocked += 1
		end
	end
	probe:Destroy()
	return { doors = #doors, blocked = blocked, moved = moved }
end

-- a kit piece resized in its own axes (the kit meshes stretch cleanly), turned to `cf`
local function stretched(source: Model, cf: CFrame, scale: Vector3): Model
	local m = source:Clone()
	local pivot = source:GetBoundingBox()
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			local l = pivot:ToObjectSpace(d.CFrame)
			d.Size *= scale
			d.CFrame = cf * CFrame.new(l.Position * scale) * l.Rotation
		end
	end
	return m
end

-- doors that open over a drop get a timber landing with a rail at its outer edge and posts down to the ground
function ElderHarbour.porches(root: Instance): number
	local props = root:FindFirstChild("Props") :: Instance
	local deck = props:FindFirstChild("Deck") :: Model?
	local fence = props:FindFirstChild("Fence") :: Model?
	local post = props:FindFirstChild("PostBare") :: Model?
	if not (deck and fence and post) then
		return 0
	end
	local folder = setting(root, "Porches")
	local down = RaycastParams.new()
	down.FilterType = Enum.RaycastFilterType.Exclude
	local fit = OverlapParams.new()
	fit.FilterType = Enum.RaycastFilterType.Exclude
	fit.RespectCanCollide = true
	local made = 0
	for _, door in ElderHarbour.doors(root) do
		down.FilterDescendantsInstances = { door.house, folder }
		local floorTop = door.cf.Y - 4.25
		local base = Vector3.new(door.cf.X, floorTop, door.cf.Z) - door.out * 3.8
		local hit = workspace:Raycast(door.cf.Position, Vector3.new(0, -60, 0), down)
		local ground = if hit then hit.Position.Y else floorTop - 60
		if floorTop - ground < 1.5 then
			continue
		end
		local along = door.out:Cross(Vector3.yAxis)
		local frame = CFrame.fromMatrix(base, along, Vector3.yAxis, -door.out)
		local _, deckSize = deck:GetBoundingBox()
		local landing = stretched(
			deck,
			frame * CFrame.new(0, -deckSize.Y / 2, -3.8),
			Vector3.new(7.6 / deckSize.X, 1, 7.6 / deckSize.Z)
		)
		landing.Parent = folder
		fit.FilterDescendantsInstances = { door.house, landing, workspace.Terrain }
		local clash = false
		for _, p in landing:GetDescendants() do
			if p:IsA("BasePart") and #workspace:GetPartsInPart(p, fit) > 0 then
				clash = true
			end
		end
		if clash then
			landing:Destroy()
			continue
		end
		local porch = Instance.new("Model")
		porch.Name = "Porch"
		landing.Parent = porch
		local _, fenceSize = fence:GetBoundingBox()
		local rail =
			stretched(fence, frame * CFrame.new(0, fenceSize.Y * 0.3, -7.1), Vector3.new(7.6 / fenceSize.X, 0.6, 0.3))
		rail.Parent = porch
		local _, postSize = post:GetBoundingBox()
		local drop = floorTop - ground + 1
		for _, side in { -3.3, 3.3 } do
			local p = stretched(post, frame * CFrame.new(side, -drop / 2, -7), Vector3.new(0.6, drop / postSize.Y, 0.6))
			p.Parent = porch
		end
		porch.Parent = folder
		made += 1
	end
	return made
end

-- the harbour keeps one light per real fixture, spaced out; plants, boats, garlands and the extra ship and trail lamps
-- keep only their glow. Dropped lights go to HomelandOld.ElderHarbourLightsDropped at the same spot.
local LIGHT_GAP = 20
local TRAIL_GAP = 70
function ElderHarbour.lights(root: Instance): { before: number, after: number }
	local LightPass = require(script.Parent.LightPass) :: any
	local backup = backupFolder()
	local store = backup:FindFirstChild("ElderHarbourLightsDropped") or Instance.new("Folder")
	store.Name = "ElderHarbourLightsDropped"
	store:ClearAllChildren()
	store.Parent = backup
	local GLOW_ONLY = { Skiff = true, Garland = true, ELilyPads = true, EGlowFlower = true, EGlowShroom = true }
	local list = {}
	for _, d in root:GetDescendants() do
		if d:IsA("Light") then
			local owner = d:FindFirstAncestorWhichIsA("Model")
			local group = d:FindFirstAncestorWhichIsA("Folder")
			local gname = if group then group.Name else ""
			local rank = if gname == "Buildings" then 1 elseif gname == "Trail" then 3 else 2
			table.insert(list, { light = d, owner = owner, group = gname, rank = rank, pos = LightPass.holderPos(d) })
		end
	end
	table.sort(list, function(a, b)
		if a.rank ~= b.rank then
			return a.rank < b.rank
		end
		return a.pos.Y < b.pos.Y
	end)
	local kept: { Vector3 } = {}
	local keptTrail: { Vector3 } = {}
	local owners: { [Instance]: boolean } = {}
	local function near(set: { Vector3 }, p: Vector3, r: number): boolean
		for _, q in set do
			if (q - p).Magnitude < r then
				return true
			end
		end
		return false
	end
	for _, r in list do
		local name = if r.owner then r.owner.Name else ""
		local why: string? = nil
		if GLOW_ONLY[name] or r.group == "Greenery" then
			why = "glow only"
		elseif r.owner and owners[r.owner] then
			why = "one per piece"
		elseif near(kept, r.pos, LIGHT_GAP) then
			why = "near another light"
		elseif r.group == "Trail" and near(keptTrail, r.pos, TRAIL_GAP) then
			why = "every second trail lamp"
		end
		if why then
			LightPass.drop(r.light, store, why)
		else
			table.insert(kept, r.pos)
			if r.group == "Trail" then
				table.insert(keptTrail, r.pos)
			end
			if r.owner then
				owners[r.owner] = true
			end
		end
	end
	return { before = #list, after = #kept }
end

-- the whole setting; fresh takes a new copy of the island's terrain first (after ElderVibeBuild rewrote it)
function ElderHarbour.build(opts: { fresh: boolean? }?)
	local o = opts or {}
	local root = ElderHarbour.harbour()
	-- the showcase's own rocks move off the doors before the ground is shaped round them
	ElderHarbour.clearDoors(root)
	local f = ElderHarbour.terrain(root, o.fresh)
	local removed = ElderHarbour.displace(f)
	local trailCleared = ElderHarbour.clearTrail(root)
	ElderHarbour.river(root)
	local elven = ElderHarbour.elven(root)
	local counts = ElderHarbour.dress(root, f)
	local lamps = ElderHarbour.trail(root)
	local clad = ElderHarbour.clad(root, f)
	local PropSettle = require(script.Parent.PropSettle) :: any
	local settled = PropSettle.run(root, PropSettle.ELDER)
	local doors = ElderHarbour.clearDoors(root)
	local porches = ElderHarbour.porches(root)
	local lights = ElderHarbour.lights(root)
	return {
		trailPushed = trailCleared.pushed,
		trailSunk = trailCleared.sunk,
		trailStored = trailCleared.stored,
		clad = clad,
		porches = porches,
		doors = doors.doors,
		doorsBlocked = doors.blocked,
		doorRocksMoved = doors.moved,
		lightsBefore = lights.before,
		lightsAfter = lights.after,
		removed = removed,
		trees = counts.Trees,
		rocks = counts.Rocks,
		greenery = counts.Greenery,
		pads = counts.Pads,
		trailLamps = lamps,
		settled = settled,
		elven = elven,
		deck = ElderHarbour.Deck,
		deckA = ElderHarbour.DeckA,
		deckB = ElderHarbour.DeckB,
	}
end

return ElderHarbour
