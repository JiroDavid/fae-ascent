--!strict
-- The Forge in the dockside sample's style: harbour, terraced forge quarter, grand stair into the volcano and the caldera city.
-- Run from Studio, not at game start: require(ForgeVibeBuild).build()
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local VibeBuild = require(script.Parent.VibeBuild) :: any
local ForgeData = require(script.Parent.ForgeVibeData) :: any
local Shape = require(script.Parent.ForgeBuild) :: any

local ForgeVibeBuild = {}

local KIT = 94367484481366
local SCALE = 1.6
local CENTRE: Vector3 = Shape.Centre
local ALONG = Vector3.new(0.49972245349, 0, -0.866185586049)
local SIDE = Vector3.new(-0.866185586049, 0, -0.49972245349)
local UP = Vector3.yAxis

local CARDS: { [string]: number } = {
	Leaves = 98514387800402,
	LeavesFine = 85305255509373,
	Vine = 100466183103562,
	FlowerPink = 81057870942438,
	FlowerWhite = 106034884840722,
	Blossom = 134949379720669,
}
local BASE: { [string]: Enum.Material } = {
	stone = Enum.Material.Brick,
	cobble = Enum.Material.Cobblestone,
	plank = Enum.Material.WoodPlanks,
	slate = Enum.Material.Slate,
	rock = Enum.Material.Rock,
	bark = Enum.Material.Wood,
}
local NEON: { [string]: Color3 } = {
	Glow = Color3.fromRGB(255, 142, 52),
	Magma = Color3.fromRGB(255, 88, 20),
	Rune = Color3.fromRGB(168, 104, 255),
	Crystal = Color3.fromRGB(146, 80, 255),
}
local ROOFS: { [string]: { Color3 } } = {
	neutral = { Color3.fromRGB(152, 62, 48), Color3.fromRGB(128, 50, 42), Color3.fromRGB(142, 70, 52) },
	swords = { Color3.fromRGB(200, 106, 46), Color3.fromRGB(178, 88, 40) },
	magic = { Color3.fromRGB(58, 128, 146), Color3.fromRGB(48, 110, 136) },
	unclaimed = { Color3.fromRGB(110, 84, 64), Color3.fromRGB(94, 74, 60) },
}
-- the vibe kit's grey-blue rock and spring greens, turned to volcanic stone and dry scrub
local VIBE_TINT: { [string]: Color3 } = {
	Rock = Color3.fromRGB(104, 96, 100),
	RockLight = Color3.fromRGB(142, 130, 126),
	RockDark = Color3.fromRGB(72, 66, 72),
	Moss = Color3.fromRGB(88, 80, 74),
	StoneDark = Color3.fromRGB(110, 100, 100),
	Stone = Color3.fromRGB(150, 132, 122),
	Cobble = Color3.fromRGB(140, 122, 110),
	Bark = Color3.fromRGB(96, 82, 76),
}
local CARD_TINT: { [string]: Color3 } = {
	Leaves = Color3.fromRGB(128, 122, 78),
	LeavesFine = Color3.fromRGB(110, 112, 70),
	Vine = Color3.fromRGB(96, 104, 66),
	FlowerPink = Color3.fromRGB(226, 116, 62),
	FlowerWhite = Color3.fromRGB(255, 214, 150),
	Blossom = Color3.fromRGB(206, 92, 52),
}
local LAMP = Color3.fromRGB(255, 150, 70)
local LAVA_LIGHT = Color3.fromRGB(255, 96, 32)
local RUNE_LIGHT = Color3.fromRGB(170, 110, 255)

-- footprint in studs at size 1 (across, deep), and the ground step a piece tolerates under it
local FOOT: { [string]: { number } } = {
	FHouseA = { 26, 22 }, FHouseB = { 21, 18 }, FHouseC = { 22, 22 }, FHouseD = { 28, 22 },
	FSmithy = { 30, 22 }, FFoundry = { 40, 36 }, FHall = { 58, 80 }, FTower = { 15, 15 }, FChimney = { 11, 11 },
	FStall = { 12, 10 }, FShrine = { 18, 18 }, FBoiler = { 13, 8 }, FCrane = { 9, 9 },
}

-- house widths and depths in kit units, for the door position
local DOOR: { [string]: { number } } = { FHouseA = { 14, 11 }, FHouseB = { 11, 9 }, FHouseC = { 12, 12 }, FHouseD = { 16, 11 } }

type Opts = { roof: string?, pad: boolean?, keep: boolean?, slack: number?, below: number? }

local forgeKit: { [string]: MeshPart }
local vibeKit: { [string]: MeshPart }
local rng = Random.new(1717)
local root: Folder
local folders: { [string]: Folder } = {}
local count = 0
local grid: { [number]: { { any } } } = {}
local GRID = 64
local ground = RaycastParams.new()
ground.FilterType = Enum.RaycastFilterType.Include
local terrain = workspace.Terrain
local SLOT_STREET, SLOT_ASH, SLOT_FLAG = 23, 25, 26
local stats = { buildings = 0, enterable = 0 }

local function W(a: number, b: number): Vector3
	return CENTRE + ALONG * a + SIDE * b
end

local function face(dir: Vector3): number
	return math.atan2(-dir.X, -dir.Z)
end

local YAW_UP = face(-ALONG)

