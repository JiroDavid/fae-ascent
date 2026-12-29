--!strict
-- puts the ferry into the running place: a boat and a post at every dock of MapLayout, and a pier where there is none.
-- Everything is a copy of a mesh the place already has, standing in until the ferry has its own models
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Map = require(ReplicatedStorage.Shared.Data.MapLayout)
local Ferry = require(ReplicatedStorage.Shared.Rules.Ferry)

local TIMBER, DARK, BRASS = Color3.fromRGB(135, 95, 70), Color3.fromRGB(84, 58, 44), Color3.fromRGB(214, 168, 84)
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
	local at = flat(dock.post, dock.y)
	local frame = CFrame.lookAt(at, at - Vector3.new(dock.out[1], 0, dock.out[2]))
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
	label.TextColor3 = Color3.fromRGB(248, 232, 200)
	label.Text = "FERRY"
	label.Parent = face

	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "FerryPrompt"
	prompt.ActionText, prompt.ObjectText = "Take the ferry", dock.name
	prompt.KeyboardKeyCode, prompt.GamepadKeyCode = Enum.KeyCode.T, Enum.KeyCode.DPadUp
	prompt.MaxActivationDistance = 14
	prompt.RequiresLineOfSight = false
	prompt.Parent = pole
	model.Parent = parent
end

local function pier(parent: Instance, dock: Map.Dock, piers: Instance?)
	local out = Vector3.new(dock.out[1], 0, dock.out[2])
	for i, tile in dock.pier or {} do
		local at = flat(tile, dock.y)
		local frame = CFrame.lookAt(at, at + out)
		if not copy(piers and piers:FindFirstChild("Deck"), parent, frame) then
			local size = Vector3.new(12.6, 1, 13.4)
			block(parent, size, frame * CFrame.new(0, -0.5, 0), TIMBER, Enum.Material.WoodPlanks)
		end
		if i ~= 2 then
			copy(piers and piers:FindFirstChild("PostLamp"), parent, frame * CFrame.new(-7.2, -0.6, 0))
		end
	end
end

-- false where there are no islands to sail between
function FerryBuild.build(): boolean
	local docks = workspace:FindFirstChild("AsterDocks")
	local source = docks and docks:FindFirstChild("Docks_Boat_5")
	if not (source and source:IsA("MeshPart")) then
		if workspace:FindFirstChild("AsterIsle") then
			warn("ferry: AsterDocks.Docks_Boat_5 is gone, so there is no ferry")
		end
		return false
	end
	local folder = Instance.new("Folder")
	folder.Name = "Ferry"
	local moon = workspace:FindFirstChild("MoonVibe")
	local piers = moon and moon:FindFirstChild("Piers")
	local template = boat(source)
	for _, dock in Map.docks do
		local moored = template:Clone()
		moored.Name = `Boat_{dock.id}`
		moored:PivotTo(FerryBuild.berth(dock))
		moored.Parent = folder
		pier(folder, dock, piers)
		sign(folder, dock)
	end
	folder.Parent = workspace
	-- the client sails a copy of its own
	template.Parent = ReplicatedStorage
	return true
end

return FerryBuild
