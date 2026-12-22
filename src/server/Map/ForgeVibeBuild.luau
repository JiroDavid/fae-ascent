--!strict
-- The Forge laid out street first like old Kyoto: cobbled lanes along the terraces, stair roads between them, a slag
-- channel with stone bridges, forge squares, and every house fronting a street with its doorway kept clear.
-- Run from Studio, not at game start: require(ForgeVibeBuild).build()
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local VibeBuild = require(script.Parent.VibeBuild) :: any
local ForgeData = require(script.Parent.ForgeVibeData) :: any
local StreetData = require(script.Parent.ForgeStreetData) :: any
local Shape = require(script.Parent.ForgeBuild) :: any
local Streets = require(script.Parent.ForgeStreets) :: any
local Flora = require(script.Parent.Flora) :: any
local LightPass = require(script.Parent.LightPass) :: any
local Training = require(script.Parent.ForgeTraining) :: any
local Blocks = require(script.Parent.ForgeBlocks) :: any

local ForgeVibeBuild = {}

local KIT = 94367484481366
local STREET_KIT = 100798203676095
local SCALE = 1.6
local CENTRE: Vector3 = Shape.Centre
local ALONG = Vector3.new(0.49972245349, 0, -0.866185586049)
local SIDE = Vector3.new(-0.866185586049, 0, -0.49972245349)
local UP = Vector3.yAxis
local NAN = 0 / 0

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
-- the kit's blue cloth is off the ember palette: an oxblood field (charcoal reads blue-black at night),
-- and the banner's cream panel in dark gold
local CLOTH_FIX: { [string]: Color3 } = {
	ClothBlue = Color3.fromRGB(92, 40, 32),
}
local BANNER_CLOTH: { [string]: Color3 } = {
	Sail = Color3.fromRGB(150, 106, 48),
}
local LAMP = Color3.fromRGB(255, 150, 70)
-- the kit anvil stands about 7 studs at piece scale; this brings its face to a smith's waist
local ANVIL_K = 0.55
local LAVA_LIGHT = Color3.fromRGB(255, 96, 32)
local RUNE_LIGHT = Color3.fromRGB(170, 110, 255)
NEON.Ember = Color3.fromRGB(255, 112, 40)

local forgeKit: { [string]: MeshPart } = {}
local vibeKit: { [string]: MeshPart }
local rng = Random.new(1717)
local count = 0
local missing: { [string]: boolean } = {}
local stats = { seats = 0, npcs = 0, lights = 0 }
local terrain = workspace.Terrain

local function W(a: number, b: number): Vector3
	return CENTRE + ALONG * a + SIDE * b
end

local function P(a: number, b: number, y: number?): Vector3
	local w = W(a, b)
	return Vector3.new(w.X, y or NAN, w.Z)
end

local function face(dir: Vector3): number
	return math.atan2(-dir.X, -dir.Z)
end

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local YAW_UP = face(-ALONG)

local function pick<T>(list: { T }): T
	return list[rng:NextInteger(1, #list)]
end

-- rays start a little over the designed ground and under any rock roof, so the caldera's overhang never reads as floor
local function hintY(x: number, z: number): number
	local g, roof = Shape.sample(x - CENTRE.X, z - CENTRE.Z)
	local top = math.max(g, 0) + 60
	if roof and roof < top then
		top = math.max(roof - 1, g + 4)
	end
	return top
end

local function roofY(x: number, z: number): number
	local _, roof = Shape.sample(x - CENTRE.X, z - CENTRE.Z)
	return roof or math.huge
end

local ground = RaycastParams.new()
ground.FilterType = Enum.RaycastFilterType.Include

local function probe(p: Vector3): RaycastResult?
	local top = hintY(p.X, p.Z)
	return workspace:Raycast(Vector3.new(p.X, top, p.Z), Vector3.new(0, -(top + 60), 0), ground)
end

local function dry(hit: RaycastResult?): boolean
	return hit ~= nil
		and hit.Material ~= Enum.Material.Water
		and hit.Material ~= Enum.Material.CrackedLava
		and hit.Position.Y > 2
end

local function onGround(p: Vector3): Vector3?
	local hit = probe(p)
	if dry(hit) then
		return (hit :: RaycastResult).Position
	end
	return nil
end

local function free(p: Vector3, r: number): boolean
	return Streets.free(p, r) and not Streets.inZone(p, r + 1) and not Streets.inBox(p, r)
end

local function claim(p: Vector3, r: number)
	Streets.claim(p, r, "old")
end

local group = function(name: string): Folder
	return Streets.group(name)
end

-- ---------------------------------------------------------------- pieces

local function pieceData(name: string): any
	return ForgeData.pieces[name] or StreetData.pieces[name]
end

local function colliderData(name: string): any
	return ForgeData.colliders[name] or StreetData.colliders[name]
end

local function markData(name: string): any
	return StreetData.marks and StreetData.marks[name]
end

local function matData(mat: string): any
	return ForgeData.mats[mat] or StreetData.mats[mat]
end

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
	local info = matData(mat)
	part.Color = if mat == "Sail"
		then Color3.fromRGB(168, 138, 106)
		else Color3.fromRGB(info.tint[1], info.tint[2], info.tint[3])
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
	stats.lights += 1
end

local function smoke(at: Vector3, parent: Instance, big: number)
	local h = holder("Chimney", CFrame.new(at), parent)
	local puff = Instance.new("ParticleEmitter")
	puff.Texture = "rbxasset://textures/particles/smoke_main.dds"
	puff.Color = ColorSequence.new(Color3.fromRGB(96, 86, 84), Color3.fromRGB(60, 56, 58))
	puff.Size = NumberSequence.new(1.6 * big, 9 * big)
	puff.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.55),
		NumberSequenceKeypoint.new(0.6, 0.8),
		NumberSequenceKeypoint.new(1, 1),
	})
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
	flame.Size =
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.5 * big), NumberSequenceKeypoint.new(1, 0.2 * big) })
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
local function lightColour(name: string): Color3
	if name:match("^FCrystal") or name == "FRuneStone" or name == "FShrine" then
		return RUNE_LIGHT
	elseif name == "FLavaFall" or name == "FAqueduct" or name == "FSVent" then
		return LAVA_LIGHT
	end
	return LAMP
end

-- one forge piece; kv stretches it along its own axes
local function forgePiece(name: string, at: CFrame, kv: Vector3): Model
	if name == "FAnvil" then
		kv *= ANVIL_K
	end
	local data = pieceData(name)
	local model = Instance.new("Model")
	model.Name = name
	local u = kv * SCALE
	for _, mesh in data.meshes do
		local mat: string = mesh[1]
		if Flora.isCard(mat) then
			Flora.card(model, name, mat, at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * u), u, "forge")
			if not Flora.keepsCard(name, mat) then
				continue
			end
		end
		local source = forgeKit[name .. "__" .. mat]
		if not source then
			missing[name] = true
			continue
		end
		local part = source:Clone()
		part:ClearAllChildren()
		part.Name = mat
		dress(part, mat)
		if Flora.isCard(mat) then
			Flora.foliage(part, "forge")
		end
		if name:match("^FBanner") or name == "FLavaFall" then
			part.DoubleSided = true
		end
		local cloth = (if name:match("^FBanner") then BANNER_CLOTH[mat] else nil) or CLOTH_FIX[mat]
		if cloth then
			part.Color = cloth
		end
		part.Size = source.Size * u
		part.CFrame = at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * u)
		part.Parent = model
	end
	local boxes = colliderData(name)
	if boxes then
		for _, mesh in model:GetChildren() do
			if mesh:IsA("BasePart") then
				mesh.CanCollide = false
			end
		end
		for _, box in boxes do
			local wall = Instance.new("Part")
			wall.Name = "Collider"
			wall.Anchored = true
			wall.CanTouch = false
			wall.CastShadow = false
			wall.Transparency = 1
			local turned = math.abs(math.sin(box[7])) > 0.7
			local su = if turned then Vector3.new(u.Z, u.Y, u.X) else u
			wall.Size = Vector3.new(box[4], box[5], box[6]) * su
			wall.CFrame = at
				* CFrame.new(Vector3.new(box[1], box[2], box[3]) * u)
				* CFrame.Angles(0, box[7], 0)
				* CFrame.Angles(0, 0, box[8])
			wall.Parent = model
		end
	end
	local k = kv.X
	local glowColour = lightColour(name)
	for _, l in data.lights do
		light(
			at:PointToWorldSpace(Vector3.new(l[1], l[2], l[3]) * u),
			model,
			glowColour,
			if glowColour == LAMP then 22 else 30,
			if glowColour == LAMP then 1.6 else 2.2
		)
	end
	for _, f in data.fires do
		fire(
			at:PointToWorldSpace(Vector3.new(f[1], f[2], f[3]) * u),
			model,
			k * (if name == "FFoundry" or name == "FGate" then 2.2 else 1)
		)
	end
	for _, s in data.smoke do
		smoke(
			at:PointToWorldSpace(Vector3.new(s[1], s[2], s[3]) * u),
			model,
			k * (if name == "FChimney" or name == "FFoundry" then 1.8 else 1)
		)
	end
	for _, m in markData(name) or {} do
		local cf = at * CFrame.new(Vector3.new(m[2], m[3], m[4]) * u) * CFrame.Angles(0, m[5], 0)
		if m[1] == "Seat" then
			local seat = Instance.new("Seat")
			seat.Name = "Seat"
			seat.Anchored = true
			seat.CanCollide = false
			seat.Transparency = 1
			seat.Size = Vector3.new(2, 0.4, 2)
			seat.CFrame = cf * CFrame.new(0, -0.2, 0)
			seat.Parent = model
			stats.seats += 1
		elseif m[1] == "Npc" or m[1] == "Counter" then
			local spot = holder(
				if m[1] == "Npc" then "NpcSpot" else "Counter",
				cf + UP * (if m[1] == "Npc" then 3 else 0),
				model
			)
			spot:SetAttribute("Forge", true)
			if m[1] == "Npc" then
				stats.npcs += 1
			end
		end
	end
	local props = ForgeData.props[name] or StreetData.props[name]
	if props then
		local box = Instance.new("Folder")
		box.Name = "Props"
		box.Parent = model
		for _, prop in props do
			local cf = at * CFrame.new(Vector3.new(prop[2], prop[3], prop[4]) * u) * CFrame.Angles(0, prop[5], 0)
			forgePiece(prop[1], cf, Vector3.one * k).Parent = box
		end
	end
	return model