local function pick<T>(list: { T }): T
	return list[rng:NextInteger(1, #list)]
end

local function probe(p: Vector3): RaycastResult?
	local hint = Shape.sample(p.X - CENTRE.X, p.Z - CENTRE.Z)
	return workspace:Raycast(Vector3.new(p.X, math.max(hint, 0) + 45, p.Z), Vector3.new(0, -140, 0), ground)
end

local function dry(hit: RaycastResult?): boolean
	return hit ~= nil and hit.Material ~= Enum.Material.Water and hit.Material ~= Enum.Material.CrackedLava and hit.Position.Y > 2
end

local function cellKey(i: number, j: number): number
	return i * 100000 + j
end

local function free(p: Vector3, r: number): boolean
	local ci, cj = math.floor(p.X / GRID), math.floor(p.Z / GRID)
	local span = math.ceil((r + 70) / GRID)
	for i = ci - span, ci + span do
		for j = cj - span, cj + span do
			local list = grid[cellKey(i, j)]
			if list then
				for _, t in list do
					local q: Vector3 = t[1]
					if (p.X - q.X) ^ 2 + (p.Z - q.Z) ^ 2 < (r + t[2]) ^ 2 then
						return false
					end
				end
			end
		end
	end
	return true
end

local function claim(p: Vector3, r: number)
	local k = cellKey(math.floor(p.X / GRID), math.floor(p.Z / GRID))
	local list = grid[k]
	if not list then
		list = {}
		grid[k] = list
	end
	table.insert(list, { p, math.min(r, 70) })
end

local function group(name: string): Folder
	local f = folders[name]
	if not f then
		f = Instance.new("Folder")
		f.Name = name
		f.Parent = root
		folders[name] = f
	end
	return f
end

-- ---------------------------------------------------------------- pieces

local function dress(part: MeshPart, mat: string)
	part.Anchored = true
	part.CanTouch = false
	part.TextureID = ""
	local card = CARDS[mat]
	if card then
		part.Material = Enum.Material.SmoothPlastic
		part.Color = Color3.new(1, 1, 1)
		part.DoubleSided = true
		part.CanCollide = false
		part.CanQuery = false
		local look = Instance.new("SurfaceAppearance")
		look.AlphaMode = Enum.AlphaMode.Transparency
		look.ColorMap = "rbxassetid://" .. card
		look.Color = CARD_TINT[mat] or Color3.new(1, 1, 1)
		look.Parent = part
		return
	end
	local info = ForgeData.mats[mat]
	part.Color = if mat == "Sail" then Color3.fromRGB(168, 138, 106) else Color3.fromRGB(info.tint[1], info.tint[2], info.tint[3])
	local neon = NEON[mat]
	if neon then
		part.Material = Enum.Material.Neon
		part.Color = neon
		part.CanCollide = false
		part.CastShadow = false
		part.CanQuery = false
	elseif info.tex:sub(1, 1) == "@" then
		part.Material = (Enum.Material :: any)[info.tex:sub(2)]
		if mat == "Water" then
			part.Transparency = 0.2
			part.CanCollide = false
		end
	elseif info.tex ~= "" then
		part.Material = BASE[info.tex]
		part.MaterialVariant = "FA_" .. info.tex
	else
		part.Material = Enum.Material.SmoothPlastic
	end
end

local function holder(name: string, at: CFrame, parent: Instance): Part
	local h = Instance.new("Part")
	h.Name = name
	h.Anchored = true
	h.CanCollide = false
	h.CanQuery = false
	h.CanTouch = false
	h.Transparency = 1
	h.Size = Vector3.one
	h.CFrame = at
	h.Parent = parent
	return h
end

local function light(at: Vector3, parent: Instance, color: Color3, range: number, bright: number)
	local h = holder("Lamp", CFrame.new(at), parent)
	local l = Instance.new("PointLight")
	l.Color = color
	l.Range = range
	l.Brightness = bright
	l.Shadows = false
	l.Parent = h
end

local function smoke(at: Vector3, parent: Instance, big: number)
	local h = holder("Chimney", CFrame.new(at), parent)
	local puff = Instance.new("ParticleEmitter")
	puff.Texture = "rbxasset://textures/particles/smoke_main.dds"
	puff.Color = ColorSequence.new(Color3.fromRGB(96, 86, 84), Color3.fromRGB(60, 56, 58))
	puff.Size = NumberSequence.new(1.6 * big, 9 * big)
	puff.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(0.6, 0.8), NumberSequenceKeypoint.new(1, 1) })
	puff.Lifetime = NumberRange.new(6, 9)
	puff.Rate = 2.5
	puff.Speed = NumberRange.new(3, 5)
	puff.Acceleration = Vector3.new(1.2, 0.6, -0.5)
	puff.RotSpeed = NumberRange.new(-20, 20)
	puff.Rotation = NumberRange.new(0, 360)
	puff.Parent = h
end

local function fire(at: Vector3, parent: Instance, big: number)
	local h = holder("Fire", CFrame.new(at), parent)
	local flame = Instance.new("ParticleEmitter")
	flame.Texture = "rbxasset://textures/particles/fire_main.dds"
	flame.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 214, 140)),
		ColorSequenceKeypoint.new(0.45, Color3.fromRGB(255, 122, 40)),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(140, 40, 20)),
	})
	flame.LightEmission = 1
	flame.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.5 * big), NumberSequenceKeypoint.new(1, 0.2 * big) })
	flame.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(1, 1) })
	flame.Lifetime = NumberRange.new(0.5, 0.9)
	flame.Rate = 16
	flame.Speed = NumberRange.new(2.5, 4.5)
	flame.SpreadAngle = Vector2.new(10, 10)
	flame.Acceleration = Vector3.new(0, 3, 0)
	flame.Parent = h
	local sparks = Instance.new("ParticleEmitter")
	sparks.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	sparks.Color = ColorSequence.new(Color3.fromRGB(255, 170, 80), Color3.fromRGB(255, 90, 30))
	sparks.LightEmission = 1
	sparks.Size = NumberSequence.new(0.22 * big, 0.05)
	sparks.Lifetime = NumberRange.new(1.2, 2.2)
	sparks.Rate = 5
	sparks.Speed = NumberRange.new(4, 8)
	sparks.SpreadAngle = Vector2.new(25, 25)
	sparks.Acceleration = Vector3.new(0.6, 1.5, 0)
	sparks.Parent = h
end

local function forgePiece(name: string, at: CFrame, k: number): Model
	local data = ForgeData.pieces[name]
	local model = Instance.new("Model")
	model.Name = name
	for _, mesh in data.meshes do
		local mat: string = mesh[1]
		local source = forgeKit[name .. "__" .. mat]
		assert(source, "missing mesh " .. name .. "__" .. mat)
		local part = source:Clone()
		part:ClearAllChildren()
		part.Name = mat
		dress(part, mat)
		if name:match("^FBanner") or name == "FLavaFall" then
			part.DoubleSided = true
		end
		part.Size = source.Size * k * SCALE
		part.CFrame = at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * k * SCALE)
		part.Parent = model
	end
	local boxes = ForgeData.colliders[name]
	if boxes then
		for _, mesh in model:GetChildren() do
			(mesh :: BasePart).CanCollide = false
		end
		for _, box in boxes do
			local wall = Instance.new("Part")
			wall.Name = "Collider"
			wall.Anchored = true
			wall.CanTouch = false
			wall.CastShadow = false
			wall.Transparency = 1
			wall.Size = Vector3.new(box[4], box[5], box[6]) * k * SCALE
			wall.CFrame = at * CFrame.new(Vector3.new(box[1], box[2], box[3]) * k * SCALE) * CFrame.Angles(0, box[7], 0) * CFrame.Angles(0, 0, box[8])
			wall.Parent = model
		end
	end
	local glowColour = if name:match("^FCrystal") or name == "FRuneStone" or name == "FShrine" then RUNE_LIGHT elseif name == "FLavaFall" or name == "FAqueduct" then LAVA_LIGHT else LAMP
	for _, l in data.lights do
		light(at:PointToWorldSpace(Vector3.new(l[1], l[2], l[3]) * k * SCALE), model, glowColour, if glowColour == LAMP then 22 else 30, if glowColour == LAMP then 1.6 else 2.2)
	end
	for _, f in data.fires do
		fire(at:PointToWorldSpace(Vector3.new(f[1], f[2], f[3]) * k * SCALE), model, k * (if name == "FFoundry" or name == "FGate" then 2.2 else 1))
	end
	for _, s in data.smoke do
		smoke(at:PointToWorldSpace(Vector3.new(s[1], s[2], s[3]) * k * SCALE), model, k * (if name == "FChimney" or name == "FFoundry" then 1.8 else 1))
	end
	local props = ForgeData.props[name]
	if props then
		local box = Instance.new("Folder")
		box.Name = "Props"
		box.Parent = model
		for _, prop in props do
			local cf = at * CFrame.new(Vector3.new(prop[2], prop[3], prop[4]) * k * SCALE) * CFrame.Angles(0, prop[5], 0)
			forgePiece(prop[1], cf, k).Parent = box
		end
	end
	return model
end

local function vibePiece(name: string, at: CFrame, k: number): Model
	local model = VibeBuild.piece(vibeKit, name, at, Vector3.one * k, SCALE)
	for _, d in model:GetDescendants() do
		if d:IsA("PointLight") then
			d.Color = LAMP
		elseif d:IsA("MeshPart") then
			local tint = VIBE_TINT[d.Name]
			if tint then
				d.Color = tint
			elseif d.Name == "Glow" then
				d.Color = NEON.Glow
			elseif d.Name == "Slate" or d.Name == "SlateRed" then
				d.Color = pick(ROOFS.neutral)
			end
			local look = d:FindFirstChildOfClass("SurfaceAppearance")
			if look then
				look.Color = CARD_TINT[d.Name] or look.Color
			end
		end
	end
	return model
end

