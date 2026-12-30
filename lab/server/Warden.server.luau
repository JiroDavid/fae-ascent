--!strict
-- lab only: the Warden's post, where Vaelith is fought, far north of the dummies and raised clear of the baseplate.
-- A pad by the lab spawn takes you to the head of its stair. The building is Map/InfectedBuild, the same as the main
-- map's. workspace LabWarden says where the meshes came from.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Data = require(Shared:WaitForChild("Data"):WaitForChild("WardenSample")) :: any
local Map = ServerScriptService:WaitForChild("Server"):WaitForChild("Map")
local InfectedBuild = require(Map:WaitForChild("InfectedBuild")) :: any

-- the court's floor top; its forest floor is 14 below and must clear the baseplate
local ORIGIN = CFrame.new(0, 24, -520)
local PAD_AT = Vector3.new(24, 0.6, 40)

local built = InfectedBuild.warden(ORIGIN, { floor = true })
local folder = built.folder

local arrive = ORIGIN * CFrame.new(Data.entrance[1], Data.entrance[2], Data.entrance[3])
local pad = Instance.new("Part")
pad.Name = "ToWarden"
pad.Size = Vector3.new(6, 0.4, 6)
pad.Position = PAD_AT
pad.Anchored = true
pad.Color = Color3.fromRGB(94, 127, 114)
pad.Material = Enum.Material.Slate
pad.Parent = folder
local sign = Instance.new("BillboardGui")
sign.Size = UDim2.fromOffset(160, 32)
sign.StudsOffsetWorldSpace = Vector3.new(0, 4, 0)
sign.MaxDistance = 60
local label = Instance.new("TextLabel")
label.Size = UDim2.fromScale(1, 1)
label.BackgroundTransparency = 1
label.Text = "Warden's post"
label.TextColor3 = Color3.fromRGB(236, 228, 212)
label.TextStrokeTransparency = 0.3
label.TextScaled = true
label.Parent = sign
sign.Parent = pad
pad.Touched:Connect(function(hit)
	local character = hit:FindFirstAncestorOfClass("Model")
	if character and Players:GetPlayerFromCharacter(character) then
		-- face down the stair, toward the court
		character:PivotTo(CFrame.lookAt(arrive.Position, Vector3.new(ORIGIN.X, arrive.Y, ORIGIN.Z)))
	end
end)

folder.Parent = workspace
-- Vaelith himself: a field of MobService, its middle the middle of the court (Spots makes the folder)
local fight = Instance.new("Part")
fight.Name, fight.Anchored, fight.Transparency = "vaelith", true, 1
fight.CanCollide, fight.CanQuery, fight.CanTouch = false, false, false
fight.Size, fight.Position = Vector3.new(128, 1, 128), ORIGIN.Position
fight:SetAttribute("Count", 1)
fight.Parent = workspace:WaitForChild("MobSpots")

workspace:SetAttribute("LabWarden", `{built.how}: {built.drawn} parts, {built.missing} left out`)