end

local function vibePiece(name: string, at: CFrame, kv: Vector3): Model
	local model = VibeBuild.piece(vibeKit, name, at, kv, SCALE, "forge")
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

local function make(name: string, at: CFrame, kv: Vector3): Model
	local model = if pieceData(name) then forgePiece(name, at, kv) else vibePiece(name, at, kv)
	model.WorldPivot = at
	model:SetAttribute("Size", kv.X)
	count += 1
	if count % 25 == 0 then
		task.wait()
	end
	return model
end

local function put(where: string, name: string, pos: Vector3, yaw: number, size: any?, roof: string?): Model
	local kv: Vector3 = if typeof(size) == "Vector3"
		then size
		elseif typeof(size) == "number" then Vector3.one * size
		else Vector3.one
	local model = make(name, CFrame.new(pos) * CFrame.Angles(0, yaw, 0), kv)
	if roof then
		local colour = pick(ROOFS[roof])
		for _, d in model:GetDescendants() do
			if d:IsA("MeshPart") and d.Name == "Slate" then
				d.Color = colour
			end
		end
	end
	model:SetAttribute("Base", pos.Y)
	model.Parent = group(where)
	return model
end

local function place(where: string, name: string, p: Vector3, yaw: number, k: number?, r: number?): Model?
	local g = onGround(p)
	if not g or not free(p, r or 2) then
		return nil
	end
	claim(p, r or 2)
	return put(where, name, g, yaw, k)
end

-- a fixed building on its own levelled pad: landmarks, foundries, towers
local function landmark(
	where: string,
	name: string,
	a: number,
	b: number,
	front: Vector3,
	k: number,
	roof: string?,
	y: number?
): Model?
	for ring = 0, 3 do
		for i = 0, (if ring == 0 then 0 else 7) do
			local ang = i / 8 * math.pi * 2
			local p = W(a, b) + Vector3.new(math.cos(ang), 0, math.sin(ang)) * ring * 12
			local base = y
				or (function(): number
					local g = onGround(p)
					return if g then g.Y - 0.3 else NAN
				end)()
			if base == base then
				local m = Streets.landmark(
					where,
					name,
					Vector3.new(p.X, base, p.Z),
					face(front),
					k,
					{ roof = roof, village = "Forge" }
				)
				if m then
					return m
				end
			end
		end
	end
	warn("no ground for " .. name .. " at " .. a .. "," .. b)
	return nil
end

-- ---------------------------------------------------------------- house mixes

-- { name, weight, roof, kmin, kmax }: fewer, larger buildings; F-names without a kit piece are ForgeBlocks blocks
Streets.MIX = {
	harbour = {
		{ "FWorkshopRow", 2, "neutral", 0.95, 1.02 },
		{ "FTradeHall", 2, "unclaimed", 0.95, 1.05 },
		{ "FWarehouse", 2, "unclaimed", 1.3, 1.45 },
		{ "FShop", 2, "neutral", 1.35, 1.5 },
		{ "FTenementCourt", 1, "neutral", 0.95, 1.05 },
		{ "FHouseD", 1, "unclaimed", 1.25, 1.4 },
	},
	civic = {
		{ "FShop", 3, "neutral", 1.4, 1.6 },
		{ "FWorkshopRow", 2, "neutral", 0.95, 1.02 },
		{ "FForgeHall", 2, "swords", 1.4, 1.55 },
		{ "FHouseD", 2, "neutral", 1.3, 1.45 },
		{ "FTerrace", 1, "neutral", 1.35, 1.5 },
		{ "FForgeRow", 1, "swords", 0.95, 1.02 },
		{ "FGuildHall", 1, "neutral", 0.95, 1.05 },
		{ "FMarketHall", 1, "neutral", 0.95, 1.02 },
		{ "FTenementCourtB", 1, "neutral", 0.95, 1.05 },
	},
	smiths = {
		{ "FForgeRow", 3, "swords", 0.95, 1.03 },
		{ "FFoundryWorks", 2, "swords", 0.95, 1.05 },
		{ "FSmithYard", 2, "swords", 0.95, 1.08 },
		{ "FForgeHall", 2, "swords", 1.3, 1.5 },
		{ "FTerrace", 1, "neutral", 1.3, 1.4 },
		{ "FHouseD", 1, "neutral", 1.2, 1.35 },
	},
	market = {
		{ "FWorkshopRow", 2, "neutral", 0.95, 1.02 },
		{ "FShop", 3, "neutral", 1.35, 1.55 },
		{ "FMarketHall", 1, "neutral", 0.95, 1.02 },
		{ "FTenementCourt", 1, "neutral", 0.95, 1.05 },
		{ "FHouseD", 1, "neutral", 1.25, 1.4 },
		{ "FTerrace", 1, "magic", 1.3, 1.4 },
	},
	homes = {
		{ "FTenementRow", 3, "neutral", 0.95, 1.02 },
		{ "FTenementRowB", 3, "neutral", 0.95, 1.02 },
		{ "FTenementCourt", 3, "neutral", 0.95, 1.08 },
		{ "FTenementCourtB", 3, "neutral", 0.95, 1.08 },
		{ "FTenementRise", 2, "neutral", 0.95, 1.05 },
		{ "FTerrace", 1, "neutral", 1.3, 1.45 },
		{ "FHouseA", 1, "neutral", 1.25, 1.38 },
	},
	rune = {
		{ "FTenementRowB", 2, "magic", 0.95, 1.02 },
		{ "FTenementCourtB", 2, "magic", 0.95, 1.05 },
		{ "FHouseC", 2, "magic", 1.3, 1.45 },
		{ "FTerrace", 1, "magic", 1.3, 1.45 },
		{ "FShop", 1, "magic", 1.3, 1.45 },
	},
	foundry = {
		{ "FFoundryWorks", 3, "swords", 0.95, 1.05 },
		{ "FWarehouse", 2, "unclaimed", 1.35, 1.5 },
		{ "FGarrison", 1, "swords", 0.95, 1 },
	},
	caldera = {
		{ "FForgeRow", 2, "swords", 0.95, 1.02 },
		{ "FWorkshopRow", 1, "neutral", 0.95, 1.02 },
		{ "FForgeHall", 2, "swords", 1.35, 1.5 },
		{ "FShop", 2, "neutral", 1.35, 1.5 },
		{ "FTenementCourt", 1, "magic", 0.95, 1.02 },
		{ "FGuildHall", 1, "neutral", 0.95, 1 },
		{ "FSmithYard", 1, "swords", 0.95, 1.02 },
		{ "FHouseD", 1, "magic", 1.25, 1.35 },
	},
	flank = {
		{ "FTenementRow", 2, "neutral", 0.92, 1.0 },
		{ "FHouseD", 2, "neutral", 1.1, 1.22 },
		{ "FHouseA", 2, "neutral", 1.1, 1.22 },
		{ "FHouseC", 2, "unclaimed", 1.15, 1.28 },
		{ "FShop", 1, "neutral", 1.15, 1.3 },
		{ "FTerrace", 1, "neutral", 1.15, 1.3 },
		{ "FHouseB", 1, "neutral", 1.2, 1.3 },
	},
	flankrune = {
		{ "FHouseC", 2, "magic", 1.15, 1.3 },
		{ "FTerrace", 1, "magic", 1.15, 1.3 },
		{ "FShop", 1, "magic", 1.15, 1.28 },
	},
	flanksmith = {
		{ "FForgeRow", 2, "swords", 0.92, 1.0 },
		{ "FForgeHall", 2, "swords", 1.15, 1.3 },
		{ "FSmithy", 2, "swords", 1.15, 1.3 },
		{ "FTerrace", 1, "neutral", 1.15, 1.25 },
	},
}
Streets.GAP = { inner = { 1.5, 3.5 }, group = { 12, 22 }, run = { 1, 3 } }

-- the new house types only join the mixes once their kit is loaded
local function pruneMixes()
	for _, list in Streets.MIX do
		for i = #list, 1, -1 do
			local name = list[i][1]
			if Blocks.isBlock(name) then
				continue
			end
			if not pieceData(name) or not forgeKit[name .. "__" .. pieceData(name).meshes[1][1]] then
				table.remove(list, i)
			end
		end
	end
end

-- ---------------------------------------------------------------- the districts, street first