local function put(where: string, name: string, pos: Vector3, yaw: number, k: number?, roof: string?): Model
	local size = k or 1
	local at = CFrame.new(pos) * CFrame.Angles(0, yaw, 0)
	local model = if ForgeData.pieces[name] then forgePiece(name, at, size) else vibePiece(name, at, size)
	if roof then
		local colour = pick(ROOFS[roof])
		for _, d in model:GetDescendants() do
			if d:IsA("MeshPart") and d.Name == "Slate" then
				d.Color = colour
			end
		end
	end
	model:SetAttribute("Size", size)
	model:SetAttribute("Base", pos.Y)
	model.Parent = group(where)
	count += 1
	if count % 25 == 0 then
		task.wait()
	end
	return model
end

-- ---------------------------------------------------------------- terrain

local function slots()
	terrain:SetMaterialSlot(SLOT_STREET, Enum.Material.Cobblestone, "FA_cobble", Color3.fromRGB(150, 130, 118))
	terrain:SetMaterialSlot(SLOT_ASH, Enum.Material.Ground, "", Color3.fromRGB(92, 80, 72))
	terrain:SetMaterialSlot(SLOT_FLAG, Enum.Material.Brick, "FA_stone", Color3.fromRGB(128, 114, 108))
end

-- repaints the surface voxels of a box of terrain; pickSlot(world position, current index) returns a slot or nil to keep
local function repaint(low: Vector3, high: Vector3, pickSlot: (Vector3, number) -> number?)
	local region = Region3.new(low, high):ExpandToGrid(4)
	local v = terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" })
	local size = v.Size
	local corner = region.CFrame.Position - region.Size / 2
	local index, occ = v.SolidMaterialIndex, v.SolidOccupancy
	local changed = false
	for x = 1, size.X do
		for z = 1, size.Z do
			for y = size.Y, 1, -1 do
				if occ[x][y][z] > 0 then
					for d = 0, 2 do
						local yy = y - d
						if yy >= 1 and occ[x][yy][z] > 0 then
							local s = pickSlot(corner + Vector3.new(x - 0.5, yy - 0.5, z - 0.5) * 4, index[x][yy][z])
							if s and s ~= index[x][yy][z] then
								index[x][yy][z] = s
								changed = true
							end
						end
					end
					break
				end
			end
		end
	end
	if changed then
		terrain:WriteVoxelChannels(region, 4, { SolidMaterialIndex = index, SolidOccupancy = occ })
	end
end

-- the landing and the caldera floor were one cobble sheet; streets stay cobble, the rest becomes ash ground
local function skin()
	local function ash(_: Vector3, current: number): number?
		if current == 17 or current == 23 or current == 24 then
			return SLOT_ASH
		end
		return nil
	end
	for _, zone in { { W(-960, 150), 760, -10, 130 }, { W(470, 0), 420, 230, 360 } } do
		local c: Vector3, half: number = zone[1], zone[2]
		for x = -half, half - 128, 128 do
			for z = -half, half - 128, 128 do
				repaint(Vector3.new(c.X + x, zone[3], c.Z + z), Vector3.new(c.X + x + 128, zone[4], c.Z + z + 128), ash)
				task.wait()
			end
		end
	end
end

local function paintDisc(p: Vector3, radius: number, slot: number)
	repaint(p - Vector3.new(radius, 12, radius), p + Vector3.new(radius, 10, radius), function(at: Vector3, current: number): number?
		if current == 1 or current == 15 then
			return nil
		end
		local d = ((at - p) * Vector3.new(1, 0, 1)).Magnitude
		if d < radius - 1 + math.noise(at.X / 9, at.Z / 9) * 2.5 then
			return slot
		end
		return nil
	end)
end

-- level ground under a building so no terrain shows inside a room
local function pad(cf: CFrame, across: number, deep: number, base: number)
	local flat = CFrame.new(cf.Position.X, 0, cf.Position.Z) * cf.Rotation
	-- voxels round the surface up to 2 studs, so the pad top sits that far under the floor
	terrain:FillBlock(flat + Vector3.new(0, base - 10, 0), Vector3.new(across - 2, 14, deep - 2), Enum.Material.Basalt)
	terrain:FillBlock(flat + Vector3.new(0, base + 22, 0), Vector3.new(across - 2, 50, deep - 2), Enum.Material.Air)
end

-- ---------------------------------------------------------------- buildings

-- places a building centred at c with its front toward `front`; returns the model or nil when the ground is wrong
local function building(where: string, name: string, c: Vector3, front: Vector3, k: number, opts: Opts?): Model?
	local o: Opts = opts or {}
	local foot = FOOT[name] or { 12, 12 }
	local across, deep = foot[1] * k, foot[2] * k
	local radius = math.max(across, deep) * 0.5
	if not o.keep and not free(c, radius) then
		return nil
	end
	local yaw = face(front)
	local turn = CFrame.Angles(0, yaw, 0)
	local high, low = -math.huge, math.huge
	for _, off in { Vector3.zero, Vector3.new(across / 2, 0, deep / 2), Vector3.new(-across / 2, 0, deep / 2), Vector3.new(across / 2, 0, -deep / 2), Vector3.new(-across / 2, 0, -deep / 2) } do
		local hit = probe(c + turn:VectorToWorldSpace(off))
		if not dry(hit) then
			return nil
		end
		local y = (hit :: RaycastResult).Position.Y
		high, low = math.max(high, y), math.min(low, y)
	end
	if high - low > (o.slack or 8) or (o.below and high > o.below) then
		return nil
	end
	local base = high - 0.4
	local cf = CFrame.new(c.X, base, c.Z) * turn
	if o.pad ~= false then
		pad(cf, across, deep, base)
	end
	local model = put(where, name, Vector3.new(c.X, base, c.Z), yaw, k, o.roof)
	claim(c, radius)
	stats.buildings += 1
	local door = DOOR[name]
	local doorAt = if door then Vector3.new(door[1] / 5, 0, -door[2] / 2 - 0.6) * SCALE * k elseif name == "FHall" then Vector3.new(0, 0, -(22 + 3.4) * SCALE * k) else nil
	if door then
		stats.enterable += 1
	end
	if doorAt then
		-- stairs down from the door when the street falls away in front
		local out = turn:VectorToWorldSpace(Vector3.new(0, 0, -1))
		local sill = cf:PointToWorldSpace(doorAt)
		local hit = probe(sill + out * 4)
		local drop = if hit then base + 0.48 - hit.Position.Y else 0
		if drop > 1.6 then
			local s = math.clamp(drop / 6.58, 0.3, 1.4)
			local foot0 = sill + out * 14 * s
			put("Props", "FStairs", Vector3.new(foot0.X, base + 0.48 - 6.58 * s, foot0.Z), yaw, s)
		end
	end
	return model
end

local MIX: { [string]: { { any } } } = {
	harbour = { { "FHouseD", 4, "unclaimed" }, { "FHouseA", 3, "neutral" }, { "FHouseB", 2, "neutral" }, { "FHouseC", 2, "unclaimed" }, { "FSmithy", 1, "swords" } },
	smiths = { { "FSmithy", 5, "swords" }, { "FHouseA", 3, "swords" }, { "FHouseC", 3, "neutral" }, { "FHouseB", 2, "swords" }, { "FHouseD", 1, "unclaimed" } },
	foundry = { { "FFoundry", 2, "unclaimed" }, { "FSmithy", 3, "swords" }, { "FHouseD", 3, "unclaimed" }, { "FChimney", 2, nil }, { "FBoiler", 2, nil } },
	market = { { "FHouseA", 3, "neutral" }, { "FHouseD", 3, "neutral" }, { "FHouseC", 2, "magic" }, { "FStall", 3, nil }, { "FHouseB", 1, "neutral" } },
	homes = { { "FHouseB", 4, "neutral" }, { "FHouseC", 4, "unclaimed" }, { "FHouseA", 3, "neutral" }, { "FHouseD", 1, "neutral" }, { "FHouseC", 1, "swords" } },
	rune = { { "FHouseC", 3, "magic" }, { "FHouseA", 3, "magic" }, { "FHouseB", 2, "neutral" }, { "FTower", 1, "magic" }, { "FHouseD", 1, "magic" } },
	caldera = { { "FHouseA", 4, "neutral" }, { "FHouseD", 3, "magic" }, { "FHouseC", 3, "swords" }, { "FSmithy", 2, "swords" }, { "FHouseB", 2, "neutral" }, { "FTower", 1, "magic" } },
}

