--!strict
-- Studio-only: clean joins where Aster's cobbled terrain streets meet the flagged lane mesh of the foundation.
-- The lane mesh dips under the isle mesh in places, so the street switches between flags and terrain cobble along a
-- ragged diagonal. Each street is cut into straight stretches: flags where the lane mesh lies clear on top, cobble
-- where the isle would poke through. Cobble stretches get terrain laid over the buried flags, flag stretches lose any
-- terrain lying on them, and every change of paving gets a band of cut kerb stones across the street.
-- Run after AsterGarden (a garden rebuild repaints the terrain): require(AsterSeam).build().
local ServerStorage = game:GetService("ServerStorage")

local Plan = require(script.Parent.AsterGardenData) :: any

local AsterSeam = {}

local X0, Z0, CELL = -1680, -392, 4
local STREET_SLOT = 57
local ASTER_SLOTS = {
	[52] = true,
	[53] = true,
	[54] = true,
	[55] = true,
	[56] = true,
	[57] = true,
	[58] = true,
	[59] = true,
	[60] = true,
}
-- art/city_palette.py CITY_STONE_DARK
local SETT = { Color3.fromHex("C3B7A1"), Color3.fromHex("B9AD97"), Color3.fromHex("CABEA8") }
local MIN_FLAGS = 24
local SKIP = { ["Chapel Walk"] = true, ["South Walk"] = true }
local BAND = 6
local LIFT = 0.35

type Station = { s: number, x: number, z: number, ux: number, uz: number, cobble: boolean, top: number, shown: number }
type Run = { cobble: boolean, a: number, b: number }

local floorRay, isleRay, terrainRay = RaycastParams.new(), RaycastParams.new(), RaycastParams.new()
local function setupRays()
	local floors = {}
	for _, c in workspace.AsterFoundation:GetChildren() do
		if string.sub(c.Name, 1, 10) == "AsterFloor" then
			table.insert(floors, c)
		end
	end
	floorRay.FilterType = Enum.RaycastFilterType.Include
	floorRay.FilterDescendantsInstances = floors
	isleRay.FilterType = Enum.RaycastFilterType.Include
	isleRay.FilterDescendantsInstances = { workspace.AsterIsle }
	terrainRay.FilterType = Enum.RaycastFilterType.Include
	terrainRay.FilterDescendantsInstances = { workspace.Terrain }
end

local function height(x: number, z: number, params: RaycastParams): number?
	local r = workspace:Raycast(Vector3.new(x, 520, z), Vector3.new(0, -600, 0), params)
	return if r then r.Position.Y else nil
end

-- the highest of the lane mesh and the isle mesh: what anything laid on the street has to clear
local function solidTop(x: number, z: number): number?
	local f, i = height(x, z, floorRay), height(x, z, isleRay)
	if f and i then
		return math.max(f, i)
	end
	return f or i
end

local function stations(st: any): { Station }
	local out = {}
	local s = 0
	for n = 1, #st.pts - 1 do
		local a, b = st.pts[n], st.pts[n + 1]
		local dx, dz = b[1] - a[1], b[2] - a[2]
		local len = math.sqrt(dx * dx + dz * dz)
		if len < 1e-3 then
			continue
		end
		local ux, uz = dx / len, dz / len
		local t = 0
		while t < len do
			s += 1
			table.insert(
				out,
				{ s = s, x = a[1] + ux * t, z = a[2] + uz * t, ux = ux, uz = uz, cobble = false, top = 0, shown = 0 }
			)
			t += 1
		end
	end
	return out
end

local function classify(st: any, list: { Station })
	local half = st.w / 2 - 0.75
	for _, p in list do
		local cobble, top = false, -math.huge
		local off = -half
		local samples, rough = 0, 0
		while off <= half + 1e-3 do
			local x, z = p.x - p.uz * off, p.z + p.ux * off
			local f, i = height(x, z, floorRay), height(x, z, isleRay)
			local tr = height(x, z, terrainRay)
			samples += 1
			if not f or (i and i > f) or (tr and tr > f) then
				rough += 1
			end
			if not f or (i and i > f - 0.02) then
				cobble = true
			end
			top = math.max(top, f or -math.huge, i or -math.huge)
			off += 1.5
		end
		p.cobble = cobble
		p.top = top
		p.shown = rough / samples
	end
end

