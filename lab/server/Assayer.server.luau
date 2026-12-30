--!strict
-- lab only: the weighing hall, far east of the dummies on ground of its own. A round stone floor, a wall close behind
-- the throne (The Assayer never turns), pillars to hide behind and small warm lamps; set the night to judge the light.
-- A pad by the lab spawn takes you in at its door.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local BossFights = require(Shared.Data.BossFights)

local Plan = require(script.Parent:WaitForChild("HallPlan"))

-- nothing of the other fields is nearer than this hall is wide
local MIDDLE = Vector3.new(Plan.middle[1], Plan.middle[2], Plan.middle[3])
local FLOOR, ARENA = Plan.floor, Plan.arena
-- studs from the middle to the wall behind the throne, it looks toward -z
local BACK = Plan.back
local PAD_AT = Vector3.new(36, 0.6, 40)
-- the city's own stone, gold and iron (art/city_palette.py), so a red mark stands out from the floor by day and night
local STONE, WORN = Color3.fromRGB(195, 183, 161), Color3.fromRGB(185, 173, 151)
local TRIM, GOLD, IRON = Color3.fromRGB(228, 219, 202), Color3.fromRGB(185, 138, 62), Color3.fromRGB(58, 54, 52)
local FLAME = Color3.fromRGB(255, 184, 112)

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

-- the floor: one disc, and the weighing circle in it with a line of gold round it
column(floor, 2, FLOOR * 2, MIDDLE - Vector3.new(0, 2, 0), WORN)
column(floor, 0.06, 53, MIDDLE - Vector3.new(0, 0.05, 0), GOLD)
column(floor, 0.1, 52, MIDDLE - Vector3.new(0, 0.05, 0), STONE)

local half = math.sqrt(FLOOR ^ 2 - BACK ^ 2)
local wall = part(
	solid,
	Vector3.new(half * 2, 34, 3),
	CFrame.new(MIDDLE + Vector3.new(0, 17, BACK + 1.5)),
	STONE,
	Enum.Material.Brick
)
-- the sun stands behind it: its shadow lay over all of the floor one fights on
wall.CastShadow = false

-- the ledge the throne is let into. It fills the ground beside it as far as nobody gets (Rules/BossKeep)
local front = (BossFights.assayer :: any).closed.front :: number
local ledge = Plan.ledge
for _, side in { { -half, ledge.left }, { ledge.right, half } } do
	local wide, x = side[2] - side[1], (side[1] + side[2]) / 2
	local deep = BACK - front
	for _, course in { { 0, ledge.high - 0.4, 0.25, STONE }, { ledge.high - 0.4, 0.4, 0, TRIM } } :: { { any } } do
		local size = Vector3.new(wide, course[2], deep - course[3])
		local at = MIDDLE + Vector3.new(x, course[1] + course[2] / 2, BACK - size.Z / 2)
		part(solid, size, CFrame.new(at), course[4], Enum.Material.Slate)
	end
end

-- a small warm lamp: a flame behind glass in an iron frame, and light that ends a few steps from it
local function lamp(at: Vector3, range: number, bright: number)
	local flame = part(solid, Vector3.new(0.6, 1, 0.6), CFrame.new(at), FLAME, Enum.Material.Neon)
	flame.CanCollide, flame.CastShadow = false, false
	for _, up in { -0.65, 0.65 } do
		local cap =
			part(solid, Vector3.new(1.1, 0.3, 1.1), CFrame.new(at + Vector3.new(0, up, 0)), IRON, Enum.Material.Metal)
		cap.CanCollide = false
	end
	local glow = Instance.new("PointLight")
	glow.Color, glow.Range, glow.Brightness, glow.Shadows = FLAME, range, bright, false
	glow.Parent = flame
end

for _, degrees in Plan.pillars.angles do
	local a = math.rad(degrees)
	local at = MIDDLE + Vector3.new(math.sin(a), 0, -math.cos(a)) * Plan.pillars.out
	local pillar = column(solid, 30, Plan.pillars.wide, at, STONE)
	-- they stand between lens and player now and then (client/CameraClear)
	pillar:AddTag("CameraFades")
	lamp(at + (MIDDLE - at).Unit * 3.1 + Vector3.new(0, 9, 0), 20, 1.1)
end
-- two on posts at the sides of the throne: its own stone is nearly black, and nothing else lights its front
for _, x in { ledge.left - 3, ledge.right + 3 } do
	local foot = MIDDLE + Vector3.new(x, ledge.high, front + 1)
	column(solid, 5, 0.5, foot, IRON).Material = Enum.Material.Metal
	lamp(foot + Vector3.new(0, 5.8, 0), 22, 1.6)
end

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
		local at = MIDDLE + Vector3.new(0, 3, -Plan.door)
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