-- streets running toward +b have side 1 uphill (+a); streets running toward +a have side 1 toward -b
-- the processional road runs straight up the island's axis (b = 0) from the old dock to the foot of the grand stair;
-- the contour streets cross it at shared points so their levels agree
local LOWER = {
	name = "LowerTown",
	streets = {
		{
			name = "EmberWay",
			width = 18,
			houses = { 1, -1 },
			mix = "civic",
			lamps = 40,
			processional = true,
			pts = {
				P(-1362, 0, 10.5),
				P(-1325, 0, 10.5),
				P(-1180, 0),
				P(-1092, 0),
				P(-1002, 0),
				P(-852, 0),
				P(-738, 0),
			},
		},
		{
			name = "QuayRow",
			width = 14,
			houses = { 1 },
			mix = "harbour",
			lamps = 28,
			pts = {
				P(-1318, -250, 10.5),
				P(-1324, -150, 10.5),
				P(-1325, -60, 10.5),
				P(-1325, 0, 10.5),
				P(-1322, 60, 10.5),
				P(-1314, 150, 10.5),
			},
		},
		{
			name = "LowerLane",
			width = 12,
			houses = { 1, -1 },
			mix = "homes",
			lamps = 28,
			pts = {
				P(-1185, -420),
				P(-1178, -300),
				P(-1170, -180),
				P(-1178, -80),
				P(-1180, 0),
				P(-1176, 80),
				P(-1172, 150),
				P(-1160, 270),
				P(-1150, 380),
			},
		},
		{
			name = "SlagRow",
			width = 28,
			canal = 9.6,
			houses = { 1, -1 },
			mix = "smiths",
			lamps = 30,
			pts = {
				P(-1085, -380),
				P(-1078, -250),
				P(-1082, -120),
				P(-1092, 0),
				P(-1080, 120),
				P(-1070, 250),
				P(-1075, 360),
			},
		},
		{
			name = "AnvilStreet",
			width = 12,
			houses = { 1, -1 },
			mix = "smiths",
			lamps = 26,
			pts = {
				P(-1000, -500),
				P(-1004, -400),
				P(-998, -300),
				P(-990, -180),
				P(-1000, -80),
				P(-1002, 0),
				P(-1004, 80),
				P(-996, 180),
				P(-990, 300),
				P(-1000, 420),
				P(-990, 520),
			},
		},
		{
			name = "BellStreet",
			width = 12,
			houses = { 1, -1 },
			mix = "market",
			lamps = 26,
			pts = {
				P(-850, -260),
				P(-846, -150),
				P(-852, -70),
				P(-852, 0),
				P(-850, 130),
				P(-845, 250),
				P(-850, 370),
				P(-860, 480),
				P(-858, 560),
			},
		},
		{
			name = "UpperLane",
			width = 12,
			houses = { 1, -1 },
			mix = "rune",
			lamps = 28,
			pts = { P(-775, 140), P(-780, 260), P(-772, 380), P(-768, 500), P(-775, 610) },
		},
		{
			name = "WestStair",
			width = 11,
			houses = { 1, -1 },
			mix = "homes",
			lamps = 24,
			pts = {
				P(-1250, -260),
				P(-1178, -300),
				P(-1110, -330),
				P(-1050, -300),
				P(-998, -300),
				P(-940, -330),
				P(-880, -380),
				P(-830, -440),
			},
		},
		{
			name = "NetStair",
			width = 11,
			houses = { 1, -1 },
			mix = "harbour",
			lamps = 24,
			pts = {
				P(-1290, 150),
				P(-1230, 200),
				P(-1160, 270),
				P(-1100, 230),
				P(-1050, 200),
				P(-990, 190),
				P(-920, 150),
				P(-850, 130),
			},
		},
		{
			name = "EastStair",
			width = 11,
			houses = { 1, -1 },
			mix = "homes",
			lamps = 24,
			pts = {
				P(-1150, 380),
				P(-1110, 420),
				P(-1050, 440),
				P(-1000, 420),
				P(-945, 430),
				P(-925, 380),
				P(-870, 390),
				P(-850, 370),
				P(-800, 380),
				P(-772, 380),
			},
		},
		{
			name = "RuneStair",
			width = 11,
			houses = { 1, -1 },
			mix = "rune",
			lamps = 24,
			pts = { P(-990, 520), P(-940, 560), P(-905, 590), P(-860, 580), P(-858, 560) },
		},
	},
	plazas = {
		{ c = P(-722, 0), r = 42, kind = "market", match = "EmberWay" },
		{ c = P(-1356, 0, 10.5), r = 26, kind = "arrival" },
		{ c = P(-1250, -46), r = 30, kind = "earthyard", match = "EmberWay" },
		{ c = P(-1034, 46), r = 28, kind = "anvilyard", match = "EmberWay" },
		{ c = P(-806, -42), r = 26, kind = "embercircle", match = "EmberWay" },
		{ c = P(-1092, 0), r = 16, kind = "crossing", match = "EmberWay" },
		{ c = P(-998, -300), r = 20, kind = "anvil" },
		{ c = P(-925, 380), r = 20, kind = "bell" },
		{ c = P(-858, 560), r = 16, kind = "shrine" },
		{ c = P(-820, -470), r = 30, kind = "foundry" },
	},
	-- set pieces that front the processional road, placed before the streets fill with buildings
	setPieces = {
		{ "FTower", -1306, 21, -1, 1.2, nil },
		{ "FTower", -1306, -21, 1, 1.2, nil },
		{ "FGuildHall", -1250, 12, 1, 1.0, "neutral" },
		{ "FGarrison", -930, 12, 1, 1.0, "swords" },
		{ "FMinersGuild", -930, -12, -1, 1.0, "unclaimed" },
	},
}

local function legs(sg: number, side: string)
	local list = {}
	local rows = { -628, -566, -506, -446, -388 }
	for i, a in rows do
		local pts = {}
		for j, b in { 130, 200, 270, 340, 405 } do
			table.insert(pts, P(a + (if j % 2 == 0 then 3 else -3) + (i % 2) * 2, sg * b))
		end
		table.insert(
			list,
			{
				name = side .. "Leg" .. i,
				width = 11,
				houses = { 1 },
				mix = if i < 3 then "flank" elseif sg > 0 then "flankrune" else "flanksmith",
				lamps = 26,
				pts = pts,
			}
		)
	end
	for i = 1, 4 do
		local a0, a1 = rows[i], rows[i + 1]
		local b = if i % 2 == 1 then 405 else 130
		local bend = b + (if i % 2 == 1 then 12 else -10)
		table.insert(
			list,
			{
				name = side .. "Steps" .. i,
				width = 11,
				houses = { 1 },
				mix = "flank",
				lamps = 22,
				pts = { P(a0 + (if i % 2 == 0 then 1 else -1), sg * b), P((a0 + a1) / 2, sg * bend), P(a1, sg * b) },
			}
		)
	end
	local linkFrom = if sg > 0 then P(-780, 260) else P(-850, -260)
	table.insert(
		list,
		{
			name = side .. "Link",
			width = 11,
			houses = { 1 },
			mix = "flank",
			lamps = 26,
			pts = { linkFrom, P(-720, sg * 258), P(-670, sg * 252), P(-631, sg * 270) },
		}
	)
	table.insert(
		list,
		{
			name = side .. "Foot",
			width = 11,
			houses = {},
			lamps = 30,
			pts = { P(-700, sg * 55), P(-662, sg * 95), P(-631, sg * 130) },
		}
	)
	-- side exits off the grand stair's first two landings, down or up to the nearest lane
	local S = Shape.Stair
	for n, leg in { [0] = -506, [1] = -388 } do
		local a = S.from + n * (S.run + S.landing) + S.run + 10
		local y = S.bottom + S.rise * (n + 1)
		table.insert(
			list,
			{
				name = side .. "Exit" .. n,
				width = 11,
				houses = {},
				lamps = 30,
				pts = { P(a, sg * 31, y), P(a + 14, sg * 75), P(leg - 1, sg * 130) },
			}
		)
	end
	return list
end

local FLANKS = {
	name = "StairFlanks",
	streets = {},
	plazas = {
		{ c = P(-566, -270), r = 14, kind = "shrine" },
		{ c = P(-446, 270), r = 14, kind = "brazier" },
	},
}
for _, s in legs(-1, "West") do
	table.insert(FLANKS.streets, s)
end
for _, s in legs(1, "East") do
	table.insert(FLANKS.streets, s)
end