local function runsOf(list: { Station }): { Run }
	local runs: { Run } = {}
	for n, p in list do
		local last = runs[#runs]
		if last and last.cobble == p.cobble then
			last.b = n
		else
			table.insert(runs, { cobble = p.cobble, a = n, b = n })
		end
	end
	return runs
end

-- cobble spreads two stations each way so the band always falls on clean flags; flag stretches too short to
-- read as paving become cobble
local function smooth(list: { Station }): { Run }
	local raw = table.create(#list, false)
	for n, p in list do
		if p.cobble then
			for k = math.max(1, n - 2), math.min(#list, n + 2) do
				raw[k] = true
			end
		end
	end
	for n, p in list do
		p.cobble = raw[n]
	end
	local runs = runsOf(list)
	for n, r in runs do
		local short = r.b - r.a + 1 < (if n > 1 and n < #runs then MIN_FLAGS else 8)
		if not r.cobble and short and #runs > 1 then
			for k = r.a, r.b do
				list[k].cobble = true
			end
		end
	end
	-- a stretch where the flags mostly show already stays flagged: cobbling it would bury good paving for a few
	-- small bumps of isle
	for _, r in runsOf(list) do
		local shown = 0
		for k = r.a, r.b do
			shown += list[k].shown
		end
		if r.cobble and shown / (r.b - r.a + 1) < 0.35 then
			for k = r.a, r.b do
				list[k].cobble = false
			end
		end
	end
	return runsOf(list)
end

function AsterSeam.plan(): { { street: any, list: { Station }, runs: { Run } } }
	setupRays()
	local out = {}
	for _, st in Plan.streets do
		-- these two walks climb terrain banks to the plaza steps; their ground is not lane paving
		if SKIP[st.name] then
			continue
		end
		local list = stations(st)
		classify(st, list)
		table.insert(out, { street = st, list = list, runs = smooth(list) })
	end
	return out
end

function AsterSeam.describe(): string
	local lines = {}
	for _, e in AsterSeam.plan() do
		local parts = {}
		for _, r in e.runs do
			local shown = 0
			for k = r.a, r.b do
				shown += e.list[k].shown
			end
			table.insert(
				parts,
				string.format(
					"%s%d@%d(%d%%)",
					if r.cobble then "C" else "F",
					r.b - r.a + 1,
					r.a,
					100 * shown / (r.b - r.a + 1)
				)
			)
		end
		table.insert(lines, e.street.name .. ": " .. table.concat(parts, " "))
	end
	return table.concat(lines, "\n")
end

-- nearest station of a street to a point, with the signed offset across it
local function nearest(list: { Station }, x: number, z: number): (number, number, number)
	local best, bn, lat, lon = math.huge, 1, 0, 0
	for n, p in list do
		local dx, dz = x - p.x, z - p.z
		local d = dx * dx + dz * dz
		if d < best then
			best, bn = d, n
			lon = dx * p.ux + dz * p.uz
			lat = -dx * p.uz + dz * p.ux
		end
	end
	return bn, lat, lon
end

-- rewrites the terrain columns under one street: cobble stations get the street cobble a little above the buried
-- flags and the isle, flag stations lose whatever terrain lies on their flags
local function retopo(st: any, list: { Station })
	local t = workspace.Terrain
	local x0, z0, x1, z1 = math.huge, math.huge, -math.huge, -math.huge
	for _, p in list do
		x0, z0, x1, z1 = math.min(x0, p.x), math.min(z0, p.z), math.max(x1, p.x), math.max(z1, p.z)
	end
	local pad = st.w / 2 + 6
	local i0, i1 = math.floor((x0 - pad - X0) / CELL), math.ceil((x1 + pad - X0) / CELL)
	local j0, j1 = math.floor((z0 - pad - Z0) / CELL), math.ceil((z1 + pad - Z0) / CELL)
	local half = st.w / 2
	for tj = j0, j1, 48 do
		for ti = i0, i1, 48 do
			local ti1, tj1 = math.min(ti + 47, i1), math.min(tj + 47, j1)
			local targets: { [number]: { slot: number?, top: number, lower: boolean } } = {}
			local lo, hi = math.huge, -math.huge
			for j = tj, tj1 do
				for i = ti, ti1 do
					local cx, cz = X0 + (i + 0.5) * CELL, Z0 + (j + 0.5) * CELL
					local n, lat, lon = nearest(list, cx, cz)
					local p = list[n]
					if math.abs(lon) > 1.2 and (n == 1 or n == #list) then
						continue
					end
					if p.cobble and math.abs(lat) <= half + 0.5 then
						local top = -math.huge
						-- a fine grid, so the narrow kerbs and gutters of the buried lane are caught too
						for oz = -2, 2 do
							for ox = -2, 2 do
								top = math.max(top, solidTop(cx + ox * 0.95, cz + oz * 0.95) or -math.huge)
							end
						end
						if top > -math.huge then
							targets[(i - ti) * 1000 + (j - tj)] =
								{ slot = STREET_SLOT, top = top + LIFT, lower = false }
							lo, hi = math.min(lo, top), math.max(hi, top)
						end
					elseif not p.cobble and math.abs(lat) <= half - 1.5 then
						local f = height(cx, cz, floorRay)
						local ter = height(cx, cz, terrainRay)
						-- terrain standing well above the flags is something else's ground (steps, a lawn bank)
						if f and (not ter or ter < f + 1.5) then
							targets[(i - ti) * 1000 + (j - tj)] = { slot = nil, top = f - 0.8, lower = true }
							lo, hi = math.min(lo, f), math.max(hi, f)
						end
					end
				end
			end
			if lo == math.huge then
				continue
			end
			local y0 = math.floor((lo - 24) / 4) * 4
			local y1 = math.ceil((hi + 12) / 4) * 4
			local region = Region3.new(
				Vector3.new(X0 + ti * CELL, y0, Z0 + tj * CELL),
				Vector3.new(X0 + (ti1 + 1) * CELL, y1, Z0 + (tj1 + 1) * CELL)
			)
			local v = t:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" }) :: any
			local mi, occ = v.SolidMaterialIndex, v.SolidOccupancy
			for x = 1, v.Size.X do
				for z = 1, v.Size.Z do
					local g = targets[(x - 1) * 1000 + (z - 1)]
					if not g then
						continue
					end
					-- a voxel's surface renders half a voxel above its occupancy level
					local level = g.top - 2
					local slot = g.slot
					if not slot then
						for yy = v.Size.Y, 1, -1 do
							if occ[x][yy][z] > 0 then
								slot = mi[x][yy][z]
								break
							end
						end
					end
					for yy = 1, v.Size.Y do
						local vy = y0 + (yy - 1) * 4
						local m = mi[x][yy][z]
						if m ~= 0 and not ASTER_SLOTS[m] then
							continue
						end
						if vy >= level then
							if g.lower or m == 0 or ASTER_SLOTS[m] then
								mi[x][yy][z] = 0
								occ[x][yy][z] = 0
							end
						elseif vy + 4 <= level then
							if not g.lower then
								mi[x][yy][z] = slot
								occ[x][yy][z] = 1
							end
						else
							local o = math.max(0.15, (level - vy) / 4)
							if g.lower then
								if m ~= 0 then
									occ[x][yy][z] = math.min(occ[x][yy][z], o)
								end
							else
								mi[x][yy][z] = slot
								occ[x][yy][z] = o
							end
						end
					end
				end
			end
			t:WriteVoxelChannels(region, 4, { SolidMaterialIndex = mi, SolidOccupancy = occ })
			task.wait()
		end
	end
end

-- two staggered rows of cut kerb stones across the street at a change of paving; each stone sits just clear of the
-- highest surface under it
local function band(parent: Instance, st: any, list: { Station }, at: number, toward: number, rng: Random)
	local p = list[math.clamp(at, 1, #list)]
	local right = Vector3.new(-p.uz, 0, p.ux)
	local fwd = Vector3.new(p.ux, 0, p.uz) * toward
	local span = st.w + 2
	local model = Instance.new("Model")
	model.Name = "Band_" .. string.gsub(st.name, " ", "") .. "_" .. at
	for row = 0, 1 do
		local depth = BAND / 2
		local along = (row - 0.5) * depth
		local stagger = row * 1.2
		local u = -span / 2 - stagger
		while u < span / 2 do
			local w = rng:NextNumber(2.2, 3.1)
			local a, b = math.max(u, -span / 2), math.min(u + w, span / 2)
			u += w
			if b - a < 0.8 then
				continue
			end
			local mid = (a + b) / 2
			local c = Vector3.new(p.x, 0, p.z) + right * mid + fwd * along
			local top = -math.huge
			for _, o in { { 0, 0 }, { -0.45, -0.45 }, { 0.45, -0.45 }, { -0.45, 0.45 }, { 0.45, 0.45 } } do
				local q = c + right * (b - a) * o[1] + fwd * depth * o[2]
				top =
					math.max(top, solidTop(q.X, q.Z) or -math.huge, (height(q.X, q.Z, terrainRay) or -math.huge) - 0.05)
			end
			if top == -math.huge then
				continue
			end
			local stone = Instance.new("Part")
			stone.Name = "Sett"
			stone.Anchored = true
			stone.CanTouch = false
			stone.Material = Enum.Material.Pavement
			stone.Color = SETT[rng:NextInteger(1, #SETT)]
			stone.TopSurface = Enum.SurfaceType.Smooth
			stone.BottomSurface = Enum.SurfaceType.Smooth
			stone.Size = Vector3.new(b - a - 0.12, 2.4, depth - 0.12)
			stone.CFrame = CFrame.lookAt(c, c + fwd) + Vector3.new(0, top + 0.15 - 1.2, 0)
			stone.Parent = model
		end
	end
	model.Parent = parent
end

local function inside(poly: { any }, x: number, z: number): boolean
	local hit = false
	local j = #poly
	for i = 1, #poly do
		local a, b = poly[i], poly[j]
		if (a[2] > z) ~= (b[2] > z) and x < (b[1] - a[1]) * (z - a[2]) / (b[2] - a[2]) + a[1] then
			hit = not hit
		end
		j = i
	end
	return hit
end

-- terrain left poking through a flagged square in blotches; a square that is mostly terrain paving is left alone
local function square(area: any): (number, number)
	local poly = area.poly
	local x0, z0, x1, z1 = math.huge, math.huge, -math.huge, -math.huge
	for _, q in poly do
		x0, z0, x1, z1 = math.min(x0, q[1]), math.min(z0, q[2]), math.max(x1, q[1]), math.max(z1, q[2])
	end
	local i0, i1 = math.floor((x0 - X0) / CELL), math.ceil((x1 - X0) / CELL)
	local j0, j1 = math.floor((z0 - Z0) / CELL), math.ceil((z1 - Z0) / CELL)
	local cells: { [number]: number } = {}
	local total, shown = 0, 0
	for j = j0, j1 do
		for i = i0, i1 do
			local cx, cz = X0 + (i + 0.5) * CELL, Z0 + (j + 0.5) * CELL
			if not inside(poly, cx, cz) then
				continue
			end
			local f = height(cx, cz, floorRay)
			if not f then
				continue
			end
			local edge = false
			for _, o in { { 3, 0 }, { -3, 0 }, { 0, 3 }, { 0, -3 } } do
				if not height(cx + o[1], cz + o[2], floorRay) then
					edge = true
				end
			end
			if edge then
				continue
			end
			total += 1
			local ter = height(cx, cz, terrainRay)
			if ter and ter > f - 0.05 then
				shown += 1
				if ter < f + 3.5 then
					cells[i * 100000 + j] = f
				end
			end
		end
	end
	if total == 0 or shown / total > 0.35 then
		return 0, total
	end
	local t = workspace.Terrain
	local lowered = 0
	for tj = j0, j1, 48 do
		for ti = i0, i1, 48 do
			local ti1, tj1 = math.min(ti + 47, i1), math.min(tj + 47, j1)
			local lo, hi = math.huge, -math.huge
			for j = tj, tj1 do
				for i = ti, ti1 do
					local f = cells[i * 100000 + j]
					if f then
						lo, hi = math.min(lo, f), math.max(hi, f)
					end
				end
			end
			if lo == math.huge then
				continue
			end
			local y0 = math.floor((lo - 24) / 4) * 4
			local y1 = math.ceil((hi + 12) / 4) * 4
			local region = Region3.new(
				Vector3.new(X0 + ti * CELL, y0, Z0 + tj * CELL),
				Vector3.new(X0 + (ti1 + 1) * CELL, y1, Z0 + (tj1 + 1) * CELL)
			)
			local v = t:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" }) :: any
			local mi, occ = v.SolidMaterialIndex, v.SolidOccupancy
			for x = 1, v.Size.X do
				for z = 1, v.Size.Z do
					local f = cells[(ti + x - 1) * 100000 + (tj + z - 1)]
					if not f then
						continue
					end
					lowered += 1
					local level = f - 0.8 - 2
					for yy = 1, v.Size.Y do
						local vy = y0 + (yy - 1) * 4
						if mi[x][yy][z] == 0 then
							continue
						end
						if vy >= level then
							mi[x][yy][z] = 0
							occ[x][yy][z] = 0
						elseif vy + 4 > level then
							occ[x][yy][z] = math.min(occ[x][yy][z], math.max(0.15, (level - vy) / 4))
						end
					end
				end
			end
			t:WriteVoxelChannels(region, 4, { SolidMaterialIndex = mi, SolidOccupancy = occ })
			task.wait()
		end
	end
	return lowered, total
end

function AsterSeam.squares(): string
	setupRays()
	local out = {}
	for _, a in Plan.areas do
		if a.kind == "square" then
			local n, total = square(a)
			table.insert(out, string.format("%s %d/%d", a.name, n, total))
		end
	end
	return table.concat(out, "; ")
end

-- the voxel terrain is coarser than a tread, so it must stay below every flight or only the step ends show
function AsterSeam.stairs(): number
	setupRays()
	local CityPlots = require(game:GetService("ReplicatedStorage").Shared.Data.CityPlots) :: any
	local t = workspace.Terrain
	local cleared = 0
	for _, stair in CityPlots.foundation.stairs do
		-- the plan is in Blender axes: studio X is mirrored, studio Z is plan Y
		local a = Vector2.new(-stair.from[1], stair.from[2])
		local b = Vector2.new(-stair.to[1], stair.to[2])
		local dir = (b - a).Unit
		local len, half = (b - a).Magnitude, stair.width / 2 + 2
		local lo, hi = a:Min(b) - Vector2.one * (half + 4), a:Max(b) + Vector2.one * (half + 4)
		local top = math.max(stair.z_from, stair.z_to)
		local bottom = math.min(stair.z_from, stair.z_to)
		local region = Region3.new(Vector3.new(lo.X, bottom - 16, lo.Y), Vector3.new(hi.X, top + 24, hi.Y))
			:ExpandToGrid(4)
		local origin = region.CFrame.Position - region.Size / 2
		local v = t:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" }) :: any
		local mi, occ = v.SolidMaterialIndex, v.SolidOccupancy
		for x = 1, v.Size.X do
			for z = 1, v.Size.Z do
				local c = Vector2.new(origin.X + (x - 0.5) * 4, origin.Z + (z - 0.5) * 4)
				local along, across = (c - a):Dot(dir), math.abs((c - a):Cross(dir))
				if along < -2 or along > len + 2 or across > half then
					continue
				end
				local low: number? = nil
				for _, ox in { -1.6, 0, 1.6 } do
					for _, oz in { -1.6, 0, 1.6 } do
						local y = height(c.X + ox, c.Y + oz, floorRay)
						if y and y > bottom - 6 and y < top + 6 and (not low or y < low) then
							low = y
						end
					end
				end
				if not low then
					continue
				end
				local level = low - 3
				for y = 1, v.Size.Y do
					local vy = origin.Y + (y - 1) * 4
					if mi[x][y][z] == 0 or vy + 4 <= level then
						continue
					end
					local keep = math.min(occ[x][y][z], (level - vy) / 4)
					if keep < 0.15 then
						mi[x][y][z], occ[x][y][z] = 0, 0
					else
						occ[x][y][z] = keep
					end
					cleared += 1
				end
			end
		end
		t:WriteVoxelChannels(region, 4, { SolidMaterialIndex = mi, SolidOccupancy = occ })
		task.wait()
	end
	return cleared
end

function AsterSeam.backup(): string
	local old = ServerStorage:FindFirstChild("HomelandOld") or Instance.new("Folder")
	old.Name = "HomelandOld"
	old.Parent = ServerStorage
	local n = 1
	while old:FindFirstChild("AsterSeamTerrainV" .. n) do
		n += 1
	end
	local region = Region3int16.new(Vector3int16.new(-420, 4, -98), Vector3int16.new(-420 + 737, 66, -98 + 232))
	local copy = workspace.Terrain:CopyRegion(region)
	copy.Name = "AsterSeamTerrainV" .. n
	copy.Parent = old
	return copy.Name
end

function AsterSeam.build(force: boolean?): { bands: number, stones: number }
	-- superseded by AsterPaving: retopo() raises terrain over the laid stone and the sett bands double the paving
	assert(
		force or not workspace:FindFirstChild("AsterPaving"),
		"AsterSeam is superseded by AsterPaving; use AsterRebuild.run() (pass force to build it anyway)"
	)
	local plan = AsterSeam.plan()
	local old = workspace:FindFirstChild("AsterSeam")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Model")
	root.Name = "AsterSeam"
	local rng = Random.new(720)
	local bands = 0
	for _, e in plan do
		retopo(e.street, e.list)
		for n = 2, #e.runs do
			local r = e.runs[n]
			local prev = e.runs[n - 1]
			-- the band lies mostly on the flag side of the change, where the terrain edge frays
			if r.cobble then
				band(root, e.street, e.list, r.a - 2, 1, rng)
			else
				band(root, e.street, e.list, prev.b + 2, -1, rng)
			end
			bands += 1
		end
		task.wait()
	end
	root.Parent = workspace
	local stones = 0
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			stones += 1
		end
	end
	AsterSeam.stairs()
	return { bands = bands, stones = stones }
end

return AsterSeam