local function choose(mix: string): (string, string?)
	local list = MIX[mix]
	local total = 0
	for _, e in list do
		total += e[2]
	end
	local roll = rng:NextNumber() * total
	for _, e in list do
		roll -= e[2]
		if roll <= 0 then
			return e[1], e[3]
		end
	end
	return list[1][1], list[1][3]
end

-- street dressing next to a building: what a smith, a carter or a household leaves outside
local YARD: { [string]: { string } } = {
	harbour = { "Crate", "Barrel", "FIngots", "Crate", "FCart" },
	smiths = { "FAnvil", "FRack", "FCoal", "Barrel", "FTrough", "FBrazierLow" },
	foundry = { "FCoal", "FCart", "FIngots", "Crate", "FBrazierLow" },
	market = { "Barrel", "Crate", "FIngots", "FBrazierLow", "BushB" },
	homes = { "Barrel", "BushB", "FlowersP", "Crate", "BushA" },
	rune = { "FlowersW", "BushB", "FRuneStone", "Barrel" },
	caldera = { "Barrel", "FCoal", "Crate", "FAnvil", "FBrazierLow" },
}

local function yard(model: Model, mix: string)
	local cf, size = model:GetBoundingBox()
	for _ = 1, rng:NextInteger(1, 3) do
		local side = if rng:NextNumber() < 0.5 then -1 else 1
		local off = Vector3.new(side * (size.X / 2 + rng:NextNumber(2, 5)), 0, rng:NextNumber(-size.Z / 3, size.Z / 3))
		local p = (cf * CFrame.new(off)).Position
		local hit = probe(p)
		if dry(hit) and free(p, 2.2) then
			local name = pick(YARD[mix])
			put("Props", name, (hit :: RaycastResult).Position, rng:NextNumber(0, 6.28), if name:sub(1, 1) == "F" then 1 else rng:NextNumber(0.75, 1.0))
			claim(p, 2.2)
		end
	end
end

-- ---------------------------------------------------------------- streets

type Street = { pts: { Vector3 }, half: number, mix: string, length: number }

