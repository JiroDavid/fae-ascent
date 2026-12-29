--!strict
-- lab only: the movement course east of the dummies. Every edge has a name and says in the attribute Expect what the
-- ledge finder must answer (step, vault, mantle, hang or none), so a test can walk the whole list.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

if not require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Features")).Lab then
	return
end

local ORIGIN = Vector3.new(90, 0, 40)
local STONE, WARM = Color3.fromRGB(141, 138, 130), Color3.fromRGB(160, 134, 108)

local folder = Instance.new("Folder")
folder.Name = "Course"

local function block(name: string, at: Vector3, size: Vector3, expect: string?, tilt: number?): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Size = size
	part.Color = if expect == "none" then WARM else STONE
	part.Material = Enum.Material.Slate
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	part.CFrame = CFrame.new(ORIGIN + at + Vector3.new(0, size.Y / 2, 0)) * CFrame.Angles(math.rad(tilt or 0), 0, 0)
	part:SetAttribute("Expect", expect)
	part.Parent = folder
	return part
end

local function perch(part: Part)
	local spot = Instance.new("Attachment")
	spot.Name = "Perch"
	spot.Position = Vector3.new(0, part.Size.Y / 2, 0)
	spot.Parent = part
	CollectionService:AddTag(spot, "Perch")
end

-- one wall per height, side by side
for i, wall in { { 1, "step" }, { 2.5, "vault" }, { 3.2, "vault" }, { 5, "mantle" }, { 7, "mantle" }, { 14, "none" } } do
	block(`Wall{wall[1]}`, Vector3.new((i - 1) * 12, 0, 0), Vector3.new(10, wall[1] :: number, 3), wall[2] :: string)
end
-- edges that must be refused: too steep, no room above, marked as not climbable
block("Slope", Vector3.new(0, 0, -24), Vector3.new(10, 5, 5), "none", 40)
local low = block("LowRoof", Vector3.new(14, 0, -24), Vector3.new(10, 5, 4), "none")
block("LowRoofLid", low.Position - ORIGIN + Vector3.new(0, 4.5, 0), Vector3.new(10, 1, 6))
CollectionService:AddTag(block("Tagged", Vector3.new(28, 0, -24), Vector3.new(10, 5, 4), "none"), "NoClimb")

-- wall to pillars to roof, the chain from the reference
for i, pillar in { { 0, 6 }, { 14, 7 }, { 28, 9 }, { 40, 8 }, { 54, 11 } } do
	perch(block(`Pillar{i}`, Vector3.new(pillar[1], 0, -52), Vector3.new(3.4, pillar[2], 3.4), "mantle"))
end
local roof = block("Roof", Vector3.new(74, 0, -52), Vector3.new(16, 12, 16), "none")
perch(roof)
-- a long wall for wall running, and stairs to come back up
block("RunWall", Vector3.new(36, 0, -78), Vector3.new(60, 22, 3), "none")
for i = 1, 8 do
	block(`Stair{i}`, Vector3.new(74, 0, -43 + i * 3), Vector3.new(8, 13 - i * 1.5, 3), "step")
end

folder.Parent = workspace
