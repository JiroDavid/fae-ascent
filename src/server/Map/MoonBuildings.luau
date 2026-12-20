--!strict
-- The Moonmere building kit (art/parts/moon_buildings.py): five enterable Kyoto-style street buildings and two pines.
-- place() builds one with its colliders, sit prompts, NPC spots, counters and lamps; footprint() feeds the street engine.
local InsertService = game:GetService("InsertService")

local Data = require(script.Parent.MoonBuildData) :: any
local Flora = require(script.Parent.Flora) :: any

local MoonBuildings = {}

local KIT = 133613981429160
local SCALE = 1.6
MoonBuildings.Kit = KIT

local BASE: { [string]: Enum.Material } = {
	stone = Enum.Material.Brick,
	cobble = Enum.Material.Cobblestone,
	plank = Enum.Material.WoodPlanks,
	slate = Enum.Material.Slate,
	rock = Enum.Material.Rock,
	bark = Enum.Material.Wood,
}
local CARDS: { [string]: number } = {
	Leaves = 98514387800402,
	LeavesFine = 85305255509373,
	Vine = 100466183103562,
	FlowerPink = 81057870942438,
	FlowerWhite = 106034884840722,
	Blossom = 134949379720669,
}
local NEON: { [string]: Color3 } = {
	Glow = Color3.fromRGB(255, 196, 132),
	Paper = Color3.fromRGB(236, 182, 122),
	Crystal = Color3.fromRGB(170, 128, 255),
	Rune = Color3.fromRGB(120, 200, 255),
}
local WARM = Color3.fromRGB(255, 184, 118)
local ORB = Color3.fromRGB(176, 140, 255)
-- eave heights in kit units, so neighbours of the same height are not put side by side
local EAVE: { [string]: number } = { MShop = 9.8, MTerrace = 10.6, MCanal = 13.6, MTeahouse = 6.4, MMoonTower = 16.8 }
local FLOORS: { [string]: number } = { MShop = 2, MTerrace = 2, MCanal = 3, MTeahouse = 1, MMoonTower = 4 }

local kit: { [string]: MeshPart } = {}
local loaded = false

function MoonBuildings.load()
	if loaded then
		return
	end
	local model = InsertService:LoadAsset(KIT)
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") then
			kit[d.Name] = d
		end
	end
	loaded = true
end

function MoonBuildings.has(name: string): boolean
	return Data.pieces[name] ~= nil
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
		look.Color = if mat == "LeavesFine" then Color3.fromRGB(150, 196, 170) else Color3.new(1, 1, 1)
		look.Parent = part
		return
	end
	local info = Data.mats[mat]
	part.Color = if info then Color3.fromRGB(info.tint[1], info.tint[2], info.tint[3]) else Color3.new(1, 1, 1)
	local neon = NEON[mat]
	if neon then
		part.Material = Enum.Material.Neon
		part.Color = neon
		part.CanCollide = false
		part.CastShadow = false
		part.CanQuery = false
	elseif info and info.tex:sub(1, 1) == "@" then
		part.Material = (Enum.Material :: any)[info.tex:sub(2)]
	elseif info and info.tex ~= "" then
		part.Material = BASE[info.tex]
		part.MaterialVariant = "FA_" .. info.tex
	elseif mat == "Pine" then
		-- the pine crown core under its needle cards: a leaf texture instead of flat plastic
		part.Material = Enum.Material.LeafyGrass
	else
		part.Material = Enum.Material.SmoothPlastic
	end
end

local function holder(name: string, cf: CFrame, parent: Instance, size: Vector3?): Part
	local h = Instance.new("Part")
	h.Name = name
	h.Anchored = true
	h.CanCollide = false
	h.CanQuery = false
	h.CanTouch = false
	h.CastShadow = false
	h.Transparency = 1
	h.Size = size or Vector3.one
	h.CFrame = cf
	h.Parent = parent
	return h
end

-- a seat that only seats on purpose: touch is off and a short-range prompt sits the player down (SeatService)
local function seat(cf: CFrame, parent: Instance)
	local s = Instance.new("Seat")
	s.Name = "Seat"
	s.Anchored = true
	s.CanCollide = false
	s.CanTouch = false
	s.Transparency = 1
	s.Size = Vector3.new(2, 0.4, 2)
	s.CFrame = cf * CFrame.new(0, -0.2, 0)
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "SitPrompt"
	prompt.ActionText = "Sit"
	prompt.ObjectText = ""
	prompt.MaxActivationDistance = 5
	prompt.RequiresLineOfSight = false
	prompt.KeyboardKeyCode = Enum.KeyCode.E
	prompt.Parent = s
	s.Parent = parent
end

local function nearestGlow(model: Model, near: Vector3, reach: number): BasePart?
	local best, bd = nil, reach
	for _, d in model:GetChildren() do
		if d:IsA("BasePart") and (d.Name == "Glow" or d.Name == "Paper" or d.Name == "Crystal") then
			local dd = (d.Position - near).Magnitude
			if dd < bd then
				best, bd = d, dd
			end
		end
	end
	return best
end

local FOOT: { [string]: any } = {}

