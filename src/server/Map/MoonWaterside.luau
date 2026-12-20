--!strict
-- Moonmere's lake front below the town: log boardwalks on stilts, mooring posts with tied skiffs, fish traps and
-- two waterwheels, all plain parts on the moon palette. The shore line is found by scanning the terrain, and a piece
-- is only placed where it touches nothing but terrain, reeds and lilies (those are put aside under it).
local ServerStorage = game:GetService("ServerStorage")

local MoonWaterside = {}

local TIMBER = Color3.fromRGB(78, 56, 54)
local TIMBER_LIGHT = Color3.fromRGB(122, 90, 74)
local LOG = Color3.fromRGB(96, 76, 66)
local ROPE = Color3.fromRGB(190, 170, 136)
local WICKER = Color3.fromRGB(150, 118, 84)
local STONE = Color3.fromRGB(176, 170, 182)
local STONE_DARK = Color3.fromRGB(126, 122, 138)

local WATER_Y = 6.1
local DECK_Y = WATER_Y + 1.25

local terrain = workspace.Terrain
local rays = RaycastParams.new()
rays.FilterType = Enum.RaycastFilterType.Include
rays.FilterDescendantsInstances = { terrain }

local function part(parent: Instance, name: string, cf: CFrame, size: Vector3, colour: Color3, mat: Enum.Material, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanTouch = false
	p.Size = size
	p.CFrame = cf
	p.Color = colour
	p.Material = mat
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then
		p.Shape = shape
	end
	if mat == Enum.Material.WoodPlanks then
		p.MaterialVariant = "FA_plank"
	elseif mat == Enum.Material.Brick then
		p.MaterialVariant = "FA_stone"
	end
	p.Parent = parent
	return p
end

local function deco(p: BasePart): BasePart
	p.CanCollide = false
	p.CanQuery = false
	p.CastShadow = false
	return p
end

local function cyl(parent: Instance, name: string, a: Vector3, b: Vector3, d: number, colour: Color3, mat: Enum.Material): Part
	local len = (b - a).Magnitude
	return part(parent, name, CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0), Vector3.new(len, d, d), colour, mat, Enum.PartType.Cylinder)
end

local function isWater(p: Vector3): boolean
	local hit = workspace:Raycast(Vector3.new(p.X, 150, p.Z), Vector3.new(0, -220, 0), rays)
	return hit ~= nil and hit.Material == Enum.Material.Water
end

-- edge points from land to lake: for each x the first water cell scanning from the town side
local function shoreline(x0: number, x1: number, zLand: number, zLake: number, step: number): { { p: Vector3, n: Vector3 } }
	local pts: { Vector3 } = {}
	local dz = if zLake < zLand then -1 else 1
	for x = x0, x1, step do
		for z = zLand, zLake, dz do
			if isWater(Vector3.new(x, 0, z)) then
				table.insert(pts, Vector3.new(x, WATER_Y, z))
				break
			end
		end
	end
	local out = {}
	for i = 2, #pts - 1 do
		local t = (pts[i + 1] - pts[i - 1]) * Vector3.new(1, 0, 1)
		if t.Magnitude < 1e-3 or math.abs(pts[i + 1].Z - pts[i - 1].Z) > step * 4 then
			continue
		end
		t = t.Unit
		local n = Vector3.new(-t.Z, 0, t.X)
		if not isWater(pts[i] + n * 5) then
			n = -n
		end
		table.insert(out, { p = pts[i], n = n })
	end
	return out
end

local params = OverlapParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude

local SOFT = { Reeds = true, Lilies = true }
local aside: Folder
local root: Instance

-- true when the box touches only terrain and soft shore planting; the planting is put aside
local function claim(cf: CFrame, size: Vector3): boolean
	params.FilterDescendantsInstances = { terrain, root:FindFirstChild("Waterside") :: Instance }
	local soft: { Instance } = {}
	for _, p in workspace:GetPartBoundsInBox(cf, size, params) do
		local m = p:FindFirstAncestorOfClass("Model") or p
		if m.Parent and m.Parent.Name == "Shore" and SOFT[m.Name] then
			table.insert(soft, m)
		elseif p.Name ~= "SkyLantern" and p.Name ~= "Ambience" then
			return false
		end
	end
	for _, m in soft do
		m.Parent = aside
	end
	return true
end