local CALDERA = {
	name = "Caldera",
	streets = {
		{
			name = "KingsAvenue",
			width = 16,
			houses = { 1, -1 },
			mix = "caldera",
			lamps = 24,
			pts = {
				P(205, 0, 256),
				P(270, 8, 258),
				P(340, 0, 257),
				P(430, -14, 256),
				P(520, -38, 256),
				P(605, -56, 258),
			},
		},
		{
			name = "SlagCanal",
			width = 28,
			canal = 9.6,
			houses = { 1, -1 },
			mix = "smiths",
			lamps = 30,
			pts = { P(522, 150, 256), P(470, 168, 256), P(400, 166, 258), P(335, 160, 259), P(275, 150, 261) },
		},
		{
			name = "RuneRing",
			width = 12,
			houses = { 1, -1 },
			mix = "rune",
			lamps = 24,
			pts = {
				P(268, -50, 259),
				P(320, -150, 260),
				P(400, -188, 261),
				P(480, -198, 261),
				P(560, -170, 260),
				P(622, -128, 261),
			},
		},
		{
			name = "FurnaceLane",
			width = 11,
			houses = { 1, -1 },
			mix = "smiths",
			lamps = 24,
			pts = { P(340, 0, 257), P(352, 60, 257), P(362, 120, 258), P(368, 163, 258) },
		},
		{
			name = "LanternLane",
			width = 11,
			houses = { 1, -1 },
			mix = "caldera",
			lamps = 24,
			pts = { P(430, -14, 256), P(436, -80, 256), P(450, -140, 259), P(470, -196, 261) },
		},
		{
			name = "LakeLane",
			width = 12,
			houses = { 1, -1 },
			mix = "caldera",
			lamps = 24,
			pts = { P(520, -38, 256), P(528, 30, 255), P(505, 100, 255), P(478, 166, 256) },
		},
		{
			name = "TierStair",
			width = 11,
			houses = { 1, -1 },
			mix = "rune",
			lamps = 22,
			pts = { P(470, -196, 261), P(478, -222, 269), P(492, -246, 277) },
		},
		{
			name = "TierWalk",
			width = 11,
			houses = { 1, -1 },
			mix = "rune",
			lamps = 24,
			pts = { P(400, -236, 276), P(450, -242, 277), P(492, -246, 277), P(540, -232, 280) },
		},
		{
			name = "HallSide",
			width = 11,
			houses = { 1, -1 },
			mix = "caldera",
			lamps = 24,
			pts = { P(560, -170, 260), P(600, -110, 259), P(605, -56, 258) },
		},
	},
	plazas = {
		{ c = P(232, 4, 257), r = 26, kind = "brazier" },
		{ c = P(430, -14, 256), r = 18, kind = "bell" },
		{ c = P(640, -62, 258), r = 26, kind = "forecourt" },
		{ c = P(480, -198, 261), r = 16, kind = "shrine" },
		{ c = P(368, 163, 258), r = 14, kind = "anvil" },
	},
}

local DISTRICTS = { LOWER, FLANKS, CALDERA }

-- ---------------------------------------------------------------- squares

local function plazaPiece(where: string, name: string, at: Vector3, yaw: number, k: number?, half: number?)
	put(where, name, at, yaw, k or 1)
	Streets.reserveBox(CFrame.new(at) * CFrame.Angles(0, yaw, 0), Vector3.new(half or 3, 0, half or 3))
end

-- what stands in the middle of each kind of square
local function squareCentre(pz: any, c: Vector3)
	local kind = pz.kind
	if kind == "market" then
		plazaPiece("Landmarks", "FMonument", c - UP * 0.6, YAW_UP + 0.35, 1.15, 9)
		local monument = group("Landmarks"):FindFirstChild("FMonument") :: Model?
		if monument then
			monument.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		end
		-- watch towers either side of the stair foot, answering the pair at the dock gate
		for _, sgn in { -1, 1 } do
			local q = c + flat(ALONG) * 28 + flat(SIDE) * sgn * 38
			Streets.landmark(
				"Landmarks",
				"FTower",
				Vector3.new(q.X, c.Y - 0.2, q.Z),
				face(-SIDE * sgn),
				1.15,
				{ force = true, village = "Forge" }
			)
		end
	elseif kind == "bell" then
		local m = Streets.landmark(
			"Landmarks",
			if pieceData("FBellTower") and not missing.FBellTower then "FBellTower" else "FTower",
			c + flat(ALONG) * (pz.r * 0.35),
			YAW_UP + math.pi,
			1.0,
			{ force = true, pad = false, roof = "magic", village = "Forge", street = "square" }
		)
		if m then
			Streets.claim(c, 6, "plaza")
		end
	elseif kind == "anvil" then
		plazaPiece("Props", "FAnvil", c + Vector3.new(2, 0, 0), 0.4, 1.4, 2.5)
		plazaPiece("Props", "FBrazier", c - Vector3.new(4, 0, 3), 0, 1.1, 2)
		plazaPiece("Props", "FTrough", c + Vector3.new(-3, 0, 5), 1.2, 1.1, 2)
	elseif kind == "shrine" then
		local back = flat(ALONG)
		plazaPiece("Landmarks", "FSShrine", c + back * (pz.r * 0.4), YAW_UP, 1.2, 4)
	elseif kind == "brazier" then
		plazaPiece("Props", "FBrazier", c, 0, 1.4, 3)
	elseif kind == "quay" then
		for _, e in { { -6, 4, 0.4 }, { 8, -3, 2.1 } } do
			plazaPiece("Props", "FCrane", c + Vector3.new(e[1], 0, e[2]), e[3], 1.0, 4)
		end
	elseif kind == "arrival" then
		-- the landing square: quest board facing the piers, braziers either side of the road up
		Training.questBoard(c + flat(SIDE) * 15 - flat(ALONG) * 4, -flat(ALONG))
		Streets.reserveBox(
			CFrame.new(c + flat(SIDE) * 15 - flat(ALONG) * 4) * CFrame.Angles(0, YAW_UP, 0),
			Vector3.new(6, 0, 10)
		)
		for _, s in { -1, 1 } do
			plazaPiece("Props", "FBrazier", c + flat(ALONG) * 14 + flat(SIDE) * s * 11, 0, 1.15, 2)
		end
		plazaPiece("Props", "FCrane", c - flat(SIDE) * 17 - flat(ALONG) * 8, 2.1, 1.0, 4)
	elseif kind == "earthyard" or kind == "anvilyard" or kind == "embercircle" then
		local flatC = Vector3.new(pz.c.X, 0, pz.c.Z)
		local toward = flatC - W((flatC - flat(CENTRE)):Dot(ALONG), 0)
		local dir = -toward.Unit
		if kind == "earthyard" then
			Training.earthYard(c, pz.r, dir)
		elseif kind == "anvilyard" then
			Training.anvilYard(c, pz.r, dir)
		else
			Training.emberCircle(c, pz.r, dir)
		end
		Streets.claim(c, pz.r - 1, "plaza")
	elseif kind == "forecourt" then
		plazaPiece("Props", "FBrazier", c + flat(SIDE) * 9, 0, 1.3, 2.5)
		plazaPiece("Props", "FBrazier", c - flat(SIDE) * 9, 0, 1.3, 2.5)
	end
end

-- braziers, banners, stalls and lamps round a square's rim, never in a doorway or a street mouth
local function squareRim(pz: any, c: Vector3)
	if pz.kind == "earthyard" or pz.kind == "anvilyard" or pz.kind == "embercircle" or pz.kind == "crossing" then
		return
	end
	local stalls = if pz.kind == "market" then 6 elseif pz.kind == "quay" then 2 else 1
	local n = 0
	local steps = math.max(6, math.floor(pz.r / 3))
	for i = 0, steps - 1 do
		local a = i / steps * math.pi * 2 + rng:NextNumber(-0.15, 0.15)
		local q = c + Vector3.new(math.cos(a), 0, math.sin(a)) * (pz.r - 2.6)
		if Streets.inZone(q, 1.8) or Streets.inBox(q, 1.5) or Streets.onStreet(q, if i % 3 == 1 then 3.5 else 1.5) then
			continue
		end
		local inward = flat(c - q)
		if n < stalls and i % 3 == 1 then
			local m = Streets.landmark(
				"Stalls",
				"FStall",
				Vector3.new(q.X, c.Y, q.Z) + inward.Unit * 1.5,
				face(inward),
				1,
				{ force = true, pad = false, house = false }
			)
			if m then
				n += 1
			end
		elseif i % 3 == 0 then
			Streets.piece("Lamps", "FSLamp", CFrame.new(q.X, c.Y, q.Z) * CFrame.Angles(0, face(inward), 0), Vector3.one)
		elseif i % 3 == 2 then
			put(
				"Props",
				pick({ "FBannerS", "FBannerM", "FBrazierLow", "Barrel" }),
				Vector3.new(q.X, c.Y, q.Z),
				face(inward),
				1
			)
		end
		Streets.claim(q, 2, "plaza")
	end
end

-- a building fronting the processional road: { name, a, front b (signed side), side, k, roof }
local function setPiece(sp: any, byName: any)
	local name, a, b, sgn, k, roof = sp[1], sp[2], sp[3], sp[4], sp[5], sp[6]
	local road = byName.EmberWay
	if name == "FTower" then
		local g = W(a, b)
		local y = if road then Streets.yAt(road, (g - W(-1362, 0)):Dot(ALONG)) else (onGround(g) or g).Y
		Streets.landmark(
			"Landmarks",
			"FTower",
			Vector3.new(g.X, y - 0.2, g.Z),
			face(SIDE * -sgn),
			k,
			{ village = "Forge" }
		)
		return
	end
	local f = Streets.footprint(name)
	local u = SCALE * k
	local ob = sgn * (math.abs(b) + (f.half.Z - f.centre.Z) * u)
	local g = W(a - f.centre.X * u * 0, ob)
	local y = if road then Streets.yAt(road, (W(a, 0) - W(-1362, 0)):Dot(ALONG)) else (onGround(g) or g).Y
	local m = Streets.landmark(
		"Houses",
		name,
		Vector3.new(g.X, y - 0.12, g.Z),
		face(SIDE * -sgn),
		k,
		{ roof = roof, village = "LowerTown", street = "EmberWay" }
	)
	if not m then
		warn("set piece did not fit: " .. name .. " at " .. a .. "," .. b)
	end
end

-- banners and braziers in pairs up both edges of the processional road, never in a doorway or a street mouth
local function processional(st: any)
	local s = 20
	local n = 0
	while s < st.length - 10 do
		local p, t = Streets.at(st, s)
		local y = Streets.yAt(st, s)
		local side = Vector3.new(-t.Z, 0, t.X)
		if not Streets.onFlight(st, s - 3, s + 3) then
			for _, sgn in { -1, 1 } do
				local q = p + side * sgn * (st.width / 2 - 1.3)
				if
					not Streets.inZone(q, 2.4)
					and not Streets.inBox(q, 1.0)
					and Streets.freeOn(q, 1.2, "street:" .. st.name)
				then
					put(
						"Props",
						if n % 2 == 0 then "FBannerM" else "FBrazier",
						Vector3.new(q.X, y, q.Z),
						face(-side * sgn),
						1.05
					)
					Streets.claim(q, 1.6, "prop")
				end
			end
			n += 1
		end
		s += 32
	end