-- footprint in Roblox kit units: half extents and centre of the ground-level colliders, the door mark, eave height
function MoonBuildings.footprint(name: string): any
	local f = FOOT[name]
	if f then
		return f
	end
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, b in Data.colliders[name] or {} do
		if b[2] - b[5] / 2 > 3 then
			continue
		end
		local r = if b[7] == 0 or math.abs(math.abs(b[7]) - math.pi) < 1e-3 then nil else math.max(b[4], b[6]) / 2
		local c = Vector3.new(b[1], 0, b[3])
		local s = if r then Vector3.new(r, 0, r) else Vector3.new(b[4], 0, b[6]) / 2
		lo, hi = lo:Min(c - s), hi:Max(c + s)
	end
	local door = Vector3.new(0, 0, lo.Z - 0.6)
	for _, m in Data.marks[name] or {} do
		if m[1] == "Door" then
			door = Vector3.new(m[2], 0, math.max(m[4], lo.Z - 0.6))
		end
	end
	lo = Vector3.new(lo.X, 0, math.min(lo.Z, door.Z + 0.6))
	local new = {
		half = (hi - lo) / 2,
		centre = (hi + lo) / 2,
		door = door,
		eave = 5 + (EAVE[name] or 10),
		floors = FLOORS[name] or 1,
	}
	FOOT[name] = new
	return new
end

local stats = { buildings = 0, seats = 0, npcs = 0, lights = 0 }
MoonBuildings.stats = stats

-- one building at `at` (origin on the ground, front toward -Z); k scales it evenly; roof recolours the slate
function MoonBuildings.place(name: string, at: CFrame, k: number, roof: Color3?): Model
	MoonBuildings.load()
	local data = Data.pieces[name]
	assert(data, "no moon building " .. name)
	local u = k * SCALE
	local model = Instance.new("Model")
	model.Name = name
	for _, mesh in data.meshes do
		local mat: string = mesh[1]
		if Flora.isCard(mat) then
			Flora.card(model, name, mat, at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * u), Vector3.one * u, "moon")
			continue
		end
		local source = kit[name .. "__" .. mat]
		assert(source, "missing mesh " .. name .. "__" .. mat)
		local part = source:Clone()
		part:ClearAllChildren()
		part.Name = if mat == "Slate" then "Slate" else mat
		dress(part, mat)
		if mat == "Slate" and roof then
			part.Color = roof
		end
		part.Size = source.Size * u
		part.CFrame = at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * u)
		part.Parent = model
	end
	local boxes = Data.colliders[name]
	if boxes then
		for _, mesh in model:GetChildren() do
			if mesh:IsA("BasePart") then
				mesh.CanCollide = false
			end
		end
		local tree = name:match("^MPine") ~= nil
		for _, box in boxes do
			local wall = Instance.new("Part")
			wall.Name = "Collider"
			wall.Anchored = true
			wall.CanTouch = false
			wall.CastShadow = false
			wall.Transparency = 1
			wall.Size = Vector3.new(box[4], box[5], box[6]) * u
			wall.CFrame = at
				* CFrame.new(Vector3.new(box[1], box[2], box[3]) * u)
				* CFrame.Angles(0, box[7], 0)
				* CFrame.Angles(0, 0, box[8])
			if tree then
				wall.CanQuery = false
			end
			wall.Parent = model
		end
	end
	local f = if name:match("^MPine") then nil else MoonBuildings.footprint(name)
	for _, l in data.lights do
		local p = at:PointToWorldSpace(Vector3.new(l[1], l[2], l[3]) * u)
		local glow = nearestGlow(model, p, 3 * k)
		if not glow then
			continue
		end
		local localP = Vector3.new(l[1], l[2], l[3])
		local inside = f ~= nil
			and math.abs(localP.X - f.centre.X) < f.half.X - 0.6
			and math.abs(localP.Z - f.centre.Z) < f.half.Z - 0.6
			and l[2] < 18
		local a = Instance.new("Attachment")
		a.Name = "Lamp"
		a.Parent = glow
		a.WorldPosition = p
		local light = Instance.new("PointLight")
		local orb = glow.Name == "Crystal"
		light.Color = if orb then ORB else WARM
		-- a room lamp only fills its room, so little of it reaches the street through the walls
		light.Range = if inside then 9 * math.min(k, 1.2) else (if orb then 18 else 13)
		light.Brightness = if inside then 0.9 else 1.1
		light.Shadows = false
		light:SetAttribute("Interior", inside)
		light.Parent = a
		stats.lights += 1
	end
	for _, m in Data.marks[name] or {} do
		local cf = at * CFrame.new(Vector3.new(m[2], m[3], m[4]) * u) * CFrame.Angles(0, m[5], 0)
		if m[1] == "Seat" then
			seat(cf, model)
			stats.seats += 1
		elseif m[1] == "Npc" or m[1] == "Counter" then
			local spot = holder(
				if m[1] == "Npc" then "NpcSpot" else "Counter",
				cf + Vector3.yAxis * (if m[1] == "Npc" then 3 else 0),
				model
			)
			spot:SetAttribute("Moonmere", true)
			if m[1] == "Npc" then
				stats.npcs += 1
			end
		end
	end
	for _, sm in data.smoke or {} do
		local h = holder("Chimney", at * CFrame.new(Vector3.new(sm[1], sm[2], sm[3]) * u), model)
		local puff = Instance.new("ParticleEmitter")
		puff.Texture = "rbxasset://textures/particles/smoke_main.dds"
		puff.Color = ColorSequence.new(Color3.fromRGB(200, 200, 214), Color3.fromRGB(150, 150, 166))
		puff.Size = NumberSequence.new(1.2 * k, 6 * k)
		puff.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.6),
			NumberSequenceKeypoint.new(0.6, 0.85),
			NumberSequenceKeypoint.new(1, 1),
		})
		puff.Lifetime = NumberRange.new(5, 8)
		puff.Rate = 1.2
		puff.Speed = NumberRange.new(2, 3.5)
		puff.Acceleration = Vector3.new(0.8, 0.4, -0.3)
		puff.Rotation = NumberRange.new(0, 360)
		puff.RotSpeed = NumberRange.new(-15, 15)
		puff.Parent = h
	end
	model.WorldPivot = at
	if not name:match("^MPine") then
		stats.buildings += 1
	end
	return model
end

return MoonBuildings