local function boardwalk(parent: Instance, a: Vector3, b: Vector3, n: Vector3)
	local m = Instance.new("Model")
	m.Name = "LogWalk"
	m.Parent = parent
	local t = (b - a).Unit
	local len = (b - a).Magnitude
	local mid = (a + b) / 2
	local cf = CFrame.lookAt(Vector3.new(mid.X, DECK_Y, mid.Z), Vector3.new(mid.X, DECK_Y, mid.Z) + t)
	for s = -len / 2 + 0.5, len / 2 - 0.5, 1.05 do
		local w = 4 + math.noise(s * 0.4, mid.X) * 0.4
		part(m, "Plank", cf * CFrame.new(0, -0.2, -s) * CFrame.Angles(0, 0, math.rad(math.noise(s, 3) * 2)), Vector3.new(w, 0.35, 0.92), if math.floor(s) % 3 == 0 then TIMBER_LIGHT else LOG, Enum.Material.WoodPlanks)
	end
	for _, x in { -1.6, 1.6 } do
		deco(cyl(m, "Stringer", (cf * CFrame.new(x, -0.65, len / 2)).Position, (cf * CFrame.new(x, -0.65, -len / 2)).Position, 0.6, LOG, Enum.Material.Wood))
	end
	for s = -len / 2 + 1, len / 2 - 0.5, 5.5 do
		for _, x in { -1.8, 1.8 } do
			local top = cf * CFrame.new(x, -0.6, -s)
			cyl(m, "Stilt", top.Position, top.Position - Vector3.new(0, 5.5, 0), 0.7, LOG, Enum.Material.Wood)
		end
	end
	return m
end

local function mooring(parent: Instance, at: Vector3)
	local m = Instance.new("Model")
	m.Name = "MooringPost"
	m.Parent = parent
	cyl(m, "Post", at - Vector3.new(0, 3.5, 0), at + Vector3.new(0, 2.2, 0), 0.75, TIMBER, Enum.Material.Wood)
	deco(cyl(m, "Cap", at + Vector3.new(0, 2.2, 0), at + Vector3.new(0, 2.45, 0), 0.95, STONE_DARK, Enum.Material.Slate))
	deco(part(m, "Rope", CFrame.new(at + Vector3.new(0, 1.3, 0)) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(0.35, 1.1, 1.1), ROPE, Enum.Material.Fabric, Enum.PartType.Cylinder))
	return m
end

local function fishTrap(parent: Instance, at: Vector3, along: Vector3)
	local m = Instance.new("Model")
	m.Name = "FishTrap"
	m.Parent = parent
	local c = Vector3.new(at.X, WATER_Y - 0.2, at.Z)
	local cf = CFrame.lookAt(c, c + along)
	deco(part(m, "Basket", cf * CFrame.Angles(0, math.pi / 2, 0), Vector3.new(3.2, 1.5, 1.5), WICKER, Enum.Material.Fabric, Enum.PartType.Cylinder))
	for _, z in { -1.2, 0, 1.2 } do
		deco(part(m, "Hoop", cf * CFrame.new(0, 0, z) * CFrame.Angles(0, math.pi / 2, 0), Vector3.new(0.18, 1.7, 1.7), TIMBER, Enum.Material.Wood, Enum.PartType.Cylinder))
	end
	deco(part(m, "Mouth", cf * CFrame.new(0, 0, -1.7), Vector3.new(1.1, 1.1, 0.4), TIMBER, Enum.Material.Wood, Enum.PartType.Ball))
	local stake = (cf * CFrame.new(1.4, 0, 1.9)).Position
	cyl(m, "Stake", stake - Vector3.new(0, 2.5, 0), stake + Vector3.new(0, 1.8, 0), 0.35, TIMBER, Enum.Material.Wood)
	deco(cyl(m, "Line", stake + Vector3.new(0, 1.2, 0), (cf * CFrame.new(0, 0.6, 1.5)).Position, 0.08, ROPE, Enum.Material.Fabric))
	return m
end

