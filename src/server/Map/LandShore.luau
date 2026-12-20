--!strict
-- Shorelines and ground variety for the homelands, by repainting terrain slots only (no height changes, so streets,
-- docks and buildings stay where they are). A band of pebbles and wet sand follows every waterline, the shallow bed
-- near land is sand and pebble instead of grass or dirt, and wide flat lawns get soft patches of a second grass.
-- Run from Studio: require(LandShore).run("Moon") (or "Elder", "Forge"). backup(home) first.
local LandShore = {}

local terrain = workspace.Terrain
local STEP = 4
local CHUNK = 32
local Y0, Y1 = -32, 48

local LandFalls = require(script.Parent.LandFalls) :: any

LandShore.AREA = {
	Moon = { 735, 2915, 3871, 5785 },
	Elder = { -6808, -1290, -4354, 1289 },
	Forge = { 961, -5817, 3752, -2986 },
}

type Rule = {
	soft: { [number]: boolean },
	edge: { number },
	bank: { number },
	bed: { number },
	lawnFrom: { [number]: boolean }?,
	lawn: { number }?,
	bankTop: number,
}

local S = LandFalls.SLOT
local RULES: { [string]: Rule } = {
	Moon = {
		-- default grass, leafy grass, ground, mud and Moonmere moss
		soft = { [2] = true, [19] = true, [14] = true, [12] = true, [43] = true, [6] = true },
		edge = { S.moonPebble, S.moonPebble, 42 },
		bank = { S.moonSand, S.moonPebble },
		bed = { S.moonSand, S.moonSand, S.moonPebble },
		lawnFrom = { [2] = true },
		lawn = { 19, 43 },
		bankTop = 7,
	},
	Elder = {
		soft = { [27] = true, [28] = true, [29] = true, [37] = true, [38] = true, [2] = true, [19] = true, [14] = true },
		edge = { 35, 35, 34 },
		bank = { 34, 36 },
		bed = { 34, 34, 35 },
		bankTop = 6,
	},
	Forge = {
		soft = { [14] = true, [25] = true, [47] = true, [2] = true, [12] = true },
		edge = { 13, 46, 13 },
		bank = { 13, 47 },
		bed = { 13, 13, 46 },
		bankTop = 6,
	},
}