end

local function district(def: any)
	local laid = {}
	for _, sd in def.streets do
		table.insert(laid, Streets.lay(sd))
	end
	local means = {}
	for _, st in laid do
		local sum = 0
		for _, sp in st.spans do
			sum += (sp.y0 + sp.y1) / 2
		end
		means[st] = sum / #st.spans + (if #st.houses == 0 then 1000 else 0)
	end
	table.sort(laid, function(a, b)
		return means[a] < means[b]
	end)
	for _, st in laid do
		Streets.shape(st)
	end
	local byName = {}
	for _, st in laid do
		byName[st.name] = st
	end
	for _, pz in def.plazas do
		local y = if pz.c.Y ~= pz.c.Y then (Streets.groundY(pz.c.X, pz.c.Z)) else pz.c.Y
		local along = pz.match and byName[pz.match]
		if along then
			-- a square beside the processional road sits at the road's level where it opens onto it
			local best, bestS = math.huge, 0
			for _, sm in along.samples do
				local d = flat(sm.p - pz.c).Magnitude
				if d < best then
					best, bestS = d, sm.s
				end
			end
			y = Streets.yAt(along, bestS)
		end
		pz.y = y
		Streets.plaza(pz.c, pz.r, y)
	end
	for _, st in laid do
		if st.canal then
			Streets.canal(st, 85)
		end
		Streets.flights(st)
	end
	for _, pz in def.plazas do
		squareCentre(pz, Vector3.new(pz.c.X, pz.y, pz.c.Z))
	end
	for _, sp in def.setPieces or {} do
		setPiece(sp, byName)
	end
	for _, st in laid do
		for _, side in st.houses do
			Streets.line(st, side, def.name)
		end
	end
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, st in laid do
		for _, sm in st.samples do
			lo, hi = lo:Min(flat(sm.p)), hi:Max(flat(sm.p))
		end
	end
	for _, pz in def.plazas do
		lo, hi = lo:Min(flat(pz.c) - Vector3.one * pz.r), hi:Max(flat(pz.c) + Vector3.one * pz.r)
	end
	def.bounds = { lo - Vector3.new(50, 0, 50), hi + Vector3.new(50, 0, 50) }
	local ylo, yhi = if def == CALDERA then 200 else -24, if def == CALDERA then 340 else 200
	def.ylo, def.yhi = ylo, yhi
	Streets.level(Vector3.new(lo.X - 50, ylo, lo.Z - 50), Vector3.new(hi.X + 50, yhi, hi.Z + 50))
	for _, st in laid do
		Streets.edges(st)
		Streets.lamps(st)
		if st.name == "EmberWay" then
			processional(st)
		end
	end
	for _, pz in def.plazas do
		squareRim(pz, Vector3.new(pz.c.X, pz.y, pz.c.Z))
	end
end

-- ---------------------------------------------------------------- harbour

local function harbour()
	for _, start in { { -1420, -110 }, { -1430, 175 } } do
		local dir = (-ALONG + SIDE * (if start[2] > 0 then 0.25 else -0.2)).Unit
		local at = W(start[1], start[2])
		for i = 1, 9 do
			local p = at + dir * (i - 1) * 8 * SCALE
			put("Piers", "Deck", Vector3.new(p.X, 4.4, p.Z), face(dir) + rng:NextNumber(-0.03, 0.03))
			local side = Vector3.new(-dir.Z, 0, dir.X)
			for _, s in { -1, 1 } do
				if (i + (if s > 0 then 1 else 0)) % 2 == 0 then
					put(
						"Piers",
						if i % 4 == 0 then "PostLamp" else "PostBare",
						p + side * s * 6.6 + Vector3.new(0, 3.8, 0),
						face(dir)
					)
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
	landmark("Landmarks", "FTower", -1350, 330, -ALONG + SIDE * 0.3, 1.35, "neutral")
	-- crates and carts along the quay apron below the houses
	for _ = 1, 30 do
		local p = W(rng:NextNumber(-1380, -1335), rng:NextNumber(-260, 160))
		place(
			"Props",
			pick({ "Crate", "Barrel", "FIngots", "FCart", "Crate", "FCoal" }),
			p,
			rng:NextNumber(0, 6.28),
			nil,
			3
		)
	end
end

-- ---------------------------------------------------------------- the grand stair

local function grandStair()
	local S = Shape.Stair
	local step = S.run + S.landing
	local mid = (S.from + S.to) / 2
	Streets.reserveBox(
		CFrame.new(W(mid, 0)) * CFrame.Angles(0, YAW_UP, 0),
		Vector3.new(31, 0, (S.to - S.from) / 2 + 10)
	)
	local foot = W(S.from - 13, 0)
	local low = probe(foot)
	if low then
		local rise = S.bottom - low.Position.Y
		if rise > 0.3 then
			local m = foot + UP * (low.Position.Y + rise / 2 - 3)
			terrain:FillWedge(CFrame.lookAt(m, m - ALONG), Vector3.new(60, rise + 6, 26), Enum.Material.Basalt)
		end
	end
	for i = 0, S.flights - 1 do
		local a0 = S.from + i * step
		for j = 0, 4 do
			local a = a0 + j * 14
			local y = S.bottom + S.rise * (i + j / 5)
			put(
				"Stair",
				"FSGrand",
				W(a, 0) + UP * y,
				YAW_UP,
				Vector3.new(
					1,
					S.rise / 5 / (StreetData.grand.rise * 6 * SCALE),
					14 / (StreetData.grand.run * 6 * SCALE)
				)
			)
			for _, s in { -1, 1 } do
				put("Stair", "FParapet", W(a, s * 29.9) + UP * y, YAW_UP)
			end
			if j == 2 then
				for _, s in { -1, 1 } do
					put("Stair", "FSLamp", W(a + 7, s * 27) + UP * (y + S.rise / 10), face(SIDE * -s), 1)
				end
			end
		end
		if i < S.flights - 1 then
			local a = a0 + S.run
			local y = S.bottom + S.rise * (i + 1)
			for r = 0, 1 do
				put(
					"Stair",
					"FSGrandLanding",
					W(a + r * 19.85, 0) + UP * y,
					YAW_UP,
					Vector3.new(1, 1, 19.85 / (12.4 * SCALE))
				)
			end
			for _, s in { -1, 1 } do
				for r = 0, 1 do
					-- the first two landings open sideways where the exits run off to the flank lanes
					if not (i <= 1 and r == 0) then
						put("Stair", "FParapetFlat", W(a + r * 19.87, s * 29.9) + UP * y, YAW_UP, 1.035)
					end
				end
				put("Stair", "FBrazier", W(a + 30, s * 24) + UP * y, 0, 1.0)
				put(
					"Stair",
					if (i + (if s > 0 then 1 else 0)) % 2 == 0 then "FBannerS" else "FBannerM",
					W(a + 36, s * 25) + UP * y,
					face(-ALONG),
					1.0
				)
			end
			if i == 2 then
				put("Landmarks", "FSShrine", W(a + 20, -22) + UP * y, face(SIDE), 1.2)
				put("Stair", "FRuneStone", W(a + 6, 22) + UP * y, face(-SIDE) + 0.3, 0.9)
			end
		end
		task.wait()
	end
	for _, e in { { -420, 95, 1.6 }, { -250, -110, 1.9 }, { -140, 120, 1.4 }, { -300, 95, 1.2 } } do
		local top = probe(W(e[1], e[2]))
		if top then
			put("Lava", "FLavaFall", top.Position - UP * 46 * e[3], face(SIDE * -math.sign(e[2])), e[3])
		end
	end
end