-- the Blender wheel (art/moon_waterwheel.py, asset 70976861167726) replaces the block rims, spokes, paddles and hub;
-- its pieces carry the "Spin" tag so PropSpin turns them on the client. Keeps the blocks if the asset will not load.
local WHEEL_KIT = 70976861167726
local WHEEL_LOOK: { [string]: { any } } = {
	Timber = { Enum.Material.Wood, Color3.fromRGB(78, 56, 54) },
	Board = { Enum.Material.WoodPlanks, Color3.fromRGB(96, 76, 66) },
	Iron = { Enum.Material.Metal, Color3.fromRGB(46, 40, 58) },
}
local wheelKit: { [string]: MeshPart }? = nil
local function dressWheel(m: Model, cf: CFrame)
	if not wheelKit then
		local found = {}
		local ok, model = pcall(function()
			return game:GetService("InsertService"):LoadAsset(WHEEL_KIT)
		end)
		if ok and model then
			for _, d in model:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		wheelKit = found
	end
	local kit = wheelKit :: { [string]: MeshPart }
	if not kit.Wheel_Timber then
		return
	end
	for _, d in m:GetChildren() do
		if d.Name == "Rim" or d.Name == "Spoke" or d.Name == "Paddle" or d.Name == "Hub" then
			d:Destroy()
		end
	end
	for kind, look in WHEEL_LOOK do
		local src = kit["Wheel_" .. kind]
		if src then
			local p = src:Clone()
			p.Name = "Wheel" .. kind
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Material = look[1]
			p.Color = look[2]
			p.CFrame = cf
			p:SetAttribute("SpinCentre", cf.Position)
			p:SetAttribute("SpinAxis", cf.LookVector)
			p:SetAttribute("SpinRate", -0.35)
			p:AddTag("Spin")
			p.Parent = m
		end
	end
end

-- a paddle wheel standing in the shallows, its axle on a stone pier at the bank
local function waterwheel(parent: Instance, edge: Vector3, n: Vector3)
	local m = Instance.new("Model")
	m.Name = "Waterwheel"
	m.Parent = parent
	local r = 4.6
	local c = Vector3.new(edge.X, WATER_Y + 1.4, edge.Z) + n * 3.4
	local axis = -n
	local cf = CFrame.lookAt(c, c + axis)
	for _, side in { -0.9, 0.9 } do
		local rim = cf * CFrame.new(0, 0, side)
		for i = 0, 15 do
			local a0 = i / 16 * math.pi * 2
			local seg = rim * CFrame.Angles(0, 0, a0) * CFrame.new(0, r, 0)
			deco(part(m, "Rim", seg, Vector3.new(2 * math.pi * r / 16 + 0.15, 0.45, 0.35), TIMBER, Enum.Material.Wood))
		end
		for i = 0, 5 do
			deco(part(m, "Spoke", rim * CFrame.Angles(0, 0, i / 6 * math.pi), Vector3.new(0.35, 2 * r, 0.3), TIMBER_LIGHT, Enum.Material.Wood))
		end
	end
	for i = 0, 15 do
		local a0 = (i + 0.5) / 16 * math.pi * 2
		deco(part(m, "Paddle", cf * CFrame.Angles(0, 0, a0) * CFrame.new(0, r - 0.4, 0), Vector3.new(0.2, 1.4, 2.2), LOG, Enum.Material.WoodPlanks))
	end
	part(m, "Hub", cf * CFrame.Angles(0, math.pi / 2, 0), Vector3.new(2.4, 1.1, 1.1), TIMBER, Enum.Material.Wood, Enum.PartType.Cylinder)
	local bank = Vector3.new(edge.X, WATER_Y, edge.Z) - n * 0.6
	cyl(m, "Axle", c, Vector3.new(bank.X, c.Y, bank.Z), 0.6, TIMBER, Enum.Material.Wood)
	part(m, "Pier", CFrame.lookAt(bank + Vector3.new(0, 0.6, 0), bank + Vector3.new(0, 0.6, 0) + n), Vector3.new(3, 4.4, 2.4), STONE, Enum.Material.Brick)
	deco(part(m, "PierCap", CFrame.lookAt(bank + Vector3.new(0, 2.95, 0), bank + Vector3.new(0, 2.95, 0) + n), Vector3.new(3.4, 0.4, 2.8), STONE_DARK, Enum.Material.Slate))
	for _, side in { -1.6, 1.6 } do
		local foot = c + cf.RightVector * side + axis * 1.4
		deco(cyl(m, "Brace", Vector3.new(foot.X, WATER_Y - 2.5, foot.Z), c + axis * 1.4, 0.4, LOG, Enum.Material.Wood))
	end
	dressWheel(m, cf)
	return m
end

