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

-- ------------------------------------------------------------ the playground behind the course: grounds to walk on, a tunnel
-- to crouch and one to crawl through, a ladder, a ramp and a pool
local YARD = Vector3.new(0, 0, 34)
local function slab(name: string, at: Vector3, size: Vector3, material: Enum.Material, colour: Color3): Part
	local part = block(name, YARD + at, size)
	part.Material, part.Color = material, colour
	return part
end
local GROUNDS: { { any } } = {
	{ "Grass", Enum.Material.Grass, Color3.fromRGB(92, 122, 66) },
	{ "Sand", Enum.Material.Sand, Color3.fromRGB(212, 190, 140) },
	{ "Snow", Enum.Material.Snow, Color3.fromRGB(235, 240, 245) },
	{ "Wood", Enum.Material.WoodPlanks, Color3.fromRGB(140, 100, 66) },
	{ "Stone", Enum.Material.Slate, STONE },
	{ "Mud", Enum.Material.Mud, Color3.fromRGB(96, 74, 54) },
	{ "Metal", Enum.Material.Metal, Color3.fromRGB(120, 124, 130) },
}
for i, ground in GROUNDS do
	slab(ground[1], Vector3.new((i - 1) * 10, 0, 0), Vector3.new(10, 0.4, 16), ground[2], ground[3])
end
for i, gap in { 4.1, 2.6 } do
	local x = 6 + (i - 1) * 18
	for side = -1, 1, 2 do
		slab(`TunnelWall{gap}`, Vector3.new(x + side * 4, 0, 22), Vector3.new(1, gap, 14), Enum.Material.Slate, STONE)
	end
	local lid = slab(`TunnelLid{gap}`, Vector3.new(x, 0, 22), Vector3.new(9, 1, 14), Enum.Material.WoodPlanks, WARM)
	lid.Position += Vector3.new(0, gap, 0)
end
slab("LadderTower", Vector3.new(46, 0, 26), Vector3.new(8, 18, 8), Enum.Material.Slate, WARM)
local rungs =
	slab("Rungs", Vector3.new(46, 0, 21.8), Vector3.new(3, 18, 0.3), Enum.Material.Wood, Color3.fromRGB(110, 78, 50))
rungs.CanCollide = false
CollectionService:AddTag(rungs, "Ladder")
for y = 1, 17 do
	local rung = slab("Rung", Vector3.new(46, 0, 21.55), Vector3.new(3, 0.25, 0.3), Enum.Material.Wood, WARM)
	rung.Position += Vector3.new(0, y - 0.1, 0)
	rung.CanCollide = false
end
local ramp = slab("Ramp", Vector3.new(64, 0, 26), Vector3.new(10, 1, 24), Enum.Material.Slate, STONE)
ramp.CFrame = CFrame.new(ORIGIN + YARD + Vector3.new(64, 4, 26)) * CFrame.Angles(math.rad(-22), 0, 0)
-- the pool stands on the floor: steps up on one side, a board to jump from on the other
local POOL, DEEP = Vector3.new(24, 0, 58), 14
for _, wall in
	{
		{ Vector3.new(0, 0, -15), Vector3.new(44, DEEP, 2) },
		{ Vector3.new(0, 0, 15), Vector3.new(44, DEEP, 2) },
		{ Vector3.new(-21, 0, 0), Vector3.new(2, DEEP, 28) },
		{ Vector3.new(21, 0, 0), Vector3.new(2, DEEP, 28) },
	}
do
	slab("PoolWall", POOL + wall[1], wall[2], Enum.Material.Slate, STONE)
end
for i = 1, 14 do
	slab("PoolStep", POOL + Vector3.new(-22 - i * 2, 0, 0), Vector3.new(2, DEEP - i, 10), Enum.Material.Slate, STONE)
end
slab("Board", POOL + Vector3.new(24, 0, 0), Vector3.new(4, DEEP + 14, 4), Enum.Material.WoodPlanks, WARM)
workspace.Terrain:FillBlock(
	CFrame.new(ORIGIN + YARD + POOL + Vector3.new(0, DEEP / 2 - 0.5, 0)),
	Vector3.new(36, DEEP - 1, 24),
	Enum.Material.Water
)

folder.Parent = workspace