local function gateAndTunnel()
	local g = onGround(W(-14, 0)) :: Vector3
	local gate = put("Landmarks", "FGate", g - UP * 0.2, YAW_UP, 1)
	gate.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	Streets.reserveBox(CFrame.new(W(-14, 0)) * CFrame.Angles(0, YAW_UP, 0), Vector3.new(36, 0, 14))
	for a = 20, 130, 22 do
		for _, s in { -1, 1 } do
			local p = onGround(W(a + rng:NextNumber(-4, 4), s * (34 + rng:NextNumber(-3, 3))))
			if p then
				put("Props", if (a // 22) % 2 == 0 then "FBrazier" else "FSLamp", p, face(SIDE * -s), 1)
			end
		end
	end
	for _ = 1, 18 do
		local a, s = rng:NextNumber(0, 140), if rng:NextNumber() < 0.5 then -1 else 1
		local p = onGround(W(a, s * rng:NextNumber(42, 50)))
		if p then
			put(
				"Cliffs",
				pick({ "FCrystalA", "FCrystalB", "FCrystalB" }),
				p - UP * rng:NextNumber(0.5, 2),
				rng:NextNumber(0, 6.28),
				rng:NextNumber(1.2, 2.4)
			)
		end
	end
end

-- ---------------------------------------------------------------- the caldera's set pieces

local BOWL = W(478, 0)

local function calderaFixtures()
	local hall = landmark("Landmarks", "FHall", 690, -70, -ALONG + SIDE * 0.25, 1.35, "magic", 258)
	if hall then
		hall.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		local at = hall:GetPivot()
		local doorAt = at:PointToWorldSpace(Vector3.new(0, 0, -(22 + 3.4) * SCALE * 1.35))
		local out = at.LookVector
		table.insert(
			Streets.zones,
			{ cf = CFrame.lookAt(doorAt, doorAt + out) * CFrame.new(0, 0, -6), half = Vector3.new(8, 0, 6) }
		)
		light(at:PointToWorldSpace(Vector3.new(0, 30, -66)), hall, LAMP, 60, 1.4)
	end
	local lake = W(575, 120)
	local floor = 255
	terrain:FillCylinder(CFrame.new(lake.X, floor + 5, lake.Z), 14, 53, Enum.Material.Air)
	terrain:FillCylinder(CFrame.new(lake.X, floor - 6, lake.Z), 8, 52, Enum.Material.CrackedLava)
	Streets.reserveBox(CFrame.new(lake.X, 0, lake.Z), Vector3.new(50, 0, 50))
	-- the lake feeds the slag channel along SlagCanal through a short run under a bridge
	local mouth = W(522, 150)
	for t = 0, 1, 0.1 do
		local q = lake:Lerp(mouth, t)
		terrain:FillCylinder(CFrame.new(q.X, floor + 5, q.Z), 14, 5.6, Enum.Material.Air)
		terrain:FillCylinder(CFrame.new(q.X, floor - 6, q.Z), 6, 5, Enum.Material.CrackedLava)
	end
	local glow = Instance.new("Folder")
	glow.Name = "LavaLake"
	glow.Parent = group("Lava")
	for i = 0, 5 do
		local a = i / 6 * math.pi * 2
		light(lake + Vector3.new(math.cos(a) * 28, floor - 3, math.sin(a) * 28), glow, LAVA_LIGHT, 60, 3)
		if i % 2 == 0 then
			smoke(lake + Vector3.new(math.cos(a) * 30, floor - 3, math.sin(a) * 30), glow, 2)
		end
	end
	light(lake + Vector3.new(0, floor - 3, 0), glow, LAVA_LIGHT, 60, 3)
	-- cracked lava voxels read as dark rock from above, so a molten skin lies just over them
	local skin = Instance.new("Part")
	skin.Name = "MoltenSkin"
	skin.Shape = Enum.PartType.Cylinder
	skin.Size = Vector3.new(0.4, 98, 98)
	skin.CFrame = CFrame.new(lake.X, floor + 3.6, lake.Z) * CFrame.Angles(0, 0, math.pi / 2)
	skin.Material = Enum.Material.Neon
	skin.Color = Color3.fromRGB(255, 108, 32)
	skin.Transparency = 0.7
	skin.Anchored = true
	skin.CanCollide = false
	skin.CanQuery = false
	skin.CanTouch = false
	skin.CastShadow = false
	skin.Parent = glow
	local furnace = landmark("Landmarks", "FFoundry", 560, 235, flat(lake - W(560, 235)), 1.8, "unclaimed")
	if furnace then
		furnace.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	end
	for _, e in { { 610, 250, 1.8 }, { 470, 300, 1.5 }, { 660, 180, 1.3 } } do
		landmark("Landmarks", "FChimney", e[1], e[2], -ALONG, e[3])
	end
	for _ = 1, 70 do
		local ang = rng:NextNumber(0, math.pi * 2)
		local p = W(
			478 + math.cos(ang) * 0.27 * 1406 * rng:NextNumber(0.95, 1.12),
			math.sin(ang) * 0.25 * 1406 * rng:NextNumber(0.95, 1.12)
		)
		local hit = probe(p)
		if hit and hit.Material ~= Enum.Material.Water then
			put(
				"Cliffs",
				pick({ "FCrystalA", "FCrystalB" }),
				hit.Position - UP * rng:NextNumber(0.5, 2.5),
				rng:NextNumber(0, 6.28),
				rng:NextNumber(1.2, 3.2)
			)
		end
	end
end

local function foundries()
	for _, s in
		{
			{ "FFoundry", -790, -520, 1.2 },
			{ "FFoundry", -870, -500, 1.05 },
			{ "FChimney", -770, -430, 1.4 },
			{ "FChimney", -850, -540, 1.2 },
			{ "FBoiler", -800, -410, 1.1 },
		}
	do
		local m = landmark("Landmarks", s[1], s[2], s[3], flat(W(-820, -470) - W(s[2], s[3])), s[4], "unclaimed")
		if m and s[1] == "FFoundry" then
			m:SetAttribute("Foundry", true)
		end
	end
	local from, to = W(-860, -560), W(-940, -440)
	local dir = (to - from).Unit
	for i = 0, math.floor((to - from).Magnitude / (16 * SCALE)) - 1 do
		local p = from + dir * (i + 0.5) * 16 * SCALE
		local g = onGround(p)
		if g and free(p, 6) then
			put("Landmarks", "FAqueduct", g - UP * 2, face(Vector3.new(-dir.Z, 0, dir.X)), 1)
			claim(p, 8)
		end
	end
end

-- ---------------------------------------------------------------- wilds and flank dressing

local function wilds()
	local made = { rocks = 0, trees = 0 }
	for _ = 1, 9000 do
		if made.rocks >= 600 and made.trees >= 380 then
			break
		end
		local p = CENTRE + Vector3.new(rng:NextNumber(-1400, 1400), 0, rng:NextNumber(-1400, 1400))
		local hit = probe(p)
		if not dry(hit) then
			continue
		end
		local h = (hit :: RaycastResult).Position
		local m = (hit :: RaycastResult).Material
		local e = probe(p + Vector3.new(8, 0, 0))
		local n = probe(p + Vector3.new(0, 0, 8))
		local slope = if e and n then math.max(math.abs(e.Position.Y - h.Y), math.abs(n.Position.Y - h.Y)) / 8 else 1
		if m == Enum.Material.Cobblestone or m == Enum.Material.Brick or m == Enum.Material.Asphalt then
			continue
		end
		if flat(h - BOWL).Magnitude < 560 and h.Y > 290 then
			continue
		end
		if slope > 0.45 and made.rocks < 600 and free(h, 9) then
			made.rocks += 1
			local big = rng:NextNumber()
			local name = if big < 0.3
				then "FBasaltA"
				elseif big < 0.6 then "FBasaltB"
				elseif big < 0.8 then "FBasaltC"
				elseif big < 0.9 then "FSColumns"
				else "FSScree"
			put("Cliffs", name, h - UP * 1.5, rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.6))
			claim(h, 10)
		elseif slope < 0.45 and made.trees < 380 and free(h, 5) then
			made.trees += 1
			local name = if h.Y < 70
				then pick({ "FPine", "FSEmberTree", "FPineB", "FSEmberTreeB" })
				elseif h.Y < 200 then pick({ "FPineB", "FDeadTree", "FSEmberTree", "FPine" })
				else pick({ "FDeadTree", "FDeadTreeB", "FSEmberTreeB" })
			put("Trees", name, h - UP * 0.5, rng:NextNumber(0, 6.28), rng:NextNumber(0.85, 1.4))
			claim(h, 5)
			for _ = 1, rng:NextInteger(0, 3) do
				local g = onGround(h + Vector3.new(rng:NextNumber(-9, 9), 0, rng:NextNumber(-9, 9)))
				if g and free(g, 1) then
					put(
						"Greenery",
						pick({ "BushB", "BushA", "FlowersP", "BushB" }),
						g,
						rng:NextNumber(0, 6.28),
						rng:NextNumber(0.6, 1.2)
					)
				end
			end
		end
		if (made.rocks + made.trees) % 30 == 0 then
			task.wait()
		end
	end
	local lava = 0
	for _ = 1, 3000 do
		if lava >= 40 then
			break
		end
		local p = CENTRE + Vector3.new(rng:NextNumber(-1400, 1400), 0, rng:NextNumber(-1400, 1400))
		local hit = workspace:Raycast(p + UP * 1000, Vector3.new(0, -1100, 0), ground)
		if hit and hit.Material == Enum.Material.CrackedLava and Streets.free(hit.Position, 24) then
			lava += 1
			claim(hit.Position, 24)
			local g = onGround(hit.Position + Vector3.new(rng:NextNumber(-14, 14), 0, rng:NextNumber(-14, 14)))
			local glowing: Model? = nil
			if g and free(g, 4) then
				local kind = pick({ "FSVent", "FCrystalB", "FBasaltC", "FSVent" })
				local m = put("Cliffs", kind, g, rng:NextNumber(0, 6.28), rng:NextNumber(1.0, 1.6))
				if kind ~= "FBasaltC" then
					glowing = m
				end
			end
			local vent = Instance.new("Folder")
			vent.Name = "Steam"
			vent.Parent = group("Lava")
			-- the vent's glow comes from the vent or crystal beside it; LightPass moves it onto that glowing mesh
			if glowing then
				light(glowing:GetPivot().Position + UP * 2, vent, LAVA_LIGHT, 30, 2)
			end
			if lava % 3 == 0 then
				smoke(hit.Position + UP * 2, vent, 1.4)
			end
		end
	end
	return made
end

-- ---------------------------------------------------------------- volcano flanks

-- the bare ash slopes between the town and the caldera rim get small natural clusters: basalt columns and scree, ember
-- groves with tufts in the hollows, steaming vents with glowing cracks, shrines with braziers, and short retaining walls
-- along the contour. Everything sits on the ground and keeps well clear of streets, stairs, houses and doors.
local KEEP_OUT = {
	"Training",
	"Houses",
	"Stairs",
	"Walls",
	"Lamps",
	"Landmarks",
	"Bridges",
	"Stalls",
	"Props",
	"Stair",
	"Canals",
	"Lanterns",
	"Piers",
	"Slag",
	"Lava",
}
local WALL_HEIGHT = 10.4
local STREET_MATS = {
	[Enum.Material.Cobblestone] = true,
	[Enum.Material.Brick] = true,
	[Enum.Material.Asphalt] = true,
	[Enum.Material.Pavement] = true,
}

local function flanks(root: Instance): { [string]: number }
	local made = { clusters = 0, models = 0, cracks = 0, dropped = 0 }
	local folder = group("Flanks")
	local block = {}
	for _, name in KEEP_OUT do
		local f = root:FindFirstChild(name)
		if f then
			table.insert(block, f)
		end
	end
	local near = OverlapParams.new()
	near.FilterType = Enum.RaycastFilterType.Include
	near.FilterDescendantsInstances = block
	local function clear(p: Vector3, r: number): boolean
		if #workspace:GetPartBoundsInRadius(p, r, near) > 0 or not Streets.free(p, r) then
			return false
		end
		for _, d in
			{ Vector3.zero, Vector3.new(r, 0, 0), Vector3.new(-r, 0, 0), Vector3.new(0, 0, r), Vector3.new(0, 0, -r) }
		do
			local hit = probe(p + d)
			if not hit or STREET_MATS[hit.Material] or not dry(hit) then
				return false
			end
		end
		return true
	end
	local function slopeAt(h: Vector3): (number, Vector3)
		local e = probe(h + Vector3.new(6, 0, 0))
		local n = probe(h + Vector3.new(0, 0, 6))
		if not e or not n then
			return 9, Vector3.zero
		end
		local g = Vector3.new(e.Position.Y - h.Y, 0, n.Position.Y - h.Y) / 6
		local down = if g.Magnitude > 0.01 then -g.Unit else Vector3.new(1, 0, 0)
		return g.Magnitude, down
	end
	-- a model must rest on the ground: sink it onto the lowest ground under its footprint or give it up
	local function settle(m: Model): boolean
		local cf, size = m:GetBoundingBox()
		local bottom = cf.Position.Y - size.Y / 2
		local worst = 0
		for _, c in
			{
				Vector3.new(0.3, 0, 0.3),
				Vector3.new(-0.3, 0, 0.3),
				Vector3.new(0.3, 0, -0.3),
				Vector3.new(-0.3, 0, -0.3),
			}
		do
			local q = cf:PointToWorldSpace(size * c)
			local hit = probe(q)
			if not hit then
				return false
			end
			worst = math.max(worst, bottom - hit.Position.Y)
		end
		if worst > 3 then
			return false
		end
		if worst > 0.3 then
			m:PivotTo(m:GetPivot() - UP * (worst + 0.2))
		end
		return true
	end
	local function add(name: string, pos: Vector3, yaw: number, k: any): Model?
		local m = put("Flanks", name, pos, yaw, k)
		if not settle(m) then
			m:Destroy()
			made.dropped += 1
			return nil
		end
		made.models += 1
		return m
	end
	local function crack(from: Vector3, dir: Vector3, len: number)
		local p = from
		local d = dir
		local left = len
		while left > 0 do
			local seg = math.min(left, rng:NextNumber(0.9, 1.8))
			d = (CFrame.Angles(0, rng:NextNumber(-0.5, 0.5), 0):VectorToWorldSpace(d) * Vector3.new(1, 0, 1)).Unit
			local q = p + d * seg
			local a, b = probe(p), probe(q)
			if not a or not b then
				return
			end
			local mid = (a.Position + b.Position) / 2
			local c = Instance.new("Part")
			c.Name = "Crack"
			c.Material = Enum.Material.Neon
			c.Color = Color3.fromRGB(232, 74, 20)
			c.Size = Vector3.new(
				rng:NextNumber(0.14, 0.3) * (0.4 + left / len),
				0.3,
				(b.Position - a.Position).Magnitude + 0.15
			)
			c.CFrame = CFrame.lookAt(mid, b.Position) * CFrame.new(0, -0.08, 0)
			c.Anchored = true
			c.CanCollide = false
			c.CanQuery = false
			c.CanTouch = false
			c.CastShadow = false
			c.Parent = folder
			made.cracks += 1
			p = q
			left -= seg
		end
	end
	local centres: { Vector3 } = {}
	for _ = 1, 6000 do
		if made.clusters >= 80 then
			break
		end
		local p = CENTRE + Vector3.new(rng:NextNumber(-1400, 1400), 0, rng:NextNumber(-1400, 1400))
		if math.noise(p.X / 240, p.Z / 240, 0.37) < -0.08 then
			continue
		end
		local hit = probe(p)
		if not dry(hit) then
			continue
		end
		local h = (hit :: RaycastResult).Position
		if h.Y < 45 or (flat(h - BOWL).Magnitude < 560 and h.Y > 290) then
			continue
		end
		local tooClose = false
		for _, c in centres do
			if flat(c - h).Magnitude < 55 then
				tooClose = true
				break
			end
		end
		if tooClose or not clear(h, 16) then
			continue
		end
		local slope, down = slopeAt(h)
		if slope > 1.1 then
			continue
		end
		table.insert(centres, h)
		made.clusters += 1
		local across = Vector3.new(-down.Z, 0, down.X)
		local roll = rng:NextNumber()
		local function near2(r: number): Vector3?
			local q = onGround(h + Vector3.new(rng:NextNumber(-r, r), 0, rng:NextNumber(-r, r)))
			if q and clear(q, 3) then
				return q
			end
			return nil
		end
		if roll < 0.26 then
			add(
				pick({ "FSColumns", "FSColumns", "FSColumnsB" }),
				h - UP * 0.8,
				rng:NextNumber(0, 6.28),
				rng:NextNumber(1.1, 2.1)
			)
			for _ = 1, rng:NextInteger(1, 2) do
				local q = near2(9)
				if q then
					add(
						pick({ "FBasaltA", "FBasaltB", "FBasaltC" }),
						q - UP * 1.2,
						rng:NextNumber(0, 6.28),
						rng:NextNumber(0.7, 1.3)
					)
				end
			end
			local q = onGround(h + down * rng:NextNumber(7, 11))
			if q and clear(q, 3) then
				add("FSScree", q - UP * 0.3, rng:NextNumber(0, 6.28), rng:NextNumber(0.9, 1.5))
			end
		elseif roll < 0.5 and slope < 0.55 then
			for _ = 1, rng:NextInteger(2, 5) do
				local q = near2(12)
				if q then
					add(
						pick({ "FSEmberTree", "FSEmberTreeB", "FSEmberTreeB", "FDeadTree" }),
						q - UP * 0.5,
						rng:NextNumber(0, 6.28),
						rng:NextNumber(0.8, 1.35)
					)
				end
			end
			for _ = 1, rng:NextInteger(3, 6) do
				local q = near2(14)
				if q and slopeAt(q) < 0.35 then
					add(pick({ "WeedsA", "WeedsB", "BushA" }), q, rng:NextNumber(0, 6.28), rng:NextNumber(0.6, 1.1))
				end
			end
		elseif roll < 0.68 then
			local v = add("FSVent", h - UP * 0.2, rng:NextNumber(0, 6.28), rng:NextNumber(1.2, 1.8))
			if v then
				for _ = 1, rng:NextInteger(2, 3) do
					local dir = (down + across * rng:NextNumber(-0.9, 0.9)).Unit
					crack(h + dir * 3.2, dir, rng:NextNumber(6, 14))
				end
				local q = onGround(h + down * 9 + across * rng:NextNumber(-4, 4))
				if q and clear(q, 3) then
					add("FSScree", q - UP * 0.3, rng:NextNumber(0, 6.28), 0.9)
				end
			end
		elseif roll < 0.8 and slope < 0.6 then
			local s = add("FSShrine", h - UP * 0.3, face(down), rng:NextNumber(1.1, 1.4))
			if s then
				local q = onGround(h + across * 6 - down * 2)
				if q and clear(q, 2) then
					add("FDeadTree", q - UP * 0.5, rng:NextNumber(0, 6.28), 0.9)
				end
				local sc = onGround(h + down * 6)
				if sc and clear(sc, 2) then
					add("FSScree", sc - UP * 0.4, rng:NextNumber(0, 6.28), 0.8)
				end
			end
		else
			-- switchback terraces: two short staggered retaining walls along the contour, each topped level with the
			-- ground behind it so it reads as holding a shelf, with scree spilling below and tufts on the shelf
			for tier = 0, 1 do
				local q = onGround(h + down * (tier * 10) + across * (if tier == 0 then -5 else 5))
				if not q or not clear(q, 6) then
					continue
				end
				local behind = 0
				for _, o in { -5, 0, 5 } do
					local g = probe(q + across * o - down * 1.6)
					if not g then
						behind = math.huge
						break
					end
					behind = math.max(behind, g.Position.Y)
				end
				local below = probe(q + down * 1.6)
				local top = behind + 0.3
				if behind == math.huge or not below or top - below.Position.Y > 3.6 or top - below.Position.Y < 0.8 then
					continue
				end
				local ky = 0.36
				add("FWall", Vector3.new(q.X, top - WALL_HEIGHT * ky, q.Z), face(down), Vector3.new(0.6, ky, 1))
				local sc = onGround(q + down * 4)
				if sc and clear(sc, 2) then
					add("FSScree", sc - UP * 0.4, rng:NextNumber(0, 6.28), 0.7)
				end
				local t = onGround(q - down * 3 + across * rng:NextNumber(-4, 4))
				if t and clear(t, 2) then
					add(pick({ "WeedsA", "WeedsB" }), t, rng:NextNumber(0, 6.28), rng:NextNumber(0.7, 1.1))
				end
			end
		end
		task.wait()
	end
	return made
end

-- ---------------------------------------------------------------- build

ForgeVibeBuild.LightRules = {
	lampFolders = { "Lamps" },
	rooms = { FTerrace = 2, FWarehouse = 2, FHall = 4 },
	bigRooms = { FHall = true, FForgeHall = true, FWarehouse = true },
	nearLamp = { Houses = 12, Lanterns = 14 },
	sparse = { Houses = 10, Lanterns = 10, Stalls = 8 },
	everySecond = { Cliffs = true },
	onePer = { Bridges = true, Stalls = true },
}

local function loadKit(id: number)
	if id == 0 then
		return
	end
	local model = InsertService:LoadAsset(id)
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") then
			forgeKit[d.Name] = d
		end
	end
end

-- the island's older enterable buildings and the dock stay; streets and houses keep clear of them
local function reserveExisting()
	local list = {}
	local city = workspace:FindFirstChild("ForgeCity")
	if city then
		for _, m in city:GetChildren() do
			if m:IsA("Model") then
				table.insert(list, m)
			end
		end
	end
	local dock = workspace:FindFirstChild("ForgeDock")
	if dock then
		table.insert(list, dock)
	end
	for _, m in list do
		local cf, size = (m :: Model):GetBoundingBox()
		Streets.reserveBox(CFrame.new(cf.Position), size / 2 + Vector3.new(3, 0, 3))
	end
end

function ForgeVibeBuild.build(opts: any?)
	local o = opts or {}
	VibeBuild.variants()
	vibeKit = VibeBuild.loadKit()
	forgeKit, missing = {}, {}
	loadKit(KIT)
	loadKit(o.streetKit or STREET_KIT)
	local backup = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local previous = workspace:FindFirstChild("ForgeVibe")
	if previous then
		if previous:GetAttribute("StreetFirst") or backup:FindFirstChild("ForgeVibeV1") then
			-- the buildings of the town being replaced are kept once, under the first free ForgeTownV<n> name
			local n = 2
			while backup:FindFirstChild("ForgeTownV" .. n) do
				n += 1
			end
			local keep = Instance.new("Folder")
			keep.Name = "ForgeTownV" .. n
			for _, name in { "Houses", "Landmarks", "Training" } do
				local f = previous:FindFirstChild(name)
				if f then
					f.Parent = keep
				end
			end
			keep.Parent = backup
			previous:Destroy()
		else
			previous.Name = "ForgeVibeV1"
			previous.Parent = backup
		end
	end
	if o.terrain ~= false then
		Shape.build()
	end
	ground.FilterDescendantsInstances = { terrain }
	rng = Random.new(1717)
	count = 0
	stats = { seats = 0, npcs = 0, lights = 0 }
	local root = Instance.new("Folder")
	root.Name = "ForgeVibe"
	root:SetAttribute("StreetFirst", true)
	root.Parent = workspace
	Streets.begin({
		root = root,
		put = put,
		make = make,
		pieceData = pieceData,
		colliderData = colliderData,
		markData = markData,
		rng = rng,
		hint = hintY,
		roof = roofY,
	})
	Training.begin({ root = root, put = put, group = group, light = light, fire = fire })
	pruneMixes()
	reserveExisting()
	grandStair()
	gateAndTunnel()
	calderaFixtures()
	foundries()
	for _, d in DISTRICTS do
		district(d)
	end
	harbour()
	Streets.frontage()
	Streets.dressing(W(-1000, 0), 560, 420)
	Streets.dressing(W(-500, 0), 300, 220)
	Streets.dressing(W(440, 0), 300, 140)
	local made = wilds()
	local flank = flanks(root)
	local cleared = Streets.clearDoors()
	for _, d in DISTRICTS do
		local lo, hi = d.bounds[1], d.bounds[2]
		Streets.paint(Vector3.new(lo.X, d.ylo, lo.Z), Vector3.new(hi.X, d.yhi, hi.Z))
	end
	local steps = Streets.fixDoorsteps()
	local houses = root:FindFirstChild("Houses")
	local rocks = root:FindFirstChild("Cliffs")
	if houses and rocks then
		VibeBuild.clearRooms(houses:GetChildren() :: any, rocks)
	end
	print("ForgeVibeBuild: training pieces settled", Training.settle())
	-- the weapon kit replaces the plain monument sword, racks and shrine swords, and puts work on the anvils
	require(script.Parent.WeaponDress).forge(root)
	local PropSettle = require(script.Parent.PropSettle) :: any
	local settled = PropSettle.run(root, PropSettle.FORGE, nil, true)
	print(
		"ForgeVibeBuild: settled",
		settled.settled,
		"lifted",
		settled.lifted,
		"of",
		settled.checked,
		"props onto the ground"
	)
	-- after the doors and doorsteps are final: the kit houses become dwarven buildings on the same footprints
	local dwarf = require(script.Parent.ForgeDwarfTown).run(root)
	print("ForgeVibeBuild: dwarven town", dwarf.converted, "buildings,", dwarf.parts, "parts")
	local carve = require(script.Parent.ForgeCarve).run(root)
	print("ForgeVibeBuild: rock-cut stone", carve.walls, "walls,", carve.faces, "faces,", carve.tunnels, "tunnels")
	local stairsCleared = require(script.Parent.StairClear).run({ root:FindFirstChild("Stairs") :: Instance })
	print("ForgeVibeBuild: terrain cleared off", stairsCleared, "stair ramps")
	local lightReport = LightPass.run(root, ForgeVibeBuild.LightRules, "ForgeLightsDropped")
	-- after the light budget pass, so its two pour lights are not trimmed
	local lakeBasin = require(script.Parent.ForgeLavaLake).build(root, W(575, 120), W(522, 150))
	local crucible = require(script.Parent.ForgeCrucible).build(root, W(575, 120), lakeBasin.level)
	print("ForgeVibeBuild: crucible", crucible.parts, "parts")
	-- Blender mesh dressing over the finished city: terrace and cut-wall facings, the lava channel, lake crust and rim kerb
	local terrace = require(script.Parent.ForgeTerrace) :: any
	local faced = terrace.build({ root = root })
	local cut = terrace.carve({ root = root })
	local lava = require(script.Parent.ForgeLava) :: any
	local channel = lava.build({ root = root })
	lava.lake()
	lava.lakeKerb()
	local chimneys = require(script.Parent.ForgeChimney) :: any
	chimneys.build({ root = root })
	chimneys.foundryStacks({ root = root })
	local towers = require(script.Parent.ForgeTower) :: any
	towers.build({ root = root })
	towers.bellTowers({ root = root })
	towers.gate({ root = root })
	local fixed = require(script.Parent.ForgeFixups).run({ root = root })
	print("ForgeVibeBuild: hand placements", fixed.moved, "moved,", fixed.already, "in place,", #fixed.missing, "missing")
	print("ForgeVibeBuild: faced", faced.walls, "walls and", cut.boxes, "cut walls; lava channel", channel.pieces, "pieces")
	-- after the light budget pass: the interiors carry their own small light budget
	local interiors = require(script.Parent.HomelandInteriors).run({
		homeland = "Forge",
		folder = root:FindFirstChild("Houses"),
	})
	print("ForgeVibeBuild: furnished", #interiors, "interiors")
	-- shadow and collision flags that cannot change the picture or a hitbox (docs/PERF.md); the occluded-part marks
	-- need tools/perf_find_occluded_forge.luau run again on the new build, then PerfPassForge.run() once more
	local perf = require(script.Parent.PerfPassForge).run()
	print("ForgeVibeBuild: perf pass", perf.shadow, "shadows off,", perf.box, "box meshes")
	local lost = {}
	for name in missing do
		table.insert(lost, name)
	end
	local s = Streets.stats
	return {
		houses = s.houses,
		blocks = s.blocks,
		posts = #Training.posts,
		flights = s.flights,
		bridges = s.bridges,
		lamps = s.lamps,
		walls = s.walls,
		rejected = s.rejected,
		types = s.types,
		rocks = made.rocks,
		trees = made.trees,
		cleared = cleared,
		steps = steps,
		seats = stats.seats,
		npcs = stats.npcs,
		lights = stats.lights,
		flanks = flank,
		lightReport = lightReport,
		parts = #root:GetDescendants(),
		missing = lost,
	}
end

-- dresses the flanks of the current build without rebuilding the town
function ForgeVibeBuild.dressFlanks(): { [string]: number }
	local root = workspace:FindFirstChild("ForgeVibe")
	assert(root, "no ForgeVibe")
	VibeBuild.variants()
	vibeKit = VibeBuild.loadKit()
	forgeKit, missing = {}, {}
	loadKit(KIT)
	loadKit(STREET_KIT)
	ground.FilterDescendantsInstances = { terrain }
	rng = Random.new(4242)
	Streets.begin({
		root = root,
		put = put,
		make = make,
		pieceData = pieceData,
		colliderData = colliderData,
		markData = markData,
		rng = rng,
		hint = hintY,
		roof = roofY,
	})
	local old = root:FindFirstChild("Flanks")
	if old then
		old:Destroy()
	end
	return flanks(root)
end

ForgeVibeBuild.Streets = Streets
ForgeVibeBuild.W = W
ForgeVibeBuild.Districts = DISTRICTS

return ForgeVibeBuild