function MoonWaterside.build(): { [string]: number }
	root = workspace:WaitForChild("MoonVibe")
	local store = ServerStorage:FindFirstChild("HomelandOld") :: Folder
	local old = root:FindFirstChild("Waterside")
	if old then
		old:Destroy()
	end
	local prevAside = store:FindFirstChild("MoonShoreAside")
	if prevAside then
		for _, m in prevAside:GetChildren() do
			m.Parent = root:FindFirstChild("Shore")
		end
		prevAside:Destroy()
	end
	aside = Instance.new("Folder")
	aside.Name = "MoonShoreAside"
	aside.Parent = store
	local folder = Instance.new("Folder")
	folder.Name = "Waterside"
	folder.Parent = root

	local skiff = root:FindFirstChild("Piers") and (root :: any).Piers:FindFirstChild("Skiff")
	local skiffDy = 0
	if skiff then
		skiffDy = skiff:GetPivot().Position.Y - WATER_Y
	end

	local stats = { walks = 0, posts = 0, boats = 0, traps = 0, wheels = 0 }
	local runs = {
		shoreline(2272, 2636, 5300, 5080, 2),
	}
	local rng = Random.new(512)
	for _, pts in runs do
		-- two wheels, one in each half of the shore, at the first stretch that is free
		local taken: { [number]: boolean } = {}
		for _, from in { math.floor(#pts * 0.2), math.floor(#pts * 0.65) } do
			for i = math.max(1, from), #pts - 1 do
				local e = pts[i]
				local c = e.p + e.n * 3.4 + Vector3.new(0, 1.4, 0)
				if claim(CFrame.lookAt(c, c + e.n), Vector3.new(10.5, 10, 3.2)) and claim(CFrame.new(e.p - e.n * 0.6 + Vector3.new(0, 1, 0)), Vector3.new(3.2, 3, 3.2)) then
					waterwheel(folder, e.p, e.n)
					stats.wheels += 1
					for k = i - 16, i + 6 do
						taken[k] = true
					end
					break
				end
			end
		end
		local i = 1
		while i < #pts - 4 do
			local e = pts[i]
			local pick = rng:NextNumber()
			if taken[i] then
				i += 1
				continue
			end
			if pick < 0.6 then
				local len = rng:NextInteger(7, 13)
				local j = math.min(i + len, #pts - 1)
				local a = pts[i].p + pts[i].n * 4.2
				local b = pts[j].p + pts[j].n * 4.2
				local mid = (a + b) / 2
				local box = CFrame.lookAt(Vector3.new(mid.X, DECK_Y, mid.Z), Vector3.new(b.X, DECK_Y, b.Z))
				if (b - a).Magnitude > 8 and claim(box, Vector3.new(5, 2.6, (b - a).Magnitude)) then
					boardwalk(folder, a, b, e.n)
					stats.walks += 1
					-- posts on the lake side, a skiff tied to some of them
					local t = (b - a).Unit
					local out = e.n
					local steps = math.floor((b - a).Magnitude / 7)
					for k = 0, steps do
						local q = a + t * (k * 7 + 1) + out * 2.6
						local top = Vector3.new(q.X, DECK_Y + 0.2, q.Z)
						if claim(CFrame.new(top), Vector3.new(0.9, 3, 0.9)) then
							mooring(folder, top)
							stats.posts += 1
							if skiff and k % 2 == 1 and rng:NextNumber() < 0.7 then
								local bpos = q + out * 3.4 + t * 2
								local bcf = CFrame.lookAt(Vector3.new(bpos.X, WATER_Y + skiffDy, bpos.Z), Vector3.new(bpos.X, WATER_Y + skiffDy, bpos.Z) + t)
								local ok = isWater(bpos + out * 2) and isWater(bpos - out * 1.5)
								if ok then
									local _, size = skiff:GetBoundingBox()
									if claim(bcf, size * 0.9) then
										local boat = skiff:Clone()
										boat:PivotTo(bcf * CFrame.Angles(0, math.rad(rng:NextNumber(-8, 8)), 0))
										boat.Parent = folder
										stats.boats += 1
									end
								end
							end
						end
					end
					i = j + rng:NextInteger(3, 7)
					continue
				end
			elseif pick < 0.85 then
				local at = e.p + e.n * rng:NextNumber(2.5, 4)
				if claim(CFrame.new(at), Vector3.new(4, 2, 4)) then
					local t = Vector3.new(e.n.Z, 0, -e.n.X)
					fishTrap(folder, at, t)
					stats.traps += 1
					i += 3
					continue
				end
			end
			i += 1
		end
	end
	return stats
end

return MoonWaterside