local function street(ab: { { number } }, half: number, mix: string): Street
	local pts = {}
	-- Catmull-Rom through the authored points so streets bend instead of kinking
	local raw = {}
	for _, q in ab do
		table.insert(raw, W(q[1], q[2]))
	end
	for i = 1, #raw - 1 do
		local p0, p1, p2, p3 = raw[math.max(i - 1, 1)], raw[i], raw[i + 1], raw[math.min(i + 2, #raw)]
		local seg = (p2 - p1).Magnitude
		local n = math.max(2, math.floor(seg / 6))
		for s = 0, n - 1 do
			local t = s / n
			local t2, t3 = t * t, t * t * t
			table.insert(pts, 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
		end
	end
	table.insert(pts, raw[#raw])
	local length = 0
	for i = 2, #pts do
		length += (pts[i] - pts[i - 1]).Magnitude
	end
	return { pts = pts, half = half, mix = mix, length = length }
end

local function along(s: Street, t: number): (Vector3, Vector3)
	local run = 0
	for i = 2, #s.pts do
		local d = (s.pts[i] - s.pts[i - 1]).Magnitude
		if run + d >= t then
			local f = (t - run) / d
			return s.pts[i - 1]:Lerp(s.pts[i], f), (s.pts[i] - s.pts[i - 1]).Unit
		end
		run += d
	end
	return s.pts[#s.pts], (s.pts[#s.pts] - s.pts[#s.pts - 1]).Unit
end

local function pave(s: Street)
	for t = 0, s.length, 7 do
		local p = along(s, t)
		local hit = probe(p)
		if dry(hit) then
			paintDisc((hit :: RaycastResult).Position, s.half + 1, SLOT_STREET)
		end
		claim(p, s.half)
	end
end

local function frontage(s: Street, density: number)
	for _, side in { -1, 1 } do
		local t = rng:NextNumber(4, 18)
		while t < s.length - 6 do
			local p, dir = along(s, t)
			local normal = Vector3.new(-dir.Z, 0, dir.X) * side
			local name, roof = choose(s.mix)
			local k = if name:match("^FHouse") then rng:NextNumber(1.0, 1.22) else rng:NextNumber(0.95, 1.1)
			local foot = FOOT[name] or { 12, 12 }
			local setback = s.half + foot[2] * k / 2 + rng:NextNumber(1.5, 6)
			local c = p + normal * setback
			local front = (-normal + dir * rng:NextNumber(-0.18, 0.18)).Unit
			local model = if rng:NextNumber() < density then building("Buildings", name, c, front, k, { roof = roof }) else nil
			if model then
				if rng:NextNumber() < 0.6 then
					yard(model, s.mix)
				end
				t += foot[1] * k + rng:NextNumber(2, 9)
			else
				t += rng:NextNumber(6, 14)
			end
		end
	end
	-- lamps on alternating sides, a brazier where the street bends hard
	local t, side = rng:NextNumber(0, 20), 1
	while t < s.length do
		local p, dir = along(s, t)
		local q = p + Vector3.new(-dir.Z, 0, dir.X) * side * (s.half - 1)
		local hit = probe(q)
		if dry(hit) and free(q, 1.6) then
			put("Props", "FLamp", (hit :: RaycastResult).Position, face(Vector3.new(-dir.Z, 0, dir.X) * side) + math.pi / 2)
			claim(q, 1.6)
		end
		side = -side
		t += rng:NextNumber(34, 52)
	end
end

-- a landmark tries its spot and then nearby ones until the ground takes it
local function landmark(name: string, a: number, b: number, front: Vector3, k: number, roof: string?): Model?
	for ring = 0, 4 do
		for i = 0, (if ring == 0 then 0 else 7) do
			local ang = i / 8 * math.pi * 2
			local p = W(a, b) + Vector3.new(math.cos(ang), 0, math.sin(ang)) * ring * 18
			local m = building("Landmarks", name, p, front, k, { roof = roof, slack = 22 })
			if m then
				return m
			end
		end
	end
	warn("no ground for " .. name)
	return nil
end

-- ---------------------------------------------------------------- districts

local function plaza(centre: Vector3, radius: number, slot: number)
	for r = 0, radius, 14 do
		local n = math.max(1, math.floor(2 * math.pi * r / 16))
		for i = 1, n do
			local a = i / n * math.pi * 2 + r
			local p = centre + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r)
			local hit = probe(p)
			if dry(hit) then
				paintDisc((hit :: RaycastResult).Position, 11, slot)
			end
		end
		task.wait()
	end
end

local function onGround(p: Vector3): Vector3?
	local hit = probe(p)
	if dry(hit) then
		return (hit :: RaycastResult).Position
	end
	return nil
end

local function place(where: string, name: string, p: Vector3, yaw: number, k: number?, r: number?): Model?
	local g = onGround(p)
	if not g or not free(p, r or 2) then
		return nil
	end
	claim(p, r or 2)
	return put(where, name, g, yaw, k)
end

local function market()
	local heart = W(-722, 28)
	plaza(heart, 70, SLOT_FLAG)
	claim(heart, 12)
	local g = onGround(heart) :: Vector3
	put("Landmarks", "FMonument", g - UP * 0.6, face(-ALONG) + 0.35, 1.15)
	for i = 0, 5 do
		local a = i * 1.05 + 0.4 + rng:NextNumber(-0.15, 0.15)
		local p = heart + Vector3.new(math.cos(a), 0, math.sin(a)) * rng:NextNumber(26, 32)
		place("Props", if i % 3 == 1 then "FBannerS" elseif i % 3 == 2 then "FBannerM" else "FBrazier", p, rng:NextNumber(0, 6), 1, 2.5)
	end
	for i = 1, 9 do
		local a = rng:NextNumber(0, 6.28)
		local p = heart + Vector3.new(math.cos(a), 0, math.sin(a)) * rng:NextNumber(44, 62)
		local g2 = onGround(p)
		if g2 and free(p, 7) then
			building("Props", "FStall", p, (heart - p) * Vector3.new(1, 0, 1), rng:NextNumber(0.95, 1.1), { pad = false })
		end
	end
	-- the stair foot: two towers and their braziers, offset so the stair is framed, not mirrored
	for _, e in { { -50, 1.15, "swords" }, { 46, 1.0, "magic" } } do
		local p = W(-668, e[1])
		building("Landmarks", "FTower", p, -ALONG, e[2], { roof = e[3] })
	end
	for _, b in { -30, 30 } do
		place("Props", "FBrazier", W(-656, b), 0, 1.1, 2.5)
	end
end

local function harbour()
	local quay = W(-1370, 30)
	plaza(quay, 80, SLOT_STREET)
	for _, e in { { -1395, -40, 0.4 }, { -1400, 95, -0.5 }, { -1345, 150, 2.6 } } do
		place("Props", "FCrane", W(e[1], e[2]), face(-ALONG) + e[3], 1.1, 6)
	end
	for _ = 1, 26 do
		local p = quay + Vector3.new(rng:NextNumber(-70, 70), 0, rng:NextNumber(-70, 70))
		place("Props", pick({ "Crate", "Barrel", "FIngots", "FCart", "Crate", "FCoal" }), p, rng:NextNumber(0, 6.28), nil, 3)
	end
	-- a pier out of each side of the quay, boats moored along them
	for _, start in { { -1420, -110 }, { -1430, 175 } } do
		local dir = -ALONG + SIDE * (if start[2] > 0 then 0.25 else -0.2)
		dir = dir.Unit
		local at = W(start[1], start[2])
		for i = 1, 9 do
			local p = at + dir * (i - 1) * 8 * SCALE
			put("Piers", "Deck", Vector3.new(p.X, 4.4, p.Z), face(dir) + rng:NextNumber(-0.03, 0.03))
			local side = Vector3.new(-dir.Z, 0, dir.X)
			for _, s in { -1, 1 } do
				if (i + (if s > 0 then 1 else 0)) % 2 == 0 then
					put("Piers", if i % 4 == 0 then "PostLamp" else "PostBare", p + side * s * 6.6 + Vector3.new(0, 3.8, 0), face(dir))
				end
			end
			claim(p, 8)
		end
		local tip = at + dir * 8 * 8 * SCALE
		local side = Vector3.new(-dir.Z, 0, dir.X)
		put("Piers", "Skiff", tip + side * 18 + dir * -20, face(dir) + 0.1, 1.1)
		put("Piers", "Skiff", tip - side * 17 - dir * 50, face(dir) - 0.2)
	end
	local ship = W(-1530, 120)
	put("Piers", "Ship", Vector3.new(ship.X, 0, ship.Z), face(SIDE) + 0.15, 1.05)
	claim(ship, 40)
	-- the harbour tower on the headland
	local head = W(-1350, 330)
	building("Landmarks", "FTower", head, -ALONG + SIDE * 0.3, 1.35, { roof = "neutral" })
end

-- houses filling the ground between streets, in loose clusters rather than rows
local function infill(centre: Vector3, reach: number, amount: number, mix: string, faceTo: Vector3?)
	local made, tries = 0, 0
	while made < amount and tries < amount * 12 do
		tries += 1
		local cluster = centre + Vector3.new(rng:NextNumber(-reach, reach), 0, rng:NextNumber(-reach, reach))
		for _ = 1, rng:NextInteger(2, 5) do
			local p = cluster + Vector3.new(rng:NextNumber(-34, 34), 0, rng:NextNumber(-34, 34))
			local name, roof = choose(mix)
			local towards = if faceTo then (faceTo - p) * Vector3.new(1, 0, 1) else Vector3.new(rng:NextNumber(-1, 1), 0, rng:NextNumber(-1, 1))
			if towards.Magnitude < 1e-3 then
				towards = -ALONG
			end
			local m = building("Buildings", name, p, towards.Unit + Vector3.new(rng:NextNumber(-0.3, 0.3), 0, rng:NextNumber(-0.3, 0.3)), rng:NextNumber(0.95, 1.2), { roof = roof })
			if m then
				made += 1
				if rng:NextNumber() < 0.5 then
					yard(m, mix)
				end
			end
		end
	end
	return made
end

local function foundryYard()
	local heart = W(-930, -360)
	plaza(heart, 95, SLOT_ASH)
	local spots = {
		{ "FFoundry", -965, -330, 1.25 }, { "FFoundry", -870, -430, 1.1 }, { "FChimney", -905, -300, 1.5 }, { "FChimney", -1010, -420, 1.3 },
		{ "FChimney", -840, -350, 1.15 }, { "FBoiler", -930, -385, 1.2 }, { "FBoiler", -980, -270, 1.0 }, { "FCrane", -860, -260, 1.1 },
	}
	for _, s in spots do
		local p = W(s[2], s[3])
		landmark(s[1], s[2], s[3], (heart - p) * Vector3.new(1, 0, 1) + SIDE * 0.2, s[4], "unclaimed")
	end
	-- slag aqueduct from the furnaces toward the lower yard
	local from, to = W(-940, -470), W(-1080, -300)
	local dir = (to - from).Unit
	local n = math.floor((to - from).Magnitude / (16 * SCALE))
	for i = 0, n - 1 do
		local p = from + dir * (i + 0.5) * 16 * SCALE
		local g = onGround(p)
		if g and free(p, 6) then
			put("Landmarks", "FAqueduct", g - UP * 2, face(Vector3.new(-dir.Z, 0, dir.X)), 1)
		end
	end
	claim(from:Lerp(to, 0.5), 10)
	-- rails with ore carts between the furnaces
	for i = 0, 6 do
		local p = W(-1000 + i * 14, -380 + i * 4)
		place("Props", if i % 3 == 0 then "FCart" else "FCoal", p, face(ALONG), 1, 3)
	end
	infill(heart, 90, 10, "foundry", heart)
	for _ = 1, 40 do
		local p = heart + Vector3.new(rng:NextNumber(-90, 90), 0, rng:NextNumber(-90, 90))
		place("Props", pick({ "FCoal", "FIngots", "Crate", "FCart", "Barrel", "FBrazierLow" }), p, rng:NextNumber(0, 6.28), nil, 3)
	end
end


-- ---------------------------------------------------------------- the grand stair

local function grandStair()
	local S = Shape.Stair
	local step = S.run + S.landing
	for a = S.from - 12, 150, 20 do
		claim(W(a, 0), 34)
	end
	-- the plaza settles below the first tread; a ramp of rock meets it
	local foot = W(S.from - 13, 0)
	local low = probe(foot)
	if low then
		local rise = S.bottom - low.Position.Y
		if rise > 0.3 then
			local mid = foot + UP * (low.Position.Y + rise / 2 - 3)
			-- a wedge is high at its +Z end, so it looks away from the stair
			terrain:FillWedge(CFrame.lookAt(mid, mid - ALONG), Vector3.new(60, rise + 6, 26), Enum.Material.Basalt)
		end
	end
	local terraces = { [0] = 1, [1] = -1, [2] = 1, [3] = -1, [4] = 1 }
	for i = 0, S.flights - 1 do
		local a0 = S.from + i * step
		for j = 0, 4 do
			local a = a0 + j * 14
			local y = S.bottom + S.rise * (i + j / 5)
			for col = -1, 1 do
				put("Stair", if col == 0 then "FStairs" else "FStairsB", W(a, col * 19.2) + UP * y, YAW_UP)
			end
			for _, s in { -1, 1 } do
				put("Stair", "FParapet", W(a, s * 29.9) + UP * y, YAW_UP)
			end
			if j == 2 then
				for _, s in { -1, 1 } do
					put("Stair", "FLamp", W(a + 7, s * 27.4) + UP * (y + 3.3), face(SIDE * s) + math.pi / 2, 0.9)
				end
			end
		end
		if i < S.flights - 1 then
			local a = a0 + S.run
			local y = S.bottom + S.rise * (i + 1)
			local open = terraces[i]
			for col = -1, 1 do
				for r = 0, 1 do
					put("Stair", "FLanding", W(a + r * 19.87, col * 19.87) + UP * y, YAW_UP, 1.035)
				end
			end
			for _, s in { -1, 1 } do
				for r = 0, 1 do
					if not (open == s and r == 1) or i == 2 then
						put("Stair", "FParapetFlat", W(a + r * 19.87, s * 29.9) + UP * y, YAW_UP, 1.035)
					end
				end
				put("Stair", "FBrazier", W(a + 4, s * 25) + UP * y, 0, 1.0)
				put("Stair", if (i + (if s > 0 then 1 else 0)) % 2 == 0 then "FBannerS" else "FBannerM", W(a + 34, s * 25) + UP * y, face(-ALONG), 1.0)
			end
			-- a ledge cut into the flank with a building that opens onto the landing
			if open and i ~= 2 then
				local mid = W(a + 20, open * 62)
				local cf = CFrame.new(mid.X, y, mid.Z) * CFrame.Angles(0, YAW_UP, 0)
				terrain:FillBlock(cf + UP * 40, Vector3.new(72, 80, 52), Enum.Material.Air)
				terrain:FillBlock(cf - UP * 21.5, Vector3.new(76, 40, 56), Enum.Material.Basalt)
				repaint(mid - Vector3.new(44, 0, 44) + UP * (y - 6), mid + Vector3.new(44, 0, 44) + UP * (y + 2), function(_: Vector3, cur: number): number?
					return if cur == 13 then SLOT_FLAG else nil
				end)
				local name = ({ "FSmithy", "FHouseD", "FHouseA", "FSmithy", "FHouseC" })[i + 1]
				building("Stair", name, W(a + 20, open * 68), SIDE * -open, 1.05, { roof = if name == "FSmithy" then "swords" else "neutral", keep = true, slack = 12 })
				for _, b in { 40, 104 } do
					put("Cliffs", "FBasaltA", W(a + rng:NextNumber(-8, 44), open * b) + UP * (y - 3), rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.2))
				end
			elseif i == 2 then
				-- the rune shrine on one side, a smithy on the other, the stair's halfway rest
				for _, s in { -1, 1 } do
					local mid = W(a + 20, s * 66)
					local cf = CFrame.new(mid.X, y, mid.Z) * CFrame.Angles(0, YAW_UP, 0)
					terrain:FillBlock(cf + UP * 40, Vector3.new(64, 80, 52), Enum.Material.Air)
					terrain:FillBlock(cf - UP * 21.5, Vector3.new(68, 40, 56), Enum.Material.Basalt)
					repaint(mid - Vector3.new(40, 0, 40) + UP * (y - 6), mid + Vector3.new(40, 0, 40) + UP * (y + 2), function(_: Vector3, cur: number): number?
						return if cur == 13 then SLOT_FLAG else nil
					end)
				end
				put("Landmarks", "FShrine", W(a + 20, -64) + UP * (y - 0.2), face(SIDE), 1.25)
				building("Stair", "FSmithy", W(a + 20, 68), -SIDE, 1.05, { roof = "swords", keep = true })
				put("Stair", "FRuneStone", W(a + 2, -44) + UP * y, face(SIDE) + 0.3, 1.0)
				put("Stair", "FRuneStone", W(a + 38, -46) + UP * y, face(SIDE) - 0.4, 0.85)
			end
		end
		task.wait()
	end
	-- lava falls down the flank cliffs, glowing either side of the climb
	for _, e in { { -420, 95, 1.6 }, { -250, -110, 1.9 }, { -140, 120, 1.4 }, { -520, -100, 1.2 } } do
		local p = W(e[1], e[2])
		local top = probe(p)
		if top then
			put("Lava", "FLavaFall", top.Position - UP * 46 * e[3], face(SIDE * -math.sign(e[2])), e[3])
		end
	end
	-- towers and cliff houses on the flanks above the stair, for the skyline
	for _, e in { { -560, 82, "FTower", 1.2 }, { -330, -96, "FTower", 1.35 }, { -190, 92, "FHouseA", 1.1 }, { -470, -80, "FHouseC", 1.1 }, { -90, -84, "FTower", 1.1 } } do
		building("Stair", e[3], W(e[1], e[2]), SIDE * -math.sign(e[2]) - ALONG * 0.3, e[4], { roof = if e[3] == "FTower" then "magic" else "neutral" })
	end
end

local function gateAndTunnel()
	local g = onGround(W(-14, 0)) :: Vector3
	put("Landmarks", "FGate", g - UP * 0.2, YAW_UP, 1)
	claim(W(-14, 0), 40)
	for a = 20, 130, 22 do
		for _, s in { -1, 1 } do
			local b = s * (34 + rng:NextNumber(-3, 3))
			local p = onGround(W(a + rng:NextNumber(-4, 4), b))
			if p then
				put("Props", if (a // 22) % 2 == 0 then "FBrazier" else "FLamp", p, face(SIDE * s) + math.pi / 2, 1)
			end
		end
	end
	for _ = 1, 18 do
		local a, s = rng:NextNumber(0, 140), if rng:NextNumber() < 0.5 then -1 else 1
		local p = onGround(W(a, s * rng:NextNumber(42, 50)))
		if p then
			put("Cliffs", pick({ "FCrystalA", "FCrystalB", "FCrystalB" }), p + UP * rng:NextNumber(0, 10), rng:NextNumber(0, 6.28), rng:NextNumber(1.2, 2.4))
		end
	end
end

-- ---------------------------------------------------------------- the caldera city

local BOWL = W(478, 0)


local function caldera()
	local heart = W(250, 10)
	plaza(heart, 60, SLOT_FLAG)
	-- the king's forge hall at the back, the great furnace by the lava pool
	local hall = landmark("FHall", 690, -70, -ALONG + SIDE * 0.25, 1.35, "magic")
	if hall then
		-- the facade faces away from the lava glow, so it gets its own fire
		local at = hall:GetPivot()
		for _, side in { -1, 1 } do
			local p = at:PointToWorldSpace(Vector3.new(side * 20, 0, -62))
			local g = onGround(p)
			if g then
				put("Landmarks", "FBrazier", g, 0, 1.3)
				claim(p, 3)
			end
		end
		light(at:PointToWorldSpace(Vector3.new(0, 30, -66)), hall, LAMP, 60, 1.4)
	end
	-- the lava lake: a sunken disc of molten rock joined to the old pool by a channel
	local lake = W(575, 120)
	local pool = W(465, 195)
	local floor = (onGround(lake) or lake + UP * 256).Y
	local function sink(at: Vector3, radius: number)
		terrain:FillCylinder(CFrame.new(at.X, floor + 5, at.Z), 14, radius + 1, Enum.Material.Air)
		terrain:FillCylinder(CFrame.new(at.X, floor - 6, at.Z), 8, radius, Enum.Material.CrackedLava)
	end
	sink(lake, 52)
	local run = (pool - lake) * Vector3.new(1, 0, 1)
	for t = 0, 1, 0.08 do
		sink(lake:Lerp(pool, t), 9)
	end
	claim(lake, 56)
	claim(lake:Lerp(pool, 0.5), 20)
	local glow = Instance.new("Folder")
	glow.Name = "LavaLake"
	glow.Parent = group("Lava")
	for i = 0, 5 do
		local a = i / 6 * math.pi * 2
		light(lake + Vector3.new(math.cos(a) * 28, floor - 3 - lake.Y, math.sin(a) * 28), glow, LAVA_LIGHT, 60, 3)
		if i % 2 == 0 then
			smoke(lake + Vector3.new(math.cos(a) * 30, floor - 3 - lake.Y, math.sin(a) * 30), glow, 2)
		end
	end
	light(lake + Vector3.new(0, floor - 3 - lake.Y, 0), glow, LAVA_LIGHT, 60, 3)
	-- a bridge carries the smiths' lane over the channel
	local mid = lake:Lerp(pool, 0.5)
	-- the span runs along its local X, so it faces down the channel
	put("Landmarks", "FBridgeS", Vector3.new(mid.X, floor + 0.6 - 15.7, mid.Z), face(run), 1.0)
	landmark("FFoundry", 520, 245, (lake - W(520, 245)) * Vector3.new(1, 0, 1), 1.8, "unclaimed")
	for _, e in { { 600, 250, 1.8 }, { 470, 290, 1.5 }, { 660, 180, 1.3 } } do
		building("Landmarks", "FChimney", W(e[1], e[2]), -ALONG, e[3], {})
	end
	put("Landmarks", "FShrine", (onGround(W(430, -150)) or W(430, -150)) - UP * 0.3, face(W(430, -150) - BOWL), 1.1)
	-- slag aqueduct from the lake toward the great furnace
	local from, to = lake + ((W(520, 245) - lake) * Vector3.new(1, 0, 1)).Unit * 60, W(528, 222)
	for i = 0, 1 do
		local p = from:Lerp(to, (i + 0.5) / 2)
		local gp = onGround(p)
		if gp then
			put("Landmarks", "FAqueduct", gp - UP * 2, face(((to - from) * Vector3.new(1, 0, 1)).Unit:Cross(UP)), 1)
		end
	end
	-- avenue from the tunnel to the hall, bending round the pool side
	local avenue = street({ { 140, 0 }, { 230, 15 }, { 330, -25 }, { 440, -40 }, { 560, -60 }, { 640, -66 } }, 9, "caldera")
	pave(avenue)
	frontage(avenue, 0.85)
	for _, route in { { { 300, 110 }, { 400, 135 }, { 502, 150 } }, { { 548, 165 }, { 610, 215 }, { 640, 270 } } } do
		local ring = street(route, 7, "smiths")
		pave(ring)
		frontage(ring, 0.8)
	end
	local west = street({ { 260, -120 }, { 340, -180 }, { 460, -230 }, { 580, -200 }, { 660, -150 } }, 7, "rune")
	pave(west)
	frontage(west, 0.85)
	-- the tiers up the crater wall, houses facing the middle
	local made = 0
	for _ = 1, 1400 do
		if made >= 120 then
			break
		end
		local ang = rng:NextNumber(0, math.pi * 2)
		local r = rng:NextNumber(0.5, 0.97)
		local a, b = 478 + math.cos(ang) * 0.27 * 1406 * r, math.sin(ang) * 0.25 * 1406 * r
		if a < 160 and math.abs(b) < 80 then
			continue
		end
		local p = W(a, b)
		local name, roof = choose("caldera")
		local m = building("Buildings", name, p, (BOWL - p) * Vector3.new(1, 0, 1) + Vector3.new(rng:NextNumber(-25, 25), 0, rng:NextNumber(-25, 25)), rng:NextNumber(0.95, 1.2), { roof = roof, below = 336 })
		if m then
			made += 1
			if rng:NextNumber() < 0.4 then
				yard(m, "caldera")
			end
		end
	end
	-- crystal veins along the cavern wall under the rim
	for _ = 1, 70 do
		local ang = rng:NextNumber(0, math.pi * 2)
		local p = W(478 + math.cos(ang) * 0.27 * 1406 * rng:NextNumber(0.95, 1.12), math.sin(ang) * 0.25 * 1406 * rng:NextNumber(0.95, 1.12))
		local hit = probe(p)
		if hit and hit.Material ~= Enum.Material.Water then
			put("Cliffs", pick({ "FCrystalA", "FCrystalB" }), hit.Position + UP * rng:NextNumber(-2, 18), rng:NextNumber(0, 6.28), rng:NextNumber(1.2, 3.2))
		end
	end
	for _ = 1, 40 do
		local p = BOWL + Vector3.new(rng:NextNumber(-260, 260), 0, rng:NextNumber(-260, 260))
		place("Props", pick({ "FLamp", "FBrazierLow", "Barrel", "FCoal", "FBannerS", "FBannerM", "Sakura" }), p, rng:NextNumber(0, 6.28), nil, 3)
	end
end

-- ---------------------------------------------------------------- wilds

local function wilds()
	local made = { rocks = 0, trees = 0 }
	for _ = 1, 9000 do
		if made.rocks >= 700 and made.trees >= 420 then
			break
		end
		local x, z = rng:NextNumber(-1400, 1400), rng:NextNumber(-1400, 1400)
		local p = CENTRE + Vector3.new(x, 0, z)
		local hit = probe(p)
		if not dry(hit) then
			continue
		end
		local h = (hit :: RaycastResult).Position
		local m = (hit :: RaycastResult).Material
		local e = probe(p + Vector3.new(8, 0, 0))
		local n = probe(p + Vector3.new(0, 0, 8))
		local slope = if e and n then math.max(math.abs(e.Position.Y - h.Y), math.abs(n.Position.Y - h.Y)) / 8 else 1
		local paved = m == Enum.Material.Cobblestone or m == Enum.Material.Asphalt
		-- the caldera wall is sheer and overhung; dressing there reads as floating
		if ((h - BOWL) * Vector3.new(1, 0, 1)).Magnitude < 560 and h.Y > 290 then
			continue
		end
		if slope > 0.45 and made.rocks < 700 and free(h, 9) then
			made.rocks += 1
			local big = rng:NextNumber()
			local name = if big < 0.3 then "FBasaltA" elseif big < 0.65 then "FBasaltB" elseif big < 0.85 then "FBasaltC" else pick({ "RockA", "RockB", "RockC" })
			local k = if name:sub(1, 1) == "R" then rng:NextNumber(1.4, 2.6) else rng:NextNumber(0.8, 1.6)
			put("Cliffs", name, h - UP * (if name:sub(1, 1) == "R" then 3 * k else 1.5), rng:NextNumber(0, 6.28), k)
			claim(h, 10)
		elseif slope < 0.45 and not paved and made.trees < 420 and free(h, 5) then
			made.trees += 1
			local name = if h.Y < 70 then pick({ "FPine", "FPine", "FPineB", "OakB" }) elseif h.Y < 200 then pick({ "FPineB", "FDeadTree", "Sakura", "FPine" }) else pick({ "FDeadTree", "FDeadTreeB", "FDeadTreeB" })
			put("Trees", name, h - UP * 0.5, rng:NextNumber(0, 6.28), rng:NextNumber(0.85, 1.5))
			claim(h, 5)
			for _ = 1, rng:NextInteger(0, 3) do
				local q = h + Vector3.new(rng:NextNumber(-9, 9), 0, rng:NextNumber(-9, 9))
				local g = onGround(q)
				if g then
					put("Greenery", pick({ "BushB", "BushA", "FlowersP", "BushB" }), g, rng:NextNumber(0, 6.28), rng:NextNumber(0.6, 1.2))
				end
			end
		end
		if made.rocks + made.trees > 0 and (made.rocks + made.trees) % 30 == 0 then
			task.wait()
		end
	end
	-- glowing crystals and steam where the lava flows run
	local lava = 0
	for _ = 1, 3000 do
		if lava >= 46 then
			break
		end
		local p = CENTRE + Vector3.new(rng:NextNumber(-1400, 1400), 0, rng:NextNumber(-1400, 1400))
		local hit = workspace:Raycast(p + UP * 1000, Vector3.new(0, -1100, 0), ground)
		if hit and hit.Material == Enum.Material.CrackedLava and free(hit.Position, 24) then
			lava += 1
			claim(hit.Position, 24)
			local side = hit.Position + Vector3.new(rng:NextNumber(-14, 14), 0, rng:NextNumber(-14, 14))
			local g = workspace:Raycast(side + UP * 60, Vector3.new(0, -120, 0), ground)
			if g and g.Material ~= Enum.Material.CrackedLava and g.Material ~= Enum.Material.Water then
				put("Cliffs", pick({ "FCrystalA", "FCrystalB", "FBasaltC" }), g.Position, rng:NextNumber(0, 6.28), rng:NextNumber(1.0, 2.0))
			end
			local vent = Instance.new("Folder")
			vent.Name = "Steam"
			vent.Parent = group("Lava")
			light(hit.Position + UP * 4, vent, LAVA_LIGHT, 40, 2.5)
			if lava % 3 == 0 then
				smoke(hit.Position + UP * 2, vent, 1.4)
			end
		end
	end
end

-- ---------------------------------------------------------------- build

local LANDING_STREETS = {
	{ { { -1395, 25 }, { -1300, 40 }, { -1200, 85 }, { -1105, 96 }, { -1000, 62 }, { -905, 74 }, { -815, 44 }, { -745, 20 } }, 11, "smiths" },
	{ { { -1105, 96 }, { -1062, 196 }, { -1012, 300 }, { -935, 378 }, { -858, 452 }, { -778, 520 }, { -700, 556 } }, 8, "smiths" },
	{ { { -1190, 64 }, { -1150, -58 }, { -1092, -160 }, { -1010, -232 }, { -935, -262 } }, 8, "foundry" },
	{ { { -905, -215 }, { -882, -70 }, { -900, 72 }, { -872, 205 }, { -842, 322 }, { -858, 452 } }, 7, "homes" },
	{ { { -780, -230 }, { -742, -122 }, { -730, -50 } }, 7, "market" },
	{ { { -720, 90 }, { -742, 190 }, { -772, 300 }, { -735, 420 }, { -700, 556 } }, 7, "homes" },
	{ { { -1300, 40 }, { -1288, -88 }, { -1250, -180 }, { -1190, -250 } }, 7, "harbour" },
	{ { { -1290, 150 }, { -1252, 262 }, { -1196, 360 }, { -1120, 430 } }, 7, "harbour" },
	{ { { -1050, 300 }, { -1085, 420 }, { -1062, 540 }, { -1000, 640 }, { -920, 700 } }, 6, "homes" },
	{ { { -1012, 300 }, { -960, 220 }, { -905, 74 } }, 6, "homes" },
	{ { { -858, 452 }, { -930, 560 }, { -1000, 640 } }, 6, "rune" },
	{ { { -780, 520 }, { -820, 640 }, { -760, 720 } }, 6, "rune" },
	{ { { -1150, -58 }, { -1220, -130 }, { -1280, -260 }, { -1250, -380 } }, 6, "harbour" },
	{ { { -1010, -232 }, { -1060, -330 }, { -1150, -400 } }, 6, "foundry" },
}

function ForgeVibeBuild.build()
	VibeBuild.variants()
	vibeKit = VibeBuild.loadKit()
	local model = InsertService:LoadAsset(KIT)
	forgeKit = {}
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") then
			forgeKit[d.Name] = d
		end
	end
	local backup = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	for _, name in { "ForgeTown", "ForgeDressing", "ForgeGrandStair" } do
		local old = workspace:FindFirstChild(name)
		if old then
			old.Name = name .. "BoxKit"
			old.Parent = backup
		end
	end
	local previous = workspace:FindFirstChild("ForgeVibe")
	if previous then
		previous:Destroy()
	end
	ground.FilterDescendantsInstances = { workspace.Terrain }
	rng = Random.new(1717)
	grid, folders, count = {}, {}, 0
	stats = { buildings = 0, enterable = 0 }
	root = Instance.new("Folder")
	root.Name = "ForgeVibe"
	for _, keep in { "ForgeCity", "ForgeDock" } do
		local f = workspace:FindFirstChild(keep)
		if f then
			local list = if f:IsA("Model") and keep == "ForgeDock" then { f } else f:GetChildren()
			for _, m in list do
				if m:IsA("Model") then
					local cf, size = m:GetBoundingBox()
					claim(cf.Position, math.max(size.X, size.Z) / 2 + 4)
				end
			end
		end
	end
	slots()
	skin()
	market()
	harbour()
	foundryYard()
	local streets = {}
	for _, s in LANDING_STREETS do
		local st = street(s[1], s[2], s[3])
		pave(st)
		table.insert(streets, st)
	end
	for _, st in streets do
		frontage(st, if st.mix == "homes" or st.mix == "rune" then 0.8 else 0.9)
	end
	infill(W(-960, 560), 140, 26, "rune", W(-900, 450))
	infill(W(-1100, 260), 120, 22, "homes", nil)
	infill(W(-820, 200), 110, 18, "homes", nil)
	infill(W(-1180, -300), 110, 16, "harbour", nil)
	infill(W(-800, -330), 90, 12, "homes", nil)
	grandStair()
	gateAndTunnel()
	caldera()
	wilds()
	-- only the silhouettes seen from across the island stay loaded
	for _, m in group("Landmarks"):GetChildren() do
		if m:IsA("Model") and (m.Name == "FGate" or m.Name == "FHall" or m.Name == "FMonument" or (m.Name == "FFoundry" and (m:GetAttribute("Size") :: number) > 1.5)) then
			m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		end
	end
	root.Parent = workspace
	local houses = {}
	for _, d in root:GetDescendants() do
		if d:IsA("Model") and d.Name:match("^FHouse") then
			table.insert(houses, d)
		end
	end
	local rocks = root:FindFirstChild("Cliffs")
	if rocks then
		VibeBuild.clearRooms(houses, rocks)
	end
	return { placed = count, buildings = stats.buildings, enterable = stats.enterable, parts = #root:GetDescendants() }
end

return ForgeVibeBuild