local function pick(list: { number }, x: number, z: number, seed: number): number
	local n = math.noise(x / 13, z / 13, seed) * 0.5 + 0.5 + math.noise(x / 4.5, z / 4.5, seed + 3) * 0.25
	local i = math.clamp(math.floor(n * #list) + 1, 1, #list)
	return list[i]
end

local function region(x0: number, z0: number, nx: number, nz: number): Region3
	return Region3.new(Vector3.new(x0, Y0, z0), Vector3.new(x0 + nx * STEP, Y1, z0 + nz * STEP))
end

function LandShore.backup(home: string, version: number): string
	local a = LandShore.AREA[home]
	local old = game:GetService("ServerStorage"):WaitForChild("HomelandOld")
	local name = "Land" .. home .. "ShoreTerrainV" .. version
	assert(not old:FindFirstChild(name), "backup exists: " .. name)
	local lo = Vector3int16.new(math.floor(a[1] / STEP), Y0 // STEP, math.floor(a[2] / STEP))
	local hi = Vector3int16.new(math.ceil(a[3] / STEP), Y1 // STEP, math.ceil(a[4] / STEP))
	local copy = terrain:CopyRegion(Region3int16.new(lo, hi))
	copy.Name = name
	copy:SetAttribute("CornerCells", Vector3.new(lo.X, lo.Y, lo.Z))
	copy.Parent = old
	return name .. " " .. tostring(copy.SizeInCells)
end

function LandShore.run(home: string, opts: { lawn: boolean? }?): string
	LandFalls.slots()
	local rule = RULES[home]
	local a = LandShore.AREA[home]
	local x0 = math.floor(a[1] / STEP) * STEP
	local z0 = math.floor(a[2] / STEP) * STEP
	local W = math.ceil((a[3] - x0) / STEP)
	local D = math.ceil((a[4] - z0) / STEP)
	-- pass 1: per column, the top solid voxel inside the window and whether water stands over it
	local top: { [number]: number } = {}
	local wet: { [number]: boolean } = {}
	local function key(i: number, k: number): number
		return i * 100000 + k
	end
	for ci = 0, W - 1, CHUNK do
		for ck = 0, D - 1, CHUNK do
			local nx, nz = math.min(CHUNK, W - ci), math.min(CHUNK, D - ck)
			local ch = terrain:ReadVoxelChannels(
				region(x0 + ci * STEP, z0 + ck * STEP, nx, nz),
				STEP,
				{ "SolidOccupancy", "LiquidOccupancy" }
			) :: any
			local occ, liq = ch.SolidOccupancy, ch.LiquidOccupancy
			local ny = #occ[1]
			for i = 1, nx do
				for k = 1, nz do
					local t = 0
					for y = ny, 1, -1 do
						if occ[i][y][k] > 0.45 then
							t = y
							break
						end
					end
					local w = false
					for y = t + 1, ny do
						if liq[i][y][k] > 0.3 then
							w = true
							break
						end
					end
					local id = key(ci + i, ck + k)
					top[id] = t
					wet[id] = w
				end
			end
		end
		task.wait()
	end
	-- pass 2: distance in columns to the waterline (land side) and to land (water side), capped at 6
	local CAP = 6
	local dist: { [number]: number } = {}
	local frontier = {}
	for i = 1, W do
		for k = 1, D do
			local id = key(i, k)
			local w = wet[id]
			for _, d in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
				local nid = key(i + d[1], k + d[2])
				if wet[nid] ~= nil and wet[nid] ~= w then
					dist[id] = 1
					table.insert(frontier, { i, k })
					break
				end
			end
		end
	end
	for step = 2, CAP do
		local nextF = {}
		for _, c in frontier do
			local w = wet[key(c[1], c[2])]
			for _, d in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
				local i, k = c[1] + d[1], c[2] + d[2]
				local nid = key(i, k)
				if wet[nid] == w and dist[nid] == nil then
					dist[nid] = step
					table.insert(nextF, { i, k })
				end
			end
		end
		frontier = nextF
	end
	task.wait()
	-- pass 3: paint
	local counts = { edge = 0, bank = 0, bed = 0, lawn = 0 }
	local waterLevel = (0 - Y0) / STEP
	for ci = 0, W - 1, CHUNK do
		for ck = 0, D - 1, CHUNK do
			local nx, nz = math.min(CHUNK, W - ci), math.min(CHUNK, D - ck)
			local r = region(x0 + ci * STEP, z0 + ck * STEP, nx, nz)
			local ch = terrain:ReadVoxelChannels(r, STEP, { "SolidOccupancy", "SolidMaterialIndex" }) :: any
			local mat = ch.SolidMaterialIndex
			local changed = false
			for i = 1, nx do
				for k = 1, nz do
					local id = key(ci + i, ck + k)
					local t = top[id]
					if t and t > 0 then
						local wx, wz = x0 + (ci + i - 0.5) * STEP, z0 + (ck + k - 0.5) * STEP
						local d = dist[id]
						local jitter = math.noise(wx / 23, wz / 23, 4.2) * 1.6
						local list: { number }? = nil
						local depth = 2
						if wet[id] then
							if d and d + jitter <= 5 then
								list = rule.bed
								counts.bed += 1
							end
						elseif d and t <= waterLevel + rule.bankTop then
							if d + jitter <= 2.3 then
								list = rule.edge
								-- deep enough that the low bank face under the lip is pebble too, not a dirt stripe
								depth = 4
								counts.edge += 1
							elseif d + jitter <= 4.2 then
								list = rule.bank
								depth = 2
								counts.bank += 1
							end
						end
						if
							not list
							and rule.lawn
							and (opts == nil or opts.lawn ~= false)
							and not wet[id]
							and rule.lawnFrom
							and rule.lawnFrom[mat[i][t][k]]
						then
							local n = math.noise(wx / 70, wz / 70, 9.1) + math.noise(wx / 19, wz / 19, 2.7) * 0.35
							if n > 0.18 then
								list = rule.lawn
								depth = 1
								counts.lawn += 1
							end
						end
						if list then
							for y = t, math.max(t - depth + 1, 1), -1 do
								if rule.soft[mat[i][y][k]] then
									mat[i][y][k] = pick(list, wx, wz, y * 0.37)
									changed = true
								end
							end
						end
					end
				end
			end
			if changed then
				terrain:WriteVoxelChannels(r, STEP, { SolidMaterialIndex = mat })
			end
		end
		task.wait()
	end
	return string.format(
		"%s: edge %d, bank %d, bed %d, lawn %d columns",
		home,
		counts.edge,
		counts.bank,
		counts.bed,
		counts.lawn
	)
end

-- Cliff and slope variety inside a box: steep faces get horizontal strata of two or three rock slots, gentler
-- shoulders get moss, so a mountain side is not one flat grey sheet. Only the listed source slots change.
type CliffRule = { from: { [number]: boolean }, strata: { number }, shoulder: { number }, shoulderMix: number }
local CLIFF: { [string]: CliffRule } = {
	Moon = { from = { [3] = true, [8] = true }, strata = { 8, 3, 42, 8 }, shoulder = { 43, 19 }, shoulderMix = 0.15 },
	-- Elderwood cliffs already use its own green-grey slots; they get the same banding plus a dark wet stratum
	Elder = {
		from = { [3] = true, [8] = true, [32] = true, [33] = true },
		strata = { 33, 32, 33, 51 },
		shoulder = { 28, 33 },
		shoulderMix = -0.1,
	},
}

LandShore.CLIFF_BOX = {
	MoonFace = { home = "Moon", box = { 3150, 3500, 3871, 4900 }, y1 = 420 },
	ElderSouth = { home = "Elder", box = { -6808, -1290, -4354, -980 }, y1 = 260 },
	ElderWest = { home = "Elder", box = { -6808, -980, -6450, 1289 }, y1 = 260 },
}

function LandShore.backupBox(name: string): string
	local b = LandShore.CLIFF_BOX[name]
	local old = game:GetService("ServerStorage"):WaitForChild("HomelandOld")
	local tag = "Land" .. name .. "TerrainV1"
	assert(not old:FindFirstChild(tag), "backup exists: " .. tag)
	local lo = Vector3int16.new(math.floor(b.box[1] / STEP), Y0 // STEP, math.floor(b.box[2] / STEP))
	local hi = Vector3int16.new(math.ceil(b.box[3] / STEP), math.ceil(b.y1 / STEP), math.ceil(b.box[4] / STEP))
	local copy = terrain:CopyRegion(Region3int16.new(lo, hi))
	copy.Name = tag
	copy:SetAttribute("CornerCells", Vector3.new(lo.X, lo.Y, lo.Z))
	copy.Parent = old
	return tag .. " " .. tostring(copy.SizeInCells)
end

function LandShore.cliffs(name: string): string
	local b = LandShore.CLIFF_BOX[name]
	local rule = CLIFF[b.home]
	local x0 = math.floor(b.box[1] / STEP) * STEP
	local z0 = math.floor(b.box[2] / STEP) * STEP
	local W = math.ceil((b.box[3] - x0) / STEP)
	local D = math.ceil((b.box[4] - z0) / STEP)
	local top: { [number]: number } = {}
	local function key(i: number, k: number): number
		return i * 100000 + k
	end
	local function box(ci: number, ck: number, nx: number, nz: number): Region3
		return Region3.new(
			Vector3.new(x0 + ci * STEP, Y0, z0 + ck * STEP),
			Vector3.new(x0 + (ci + nx) * STEP, math.ceil(b.y1 / STEP) * STEP, z0 + (ck + nz) * STEP)
		)
	end
	for ci = 0, W - 1, CHUNK do
		for ck = 0, D - 1, CHUNK do
			local nx, nz = math.min(CHUNK, W - ci), math.min(CHUNK, D - ck)
			local ch = terrain:ReadVoxelChannels(box(ci, ck, nx, nz), STEP, { "SolidOccupancy" }) :: any
			local occ = ch.SolidOccupancy
			local ny = #occ[1]
			for i = 1, nx do
				for k = 1, nz do
					local t = 0
					for y = ny, 1, -1 do
						if occ[i][y][k] > 0.45 then
							t = y
							break
						end
					end
					top[key(ci + i, ck + k)] = t
				end
			end
		end
		task.wait()
	end
	local n = { steep = 0, shoulder = 0 }
	for ci = 0, W - 1, CHUNK do
		for ck = 0, D - 1, CHUNK do
			local nx, nz = math.min(CHUNK, W - ci), math.min(CHUNK, D - ck)
			local r = box(ci, ck, nx, nz)
			local ch = terrain:ReadVoxelChannels(r, STEP, { "SolidOccupancy", "SolidMaterialIndex" }) :: any
			local occ, mat = ch.SolidOccupancy, ch.SolidMaterialIndex
			local ny = #occ[1]
			local changed = false
			for i = 1, nx do
				for k = 1, nz do
					local gi, gk = ci + i, ck + k
					local t = top[key(gi, gk)]
					if t and t > 1 and t < ny then
						local h = function(di: number, dk: number): number
							return top[key(gi + di, gk + dk)] or t
						end
						-- rise in voxels per voxel across the column, the steepest of the two axes
						local slope = math.max(math.abs(h(1, 0) - h(-1, 0)), math.abs(h(0, 1) - h(0, -1))) / 2
						local wx, wz = x0 + (gi - 0.5) * STEP, z0 + (gk - 0.5) * STEP
						-- a steep column exposes several voxels of face, so paint down to the lowest neighbour
						local low = math.min(h(1, 0), h(-1, 0), h(0, 1), h(0, -1), t - 1)
						for y = t, math.max(low, 1), -1 do
							if occ[i][y][k] > 0 and rule.from[mat[i][y][k]] then
								local wy = Y0 + (y - 0.5) * STEP
								if slope >= 1.1 then
									local band = math.noise(wx / 60, wy / 7, wz / 60) * 0.5
										+ 0.5
										+ math.noise(wx / 9, wy / 9, wz / 9) * 0.15
									mat[i][y][k] =
										rule.strata[math.clamp(math.floor(band * #rule.strata) + 1, 1, #rule.strata)]
									n.steep += 1
									changed = true
								elseif slope >= 0.35 and y == t then
									local m = math.noise(wx / 34, wz / 34, 5.5) + math.noise(wx / 8, wz / 8, 1.1) * 0.3
									if m > rule.shoulderMix then
										mat[i][y][k] = rule.shoulder[if m > rule.shoulderMix + 0.35 then 2 else 1]
										n.shoulder += 1
										changed = true
									end
								end
							end
						end
					end
				end
			end
			if changed then
				terrain:WriteVoxelChannels(r, STEP, { SolidMaterialIndex = mat })
			end
		end
		task.wait()
	end
	return string.format("%s: steep voxels %d, shoulder columns %d", name, n.steep, n.shoulder)
end

-- Footpaths from a spot (a waterfall pool) to the nearest street cell, found by a grid search that walks round
-- trees, rocks and walls and refuses steps a player could not climb.
local PATH: { [string]: { street: { [number]: boolean }, slot: number, soft: { [number]: boolean } } } = {
	Moon = { street = { [40] = true, [41] = true }, slot = 50, soft = RULES.Moon.soft },
	Elder = { street = { [31] = true, [30] = true }, slot = 30, soft = RULES.Elder.soft },
}
local TERRAIN_ONLY = RaycastParams.new()
TERRAIN_ONLY.FilterType = Enum.RaycastFilterType.Include
TERRAIN_ONLY.FilterDescendantsInstances = { terrain }

local function ground(x: number, z: number): number?
	local hit = workspace:Raycast(Vector3.new(x, 900, z), Vector3.new(0, -1000, 0), TERRAIN_ONLY)
	return if hit then hit.Position.Y else nil
end

function LandShore.path(home: string, from: Vector3, reach: number?): string
	local rule = PATH[home]
	local R = reach or 220
	local x0, z0 = math.floor((from.X - R) / STEP) * STEP, math.floor((from.Z - R) / STEP) * STEP
	local n = math.ceil(2 * R / STEP)
	local lo, hi = math.floor((from.Y - 60) / STEP) * STEP, math.ceil((from.Y + 80) / STEP) * STEP
	local r = Region3.new(Vector3.new(x0, lo, z0), Vector3.new(x0 + n * STEP, hi, z0 + n * STEP))
	local ch = terrain:ReadVoxelChannels(r, STEP, { "SolidOccupancy", "SolidMaterialIndex" }) :: any
	local occ, mat = ch.SolidOccupancy, ch.SolidMaterialIndex
	local targets = {}
	for i = 1, #occ do
		for k = 1, #occ[1][1] do
			for y = #occ[1], 1, -1 do
				if occ[i][y][k] > 0.45 then
					if rule.street[mat[i][y][k]] then
						local p = Vector3.new(x0 + (i - 0.5) * STEP, lo + y * STEP, z0 + (k - 0.5) * STEP)
						table.insert(targets, { p = p, d = Vector2.new(p.X - from.X, p.Z - from.Z).Magnitude })
					end
					break
				end
			end
		end
	end
	table.sort(targets, function(a, b)
		return a.d < b.d
	end)
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = { terrain, workspace:FindFirstChild("LandFalls") or terrain }
	-- grid search: 4-stud cells, blocked by solid parts at body height, steps of more than 3 studs refused
	local goal: { [number]: boolean } = {}
	for _, t in targets do
		local gi, gk = math.floor((t.p.X - x0) / STEP) + 1, math.floor((t.p.Z - z0) / STEP) + 1
		goal[gi * 1000 + gk] = true
	end
	local height: { [number]: number | false } = {}
	local function cellY(i: number, k: number): number | false
		local id = i * 1000 + k
		local v = height[id]
		if v == nil then
			local cx, cz = x0 + (i - 0.5) * STEP, z0 + (k - 0.5) * STEP
			local y = ground(cx, cz)
			v = false
			if y then
				local clear = true
				for _, part in workspace:GetPartBoundsInBox(CFrame.new(cx, y + 4.5, cz), Vector3.new(3.6, 6, 3.6), op) do
					if part.CanCollide then
						clear = false
						break
					end
				end
				if clear then
					v = y
				end
			end
			height[id] = v
		end
		return v :: number | false
	end
	local si, sk = math.floor((from.X - x0) / STEP) + 1, math.floor((from.Z - z0) / STEP) + 1
	local startId = si * 1000 + sk
	local cost: { [number]: number } = { [startId] = 0 }
	local back: { [number]: number } = {}
	local open = { { si, sk, 0 } }
	local found: number? = nil
	local pops = 0
	local DIRS = {
		{ 1, 0, 1 },
		{ -1, 0, 1 },
		{ 0, 1, 1 },
		{ 0, -1, 1 },
		{ 1, 1, 1.41 },
		{ -1, 1, 1.41 },
		{ 1, -1, 1.41 },
		{ -1, -1, 1.41 },
	}
	while #open > 0 do
		local bi = 1
		for q = 2, #open do
			if open[q][3] < open[bi][3] then
				bi = q
			end
		end
		local cur = open[bi]
		open[bi] = open[#open]
		open[#open] = nil
		local ci, ck, cc = cur[1], cur[2], cur[3]
		local cid = ci * 1000 + ck
		if cc <= (cost[cid] or math.huge) then
			if goal[cid] and cc > 3 then
				found = cid
				break
			end
			pops += 1
			if pops % 400 == 0 then
				task.wait()
			end
			if pops > 9000 then
				break
			end
			local cy = cellY(ci, ck)
			if cy or cid == startId then
				local here: number = if cy then cy else from.Y
				for _, d in DIRS do
					local ni, nk = ci + d[1], ck + d[2]
					if ni >= 1 and nk >= 1 and ni <= n and nk <= n then
						local ny = cellY(ni, nk)
						if ny and math.abs(ny - here) <= 3 * d[3] then
							local nid = ni * 1000 + nk
							local nc = cc + d[3] + math.abs(ny - here) * 0.6
							if nc < (cost[nid] or math.huge) then
								cost[nid] = nc
								back[nid] = cid
								table.insert(open, { ni, nk, nc })
							end
						end
					end
				end
			end
		end
	end
	local chosen: { Vector3 }? = nil
	if found then
		local line = {}
		local id: number? = found
		while id do
			local i, k = id // 1000, id % 1000
			local y = height[id]
			table.insert(line, 1, Vector3.new(x0 + (i - 0.5) * STEP, if y then y else from.Y, z0 + (k - 0.5) * STEP))
			id = back[id]
		end
		chosen = line
	end
	if not chosen then
		return string.format(
			"%s path from (%.0f, %.0f): no route to any of %d street cells",
			home,
			from.X,
			from.Z,
			#targets
		)
	end
	-- paint: every soft top voxel within a wobbling half width of the line
	local plo, phi = chosen[1], chosen[1]
	for _, p in chosen do
		plo, phi = plo:Min(p), phi:Max(p)
	end
	local pr = Region3.new(
		Vector3.new(
			math.floor((plo.X - 8) / STEP) * STEP,
			math.floor((plo.Y - 8) / STEP) * STEP,
			math.floor((plo.Z - 8) / STEP) * STEP
		),
		Vector3.new(
			math.ceil((phi.X + 8) / STEP) * STEP,
			math.ceil((phi.Y + 6) / STEP) * STEP,
			math.ceil((phi.Z + 8) / STEP) * STEP
		)
	)
	local pc = terrain:ReadVoxelChannels(pr, STEP, { "SolidOccupancy", "SolidMaterialIndex" }) :: any
	local po, pm = pc.SolidOccupancy, pc.SolidMaterialIndex
	local corner = pr.CFrame.Position - pr.Size / 2
	local painted = 0
	for i = 1, #po do
		for k = 1, #po[1][1] do
			local cx, cz = corner.X + (i - 0.5) * STEP, corner.Z + (k - 0.5) * STEP
			local best = math.huge
			for s = 1, #chosen - 1 do
				local a, b = Vector2.new(chosen[s].X, chosen[s].Z), Vector2.new(chosen[s + 1].X, chosen[s + 1].Z)
				local ab = b - a
				local tt = math.clamp((Vector2.new(cx, cz) - a):Dot(ab) / math.max(ab:Dot(ab), 1e-3), 0, 1)
				best = math.min(best, (a + ab * tt - Vector2.new(cx, cz)).Magnitude)
			end
			if best < 3.2 + math.noise(cx / 11, cz / 11, 3.3) * 1.6 then
				for y = #po[1], 1, -1 do
					if po[i][y][k] > 0.45 then
						if rule.soft[pm[i][y][k]] then
							pm[i][y][k] = rule.slot
							painted += 1
						end
						break
					end
				end
			end
		end
	end
	terrain:WriteVoxelChannels(pr, STEP, { SolidMaterialIndex = pm })
	local last = chosen[#chosen]
	return string.format(
		"%s path from (%.0f, %.0f, %.0f) to (%.0f, %.0f, %.0f), %d studs, %d columns painted",
		home,
		from.X,
		from.Y,
		from.Z,
		last.X,
		last.Y,
		last.Z,
		#chosen * 4,
		painted
	)
end

-- Bare dirt patches: top voxels of the listed slots on gentle ground become the homeland's grass and moss, keeping
-- about a third as small irregular dirt patches so the ground still varies. Steep faces and wet columns are left.
local PATCH: { [string]: { from: { [number]: boolean }, to: { number }, y1: number } } = {
	Elder = { from = { [29] = true, [38] = true }, to = { 27, 28, 37, 27 }, y1 = 260 },
	Moon = { from = { [14] = true }, to = { 2, 19, 43, 2 }, y1 = 200 },
}

function LandShore.backupFull(home: string): string
	local a = LandShore.AREA[home]
	local cfg = PATCH[home]
	local old = game:GetService("ServerStorage"):WaitForChild("HomelandOld")
	local tag = "Land" .. home .. "PatchTerrainV1"
	assert(not old:FindFirstChild(tag), "backup exists: " .. tag)
	local lo = Vector3int16.new(math.floor(a[1] / STEP), Y0 // STEP, math.floor(a[2] / STEP))
	local hi = Vector3int16.new(math.ceil(a[3] / STEP), math.ceil(cfg.y1 / STEP), math.ceil(a[4] / STEP))
	local copy = terrain:CopyRegion(Region3int16.new(lo, hi))
	copy.Name = tag
	copy:SetAttribute("CornerCells", Vector3.new(lo.X, lo.Y, lo.Z))
	copy.Parent = old
	return tag .. " " .. tostring(copy.SizeInCells)
end

function LandShore.patches(home: string): string
	local cfg = PATCH[home]
	local a = LandShore.AREA[home]
	local x0 = math.floor(a[1] / STEP) * STEP
	local z0 = math.floor(a[2] / STEP) * STEP
	local W = math.ceil((a[3] - x0) / STEP)
	local D = math.ceil((a[4] - z0) / STEP)
	local yTop = math.ceil(cfg.y1 / STEP) * STEP
	local done, kept = 0, 0
	for ci = 0, W - 1, CHUNK do
		for ck = 0, D - 1, CHUNK do
			local nx, nz = math.min(CHUNK, W - ci), math.min(CHUNK, D - ck)
			local r = Region3.new(
				Vector3.new(x0 + ci * STEP, Y0, z0 + ck * STEP),
				Vector3.new(x0 + (ci + nx) * STEP, yTop, z0 + (ck + nz) * STEP)
			)
			local ch =
				terrain:ReadVoxelChannels(r, STEP, { "SolidOccupancy", "SolidMaterialIndex", "LiquidOccupancy" }) :: any
			local occ, mat, liq = ch.SolidOccupancy, ch.SolidMaterialIndex, ch.LiquidOccupancy
			local ny = #occ[1]
			local tops = table.create(nx * nz, 0)
			for i = 1, nx do
				for k = 1, nz do
					for y = ny, 1, -1 do
						if occ[i][y][k] > 0.45 then
							tops[(i - 1) * nz + k] = y
							break
						end
					end
				end
			end
			local changed = false
			for i = 1, nx do
				for k = 1, nz do
					local t = tops[(i - 1) * nz + k]
					if t > 0 and t < ny and liq[i][t + 1][k] < 0.1 and cfg.from[mat[i][t][k]] then
						local function h(di: number, dk: number): number
							local ii, kk = i + di, k + dk
							if ii < 1 or kk < 1 or ii > nx or kk > nz then
								return t
							end
							return tops[(ii - 1) * nz + kk]
						end
						local slope = math.max(math.abs(h(1, 0) - h(-1, 0)), math.abs(h(0, 1) - h(0, -1))) / 2
						if slope < 1 then
							local wx, wz = x0 + (ci + i - 0.5) * STEP, z0 + (ck + k - 0.5) * STEP
							local keep = math.noise(wx / 14, wz / 14, 6.6) + math.noise(wx / 5, wz / 5, 0.4) * 0.3
							if keep > 0.32 then
								kept += 1
							else
								local pick = math.noise(wx / 26, wz / 26, 8.8) * 0.5 + 0.5
								mat[i][t][k] = cfg.to[math.clamp(math.floor(pick * #cfg.to) + 1, 1, #cfg.to)]
								done += 1
								changed = true
							end
						end
					end
				end
			end
			if changed then
				terrain:WriteVoxelChannels(r, STEP, { SolidMaterialIndex = mat })
			end
		end
		task.wait()
	end
	return string.format("%s patches: %d columns greened, %d kept as dirt", home, done, kept)
end

return LandShore
