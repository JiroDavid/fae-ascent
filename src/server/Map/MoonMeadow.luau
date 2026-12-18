--!strict
-- Studio-only: Moonmere's lowland grass between the town, the shore and the mountain was left as wide
-- plain lawn with a few lone trees. This finds the open patches and dresses each with one natural
-- cluster (a grove, a boulder garden, a flower meadow or a reed bed by the water), using the
-- homeland's own tree, rock, bush, flower and reed pieces, so the palette stays blue-violet.
local MoonMeadow = {}

local TEMPLATES = {
	Sakura = "Trees",
	OakA = "Trees",
	OakB = "Trees",
	MPine = "Mountain",
	MPineB = "Mountain",
	RockA = "Shore",
	RockB = "Shore",
	RockC = "Shore",
	BushA = "Greenery",
	BushB = "Greenery",
	FlowersW = "Greenery",
	FlowersP = "Greenery",
	Reeds = "Shore",
}

local OPEN = 26
local SPACING = 76

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

function MoonMeadow.run(root: Instance, opts: any?): { [string]: number }
	local o = opts or {}
	local dry = o.dry == true
	local rng = Random.new(o.seed or 41817)
	local lo: Vector3 = o.lo or Vector3.new(1250, 0, 3440)
	local hi: Vector3 = o.hi or Vector3.new(3400, 0, 5560)
	local maxY: number = o.maxY or 34
	local open: number = o.open or OPEN
	local spacing: number = o.spacing or SPACING
	local margin: number = o.street or 28
	local terrain = workspace.Terrain
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { terrain }
	local stats = { samples = 0, open = 0, clusters = 0, pieces = 0, groves = 0, boulders = 0, meadows = 0, reeds = 0 }

	-- each kind is sized to the median of its kind already in the homeland, whichever copy is cloned
	local templates: { [string]: Model } = {}
	local typical: { [string]: number } = {}
	for name, folder in TEMPLATES do
		local f = root:FindFirstChild(folder)
		if not f then
			continue
		end
		local widths = {}
		for _, m in (f :: Instance):GetChildren() do
			if m.Name == name and m:IsA("Model") then
				templates[name] = templates[name] or m
				local _, sz = m:GetBoundingBox()
				table.insert(widths, math.max(sz.X, sz.Z))
			end
		end
		if #widths > 0 then
			table.sort(widths)
			typical[name] = widths[math.ceil(#widths / 2)]
		end
	end

	-- every standing thing and building, hashed on a coarse grid, so open ground is easy to find
	local CELL = 32
	local grid: { [number]: { { any } } } = {}
	local function key(x: number, z: number): number
		return (math.floor(x / CELL) + 3000) * 10000 + math.floor(z / CELL) + 3000
	end
	local function add(p: Vector3, r: number)
		local k = key(p.X, p.Z)
		local list = grid[k]
		if not list then
			list = {}
			grid[k] = list
		end
		table.insert(list, { p, r })
	end
	local scanned = 0
	for _, top in { root, workspace:FindFirstChild("MoonHarbour") } do
		if not top then
			continue
		end
		for _, m in (top :: Instance):GetDescendants() do
			if m:IsA("Model") and not (m.Parent :: Instance):IsA("Model") then
				scanned += 1
				if scanned % 1500 == 0 then
					task.wait()
				end
				local cf, sz = m:GetBoundingBox()
				if cf.X > lo.X - 60 and cf.X < hi.X + 60 and cf.Z > lo.Z - 60 and cf.Z < hi.Z + 60 then
					local folder = (m.Parent :: Instance).Name
					local r = math.max(sz.X, sz.Z) / 2
					if folder == "Houses" or folder == "Shopfronts" or folder == "Landmarks" or folder == "Stalls" or folder == "Buildings" then
						r += 14
					end
					add(cf.Position, r)
				end
			end
		end
	end
	local function clearance(p: Vector3): number
		local best = math.huge
		local cx, cz = math.floor(p.X / CELL), math.floor(p.Z / CELL)
		for dx = -3, 3 do
			for dz = -3, 3 do
				local list = grid[(cx + dx + 3000) * 10000 + cz + dz + 3000]
				if list then
					for _, e in list do
						local d = (flat(e[1]) - flat(p)).Magnitude - e[2]
						if d < best then
							best = d
						end
					end
				end
			end
		end
		return best
	end

	local function ground(x: number, z: number): RaycastResult?
		return workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -500, 0), rays)
	end
	-- streets and paths are cobble, the lake is water: keep a margin from both
	local function nearStreetOrWater(p: Vector3, r: number): (boolean, boolean)
		local street, water = false, false
		for a = 0, 7 do
			local ang = a / 8 * math.pi * 2
			for _, d in { r * 0.5, r } do
				local hit = ground(p.X + math.cos(ang) * d, p.Z + math.sin(ang) * d)
				if hit then
					if hit.Material == Enum.Material.Cobblestone or hit.Material == Enum.Material.Pavement then
						street = true
					elseif hit.Material == Enum.Material.Water then
						water = true
					end
				end
			end
		end
		return street, water
	end

	local folder: Instance? = nil
	if not dry then
		local f = root:FindFirstChild("Meadow")
		if not f then
			f = Instance.new("Folder")
			f.Name = "Meadow";
			(f :: Folder).Parent = root
		end
		folder = f
	end

	local function place(name: string, at: Vector3, scale: number, sink: number): boolean
		local t = templates[name]
		if not t then
			return false
		end
		local hit = ground(at.X, at.Z)
		if not hit or hit.Material == Enum.Material.Water or hit.Material == Enum.Material.Cobblestone or hit.Normal.Y < 0.75 then
			return false
		end
		if dry then
			stats.pieces += 1
			return true
		end
		local m = t:Clone()
		local _, tsz = m:GetBoundingBox()
		local fit = if typical[name] then typical[name] / math.max(tsz.X, tsz.Z, 0.1) else 1
		m:ScaleTo(m:GetScale() * scale * fit)
		local cf, sz = m:GetBoundingBox()
		local pivot = m:GetPivot()
		local baseOff = (cf.Position.Y - sz.Y / 2) - pivot.Position.Y
		local yaw = rng:NextNumber(0, math.pi * 2)
		m:PivotTo(CFrame.new(hit.Position.X, hit.Position.Y - baseOff - sink, hit.Position.Z) * CFrame.Angles(0, yaw, 0))
		m:SetAttribute("Meadow", true)
		m.Parent = folder
		add(hit.Position, math.max(sz.X, sz.Z) / 2)
		stats.pieces += 1
		return true
	end

	local function ring(c: Vector3, r0: number, r1: number): Vector3
		local a = rng:NextNumber(0, math.pi * 2)
		local d = rng:NextNumber(r0, r1)
		return c + Vector3.new(math.cos(a) * d, 0, math.sin(a) * d)
	end

	local centres: { Vector3 } = {}
	local function spaced(p: Vector3, gap: number): boolean
		for _, c in centres do
			if (flat(c) - flat(p)).Magnitude < gap then
				return false
			end
		end
		return true
	end

	local n = 0
	for x = lo.X, hi.X, 14 do
		for z = lo.Z, hi.Z, 14 do
			n += 1
			if n % 400 == 0 then
				task.wait()
			end
			local px, pz = x + rng:NextNumber(-5, 5), z + rng:NextNumber(-5, 5)
			local hit = ground(px, pz)
			if not hit then
				continue
			end
			local p = hit.Position
			if p.Y > maxY or p.Y < 2 or hit.Normal.Y < 0.9 then
				continue
			end
			if hit.Material ~= Enum.Material.Grass and hit.Material ~= Enum.Material.LeafyGrass then
				continue
			end
			stats.samples += 1
			-- woods gather where the broad noise is high and thin out to open meadow where it is low,
			-- so the clusters never read as an even scatter from the air
			local wood = math.noise(p.X / 260, p.Z / 260, 1.7) + 0.3 * math.noise(p.X / 90, p.Z / 90, 4.2)
			if wood < (o.wood or -0.12) then
				continue
			end
			if clearance(p) < open or not spaced(p, math.clamp(spacing - wood * 70, 40, 96)) then
				continue
			end
			local street, water = nearStreetOrWater(p, margin)
			if street then
				continue
			end
			stats.open += 1
			table.insert(centres, p)
			stats.clusters += 1
			local roll = math.noise(p.X / 160, p.Z / 160, 5.5) + rng:NextNumber(-0.35, 0.35)
			if water then
				stats.reeds += 1
				for _ = 1, rng:NextInteger(4, 7) do
					place("Reeds", ring(p, 2, 14), rng:NextNumber(0.8, 1.3), 0.3)
				end
				place(if rng:NextNumber() < 0.5 then "RockB" else "RockA", ring(p, 4, 12), rng:NextNumber(0.6, 1.0), 1.2)
				place("BushB", ring(p, 6, 14), rng:NextNumber(0.8, 1.1), 0.3)
			elseif roll > 0.2 then
				stats.groves += 1
				local kinds = if p.Y > 18 then { "MPine", "MPineB", "OakB", "MPine" } else { "OakA", "OakB", "Sakura", "MPineB", "OakB" }
				for _ = 1, rng:NextInteger(3, 6) do
					place(kinds[rng:NextInteger(1, #kinds)], ring(p, 0, 16), rng:NextNumber(0.75, 1.2), 0.6)
				end
				for _ = 1, rng:NextInteger(2, 4) do
					place(if rng:NextNumber() < 0.5 then "BushA" else "BushB", ring(p, 6, 20), rng:NextNumber(0.7, 1.2), 0.3)
				end
				place(({ "RockA", "RockB", "RockC" })[rng:NextInteger(1, 3)], ring(p, 8, 18), rng:NextNumber(0.5, 0.9), 1.0)
				for _ = 1, rng:NextInteger(2, 4) do
					place(if rng:NextNumber() < 0.6 then "FlowersW" else "FlowersP", ring(p, 10, 22), rng:NextNumber(0.9, 1.2), 0.1)
				end
			elseif roll > -0.25 then
				stats.boulders += 1
				for _ = 1, rng:NextInteger(2, 3) do
					place(({ "RockA", "RockB", "RockC" })[rng:NextInteger(1, 3)], ring(p, 0, 9), rng:NextNumber(0.6, 1.1), 1.3)
				end
				for _ = 1, rng:NextInteger(2, 4) do
					place(if rng:NextNumber() < 0.5 then "BushA" else "BushB", ring(p, 4, 13), rng:NextNumber(0.7, 1.1), 0.3)
				end
				place(if rng:NextNumber() < 0.5 then "MPineB" else "OakB", ring(p, 10, 16), rng:NextNumber(0.8, 1.1), 0.6)
				for _ = 1, 2 do
					place("FlowersW", ring(p, 3, 14), rng:NextNumber(0.9, 1.2), 0.1)
				end
			else
				stats.meadows += 1
				for _ = 1, rng:NextInteger(6, 10) do
					place(if rng:NextNumber() < 0.55 then "FlowersW" else "FlowersP", ring(p, 0, 18), rng:NextNumber(0.9, 1.3), 0.1)
				end
				place(if rng:NextNumber() < 0.5 then "Sakura" else "OakA", ring(p, 12, 20), rng:NextNumber(0.85, 1.15), 0.6)
				place("BushB", ring(p, 8, 18), rng:NextNumber(0.7, 1.0), 0.3)
			end
		end
	end
	return stats
end

return MoonMeadow
