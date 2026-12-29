--!strict
-- puts the ferry into the running place: a boat, a bell post and the ferryman's desk at every dock of MapLayout, and a
-- pier where there is none. The models come from art/ferry.py (art/out/ferry/FerryKit.fbx) and FerryData. While KIT is
-- 0, or the kit does not load, copies of what the place already has stand in for them
local InsertService = game:GetService("InsertService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Map = require(ReplicatedStorage.Shared.Data.MapLayout)
local Ferry = require(ReplicatedStorage.Shared.Rules.Ferry)
local FerryData = require(script.Parent.FerryData) :: any
local retry = require(script.Parent.Parent.Services.Retry)

-- the uploaded FerryKit.fbx
local KIT = 91612730765458

local TIMBER, DARK, BRASS = Color3.fromRGB(135, 95, 70), Color3.fromRGB(84, 58, 44), Color3.fromRGB(214, 168, 84)
local CREAM = Color3.fromRGB(248, 232, 200)
-- the two-master in Aster's harbour. Its mesh lies askew in its box: this is the middle of the hull at the waterline,
-- looking to the bow, measured with ray casts
local TILT = math.rad(18)
local HULL = CFrame.lookAt(
	Vector3.new(-1.9, -14.25, -0.62),
	Vector3.new(-1.9, -14.25, -0.62) + Vector3.new(-math.sin(TILT), 0, math.cos(TILT))
)

local FerryBuild = {}

local function flat(point: { number }, y: number): Vector3
	return Vector3.new(point[1], y, point[2])
end

function FerryBuild.berth(dock: Map.Dock): CFrame
	local x, z, dx, dz = Ferry.lane(dock, "depart", 0)
	return CFrame.lookAt(Vector3.new(x, 0, z), Vector3.new(x + dx, 0, z + dz))
end

-- where a passenger stands on the open deck, clear of the masts
function FerryBuild.seat(userId: number): CFrame
	local place = Ferry.SEATS[userId % #Ferry.SEATS + 1]
	return CFrame.new(place[1], Ferry.DECK, place[2])
end

local function block(parent: Instance, size: Vector3, at: CFrame, colour: Color3, material: Enum.Material): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.Size, part.CFrame, part.Color, part.Material = size, at, colour, material
	part.Parent = parent
	return part
end

local function copy(source: Instance?, parent: Instance, at: CFrame): Model?
	if not (source and source:IsA("Model")) then
		return nil
	end
	local model = source:Clone()
	model:PivotTo(at)
	model.Parent = parent
	return model
end

-- the kit: one mesh for each material of a piece, dressed in the colours of the island it stands on
type Kit = { [string]: MeshPart }
type Home = { look: string, name: string }
local HOMES: { [string]: Home } = {
	["City of Aster"] = { look = "aster", name = "Aster" },
	Elderwood = { look = "elder", name = "Elder" },
	["The Forge"] = { look = "forge", name = "Forge" },
	Moonmere = { look = "moon", name = "Moon" },
}
local THIN = { Glow = true, Rune = true, Rope = true, Parchment = true }

local function loadKit(): Kit?
	if KIT == 0 then
		return nil
	end
	local model = retry("ferry: the kit", function()
		return InsertService:LoadAsset(KIT)
	end)
	if not model then
		return nil
	end
	local kit: Kit = {}
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") then
			kit[d.Name] = d
		end
	end
	for name, piece in FerryData.pieces do
		for _, mesh in piece.meshes do
			if not kit[`{name}__{mesh[1]}`] then
				warn(`ferry: the kit has no {name}__{mesh[1]}`)
				return nil
			end
		end
	end
	return kit
end

local function piece(kit: Kit, name: string, look: string, at: CFrame, parent: Instance): Model
	local model = Instance.new("Model")
	model.Name = name
	for _, mesh in FerryData.pieces[name].meshes do
		local mat: string = mesh[1]
		local dress = FerryData.looks[look][mat]
		local part = kit[`{name}__{mat}`]:Clone()
		part.Name = mat
		part.TextureID = ""
		part.Anchored = true
		-- the boxes from solids() are what is walked on and bumped into
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.Size = Vector3.new(mesh[5], mesh[6], mesh[7])
		part.CFrame = at * CFrame.new(mesh[2], mesh[3], mesh[4])
		part.Color = Color3.fromRGB(dress[1], dress[2], dress[3])
		part.Material = (Enum.Material :: any)[dress[4]]
		part.MaterialVariant = dress[5]
		part.CastShadow = not THIN[mat]
		part.Parent = model
	end
	model.WorldPivot = at
	model.Parent = parent
	return model
end

local function solids(name: string, at: CFrame, parent: Instance)
	for _, s in FerryData.pieces[name].solids do
		local climb = s[1] == "climb"
		local part: BasePart = if climb then Instance.new("TrussPart") else Instance.new("Part")
		part.Name = "Solid"
		part.Anchored = true
		part.Transparency = 1
		part.CastShadow, part.CanTouch = false, false
		part.Material = Enum.Material.WoodPlanks
		part.Size = if climb then Vector3.new(2, 6, 2) else Vector3.new(s[2], s[3], s[4])
		local place = if s[8]
			then CFrame.new(s[5], s[6], s[7], s[8], s[9], s[10], s[11], s[12], s[13], s[14], s[15], s[16])
			else CFrame.new(s[5], s[6], s[7])
		-- a truss is two studs deep at the least, so it goes back into the hull and only its rungs stand out
		if climb then
			place *= CFrame.new(-math.sign(s[5]) * 0.7, 0, 0)
		end
		part.CFrame = at * place
		part.Parent = parent
	end
end

local function lamp(model: Model, range: number)
	local glow = model:FindFirstChild("Glow")
	local light = Instance.new("PointLight")
	light.Color = Color3.fromRGB(255, 184, 112)
	light.Range, light.Brightness, light.Shadows = range, 0.8, false
	light.Parent = glow
end

local function put(kit: Kit, name: string, look: string, at: CFrame, parent: Instance): Model
	local model = piece(kit, name, look, at, parent)
	solids(name, at, model)
	if name == "FerryLantern" or name == "FerrySternLamp" then
		lamp(model, 14)
	end
	return model
end

local function kitBoat(kit: Kit): Model
	local model = Instance.new("Model")
	model.Name = "FerryBoat"
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	for _, name in FerryData.boat do
		put(kit, name, "boat", CFrame.identity, model)
	end
	for _, thing in FerryData.aboard do
		put(kit, thing[1], "boat", CFrame.new(thing[2], thing[3], thing[4]) * CFrame.Angles(0, thing[5], 0), model)
	end
	model.WorldPivot = CFrame.identity
	return model
end

-- the post faces the shore, so what is written on it is read on the way to the boat
local function postFrame(dock: Map.Dock): CFrame
	local at = flat(dock.post, dock.y)
	return CFrame.lookAt(at, at - Vector3.new(dock.out[1], 0, dock.out[2]))
end

local function words(parent: Instance, at: CFrame, face: Enum.NormalId, text: string)
	local plate = block(parent, Vector3.new(3, 0.75, 0.05), at, DARK, Enum.Material.WoodPlanks)
	plate.Name, plate.Transparency = "Words", 1
	plate.CanCollide, plate.CanQuery, plate.CanTouch, plate.CastShadow = false, false, false, false
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 80
	gui.MaxDistance = 120
	gui.Parent = plate
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Font = Enum.Font.Oswald
	label.TextSize = 60
	label.TextColor3 = CREAM
	label.Text = text
	label.Parent = gui
end

local function prompt(parent: Instance, dock: Map.Dock)
	local ask = Instance.new("ProximityPrompt")
	ask.Name = "FerryPrompt"
	ask.ActionText, ask.ObjectText = "Take the ferry", dock.name
	ask.KeyboardKeyCode, ask.GamepadKeyCode = Enum.KeyCode.T, Enum.KeyCode.DPadUp
	ask.MaxActivationDistance = Ferry.ASK
	ask.RequiresLineOfSight = false
	ask.Parent = parent
end

local function kitPost(kit: Kit, parent: Instance, dock: Map.Dock)
	local home = HOMES[dock.island]
	local frame = postFrame(dock)
	local model = Instance.new("Model")
	model.Name = `Post_{dock.id}`
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	put(kit, "Post" .. home.name, home.look, frame, model)
	put(kit, "Sign" .. home.name, home.look, frame, model)
	local hang = FerryData.hangs["Bell" .. home.name]
	-- pivoted where it hangs: client/Ferry swings it when somebody rings for the boat
	put(kit, "Bell" .. home.name, home.look, frame * CFrame.new(hang[1], hang[2], hang[3]), model).Name = "Bell"
	local board = FerryData.boards["Sign" .. home.name]
	local middle = frame * CFrame.new(board[1], board[2], board[3])
	words(model, middle * CFrame.new(0, 0, -0.15), Enum.NormalId.Front, "FERRY")
	words(model, middle * CFrame.new(0, 0, 0.15), Enum.NormalId.Back, string.upper(dock.name))
	local handle = block(model, Vector3.one, frame * CFrame.new(0, 4.5, 0), DARK, Enum.Material.WoodPlanks)
	handle.Name, handle.Transparency = "Handle", 1
	handle.CanCollide, handle.CanQuery, handle.CanTouch, handle.CastShadow = false, false, false, false
	prompt(handle, dock)
	model.Parent = parent
end

-- the ferryman's desk, each thing on it a piece of its own. NpcCast puts the ferryman beside it
local function kitStand(kit: Kit, parent: Instance, dock: Map.Dock)
	local look = HOMES[dock.island].look
	local model = Instance.new("Model")
	model.Name = `Stand_{dock.id}`
	local side = if dock.stand > 0 then 1 else -1
	local desk = postFrame(dock) * CFrame.new(dock.stand, 0, Ferry.STAND_BACK)
	put(kit, "FerryDesk", look, desk, model)
	put(kit, "FerryLedger", look, desk * CFrame.new(0.4, 3.52, 0.05) * CFrame.Angles(-0.2, 0, 0), model)
	local crook = desk * CFrame.new(side * 2.15, 0, 0.5) * CFrame.Angles(0, if side > 0 then math.pi else 0, 0)
	put(kit, "FerryCrook", look, crook, model)
	put(kit, "FerryLantern", look, crook * CFrame.new(-1.2, 7.38, 0), model)
	model.Parent = parent
end

local MOONS = { "PierMoonNew", "PierMoonHalf", "PierMoonFull" }

local function tileFrame(dock: Map.Dock, i: number): CFrame
	local at = flat((dock.pier :: { { number } })[i], dock.y)
	return CFrame.lookAt(at, at + Vector3.new(dock.out[1], 0, dock.out[2]))
end

local function kitPier(kit: Kit, parent: Instance, dock: Map.Dock)
	for i in dock.pier or {} do
		local frame = tileFrame(dock, i)
		piece(kit, "PierDeck", "moon", frame, parent)
		piece(kit, MOONS[i], "moon", frame, parent)
		if i == 1 then
			local crook = frame * CFrame.new(4.6, 0, 0)
			put(kit, "FerryCrook", "moon", crook, parent)
			put(kit, "FerryLantern", "moon", crook * CFrame.new(-1.2, 7.38, 0), parent)
		end
	end
end

-- what stands in for the kit
local function boat(source: MeshPart): Model
	local model = Instance.new("Model")
	model.Name = "FerryBoat"
	-- streamed in one piece, so the moored one can be hidden while its passenger sails
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	local hull = source:Clone()
	hull.Name = "Hull"
	hull.Anchored = true
	hull.Parent = model
	model.WorldPivot = hull.CFrame * HULL
	return model
end

local function sign(parent: Instance, dock: Map.Dock)
	local frame = postFrame(dock)
	local model = Instance.new("Model")
	model.Name = `Post_{dock.id}`
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	local pole = block(model, Vector3.new(0.7, 9, 0.7), frame * CFrame.new(0, 4.5, 0), TIMBER, Enum.Material.WoodPlanks)
	block(model, Vector3.new(1.1, 0.5, 1.1), frame * CFrame.new(0, 9.2, 0), DARK, Enum.Material.WoodPlanks)
	block(model, Vector3.new(3.4, 0.4, 0.4), frame * CFrame.new(-1.6, 8.3, 0), DARK, Enum.Material.WoodPlanks)
	local bell = block(model, Vector3.new(1, 1, 1), frame * CFrame.new(-2.8, 7.4, 0), BRASS, Enum.Material.Metal)
	bell.Shape = Enum.PartType.Ball
	local board =
		block(model, Vector3.new(4.2, 1.8, 0.25), frame * CFrame.new(0, 5.8, -0.5), TIMBER, Enum.Material.WoodPlanks)
	local face = Instance.new("SurfaceGui")
	face.Face = Enum.NormalId.Front
	face.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	face.PixelsPerStud = 50
	face.Parent = board
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Font = Enum.Font.Oswald
	label.TextSize = 64
	label.TextColor3 = CREAM
	label.Text = "FERRY"
	label.Parent = face

	prompt(pole, dock)
	model.Parent = parent
end

local function pier(parent: Instance, dock: Map.Dock, piers: Instance?)
	for i in dock.pier or {} do
		local frame = tileFrame(dock, i)
		if not copy(piers and piers:FindFirstChild("Deck"), parent, frame) then
			local size = Vector3.new(12.6, 1, 13.4)
			block(parent, size, frame * CFrame.new(0, -0.5, 0), TIMBER, Enum.Material.WoodPlanks)
		end
		if i ~= 2 then
			copy(piers and piers:FindFirstChild("PostLamp"), parent, frame * CFrame.new(-7.2, -0.6, 0))
		end
	end
end

local function dress(folder: Folder, source: MeshPart?)
	local kit = loadKit()
	local moon = workspace:FindFirstChild("MoonVibe")
	local piers = moon and moon:FindFirstChild("Piers")
	for _, dock in Map.docks do
		if kit then
			kitPost(kit, folder, dock)
			kitStand(kit, folder, dock)
			kitPier(kit, folder, dock)
		else
			sign(folder, dock)
			pier(folder, dock, piers)
		end
	end
	local template = if kit then kitBoat(kit) elseif source then boat(source) else nil
	if not template then
		warn("ferry: no kit and no AsterDocks.Docks_Boat_5, so no boat is seen")
		return
	end
	for _, dock in Map.docks do
		local moored = template:Clone()
		moored.Name = `Boat_{dock.id}`
		moored:PivotTo(FerryBuild.berth(dock))
		moored.Parent = folder
	end
	-- the client sails a copy of its own, which nobody walks on
	for _, part in template:GetDescendants() do
		if part.Name == "Solid" then
			part:Destroy()
		end
	end
	template.Parent = ReplicatedStorage
end

-- false where there are no islands to sail between. The kit takes a moment to load, the piers' floors do not wait for it
function FerryBuild.build(): boolean
	if not workspace:FindFirstChild("AsterIsle") then
		return false
	end
	local folder = Instance.new("Folder")
	folder.Name = "Ferry"
	for _, dock in Map.docks do
		for i in dock.pier or {} do
			solids("PierDeck", tileFrame(dock, i), folder)
		end
	end
	folder.Parent = workspace
	local docks = workspace:FindFirstChild("AsterDocks")
	local source = docks and docks:FindFirstChild("Docks_Boat_5")
	task.spawn(dress, folder, if source and source:IsA("MeshPart") then source else nil)
	return true
end

return FerryBuild
