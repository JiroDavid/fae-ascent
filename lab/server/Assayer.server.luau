--!strict
-- lab only: the weighing hall, far east of the dummies on ground of its own. A round stone floor, a wall close behind
-- the throne (The Assayer never turns), pillars to hide behind and low warm lamps; set the night to judge the light.
-- A pad by the lab spawn takes you in at its door.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end

-- nothing of the other fields is nearer than this hall is wide
local MIDDLE = Vector3.new(580, 0, 220)
local FLOOR, ARENA = 66, 60
-- studs from the middle to the wall behind the throne, it looks toward -z
local BACK = 12
local PAD_AT = Vector3.new(36, 0.6, 40)

local floor = Instance.new("Folder")
floor.Name = "LabAssayer"
local solid = Instance.new("Folder")
solid.Name = "LabAssayerHall"

local function part(parent: Instance, size: Vector3, at: CFrame, colour: Color3, material: Enum.Material): Part
	local out = Instance.new("Part")
	out.Anchored, out.Locked = true, true
	out.Size, out.CFrame = size, at
	out.Color, out.Material = colour, material
	out.TopSurface, out.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	out.Parent = parent
	return out
end

local function column(parent: Instance, height: number, width: number, at: Vector3, colour: Color3): Part
	local out = part(parent, Vector3.new(height, width, width), CFrame.identity, colour, Enum.Material.Slate)
	out.Shape = Enum.PartType.Cylinder
	out.CFrame = CFrame.new(at + Vector3.new(0, height / 2, 0)) * CFrame.Angles(0, 0, math.rad(90))
	return out
end

-- the floor: slabs in a ring of courses would be nicer; one disc with a darker weighing circle is enough to judge by
column(floor, 2, FLOOR * 2, MIDDLE - Vector3.new(0, 2, 0), Color3.fromRGB(96, 90, 80))
column(floor, 0.1, 52, MIDDLE - Vector3.new(0, 0.05, 0), Color3.fromRGB(74, 68, 60))

local half = math.sqrt(FLOOR ^ 2 - BACK ^ 2)
part(
	solid,
	Vector3.new(half * 2, 34, 3),
	CFrame.new(MIDDLE + Vector3.new(0, 17, BACK + 1.5)),
	Color3.fromRGB(52, 50, 48),
	Enum.Material.Brick
)

-- pillars in front of the wall, open toward the door
for _, degrees in { -100, -60, -25, 25, 60, 100 } do
	local a = math.rad(degrees)
	local at = MIDDLE + Vector3.new(math.sin(a) * 46, 0, -math.cos(a) * 46)
	if at.Z < MIDDLE.Z + BACK then
		column(solid, 30, 5, at, Color3.fromRGB(70, 66, 60))
		local lamp = part(
			solid,
			Vector3.new(1, 1.4, 1),
			CFrame.new(at + (MIDDLE - at).Unit * 3 + Vector3.new(0, 9, 0)),
			Color3.fromRGB(255, 178, 96),
			Enum.Material.Neon
		)
		lamp.CanCollide = false
		local glow = Instance.new("PointLight")
		glow.Color, glow.Range, glow.Brightness = Color3.fromRGB(255, 170, 92), 30, 0.9
		glow.Parent = lamp
	end
end

-- nobody walks through the throne. Low, so the blows of the boss still see over it
local block =
	part(solid, Vector3.new(12, 3, 10), CFrame.new(MIDDLE + Vector3.new(0, 1.5, 2)), Color3.new(), Enum.Material.Slate)
block.Transparency = 1

local pad = part(floor, Vector3.new(6, 0.4, 6), CFrame.new(PAD_AT), Color3.fromRGB(185, 138, 62), Enum.Material.Slate)
local sign = Instance.new("BillboardGui")
sign.Size = UDim2.fromOffset(160, 32)
sign.StudsOffsetWorldSpace = Vector3.new(0, 4, 0)
sign.MaxDistance = 60
local label = Instance.new("TextLabel")
label.Size = UDim2.fromScale(1, 1)
label.BackgroundTransparency = 1
label.Text = "Weighing hall"
label.TextColor3 = Color3.fromRGB(236, 228, 212)
label.TextStrokeTransparency = 0.3
label.TextScaled = true
label.Parent = sign
sign.Parent = pad
pad.Touched:Connect(function(hit)
	local character = hit:FindFirstAncestorOfClass("Model")
	if character and Players:GetPlayerFromCharacter(character) then
		local at = MIDDLE + Vector3.new(0, 3, -44)
		character:PivotTo(CFrame.lookAt(at, MIDDLE + Vector3.new(0, 3, 0)))
	end
end)

floor.Parent = workspace
solid.Parent = workspace

-- the boss itself: a field of MobService, its middle the middle of the hall (Spots makes the folder)
local field = Instance.new("Part")
field.Name, field.Anchored, field.Transparency = "assayer", true, 1
field.CanCollide, field.CanQuery, field.CanTouch = false, false, false
field.Size, field.Position = Vector3.new(ARENA * 2, 1, ARENA * 2), MIDDLE + Vector3.new(0, 0.5, 0)
field:SetAttribute("Count", 1)
field.Parent = workspace:WaitForChild("MobSpots")
