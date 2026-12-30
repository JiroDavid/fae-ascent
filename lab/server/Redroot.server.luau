--!strict
-- lab only: the infected forest west of the dummies, walked in from -z. The building is Map/InfectedBuild, the same as
-- the main map's. workspace LabRedroot says where the meshes came from.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Map = ServerScriptService:WaitForChild("Server"):WaitForChild("Map")
local InfectedBuild = require(Map:WaitForChild("InfectedBuild")) :: any

local ORIGIN = CFrame.new(-170, 0, -120)

local built = InfectedBuild.redroot(ORIGIN, { floor = true })
built.folder.Parent = workspace
workspace:SetAttribute("LabRedroot", `{built.how}: {built.drawn} parts, {built.missing} left out`)

-- who lives here: kind, x, z, half the width of its field, how many
local marks = workspace:WaitForChild("MobSpots")
for _, spot in
	{
		{ "silk_grub", -13, -5, 7, 3 },
		{ "needle_drone", 15, -6, 5, 1 },
		{ "swallowed_bandit", 1, 9, 6, 1 },
		{ "redroot_boar", 45, -6, 9, 2 },
	}
do
	local x, z, half = spot[2] :: number, spot[3] :: number, spot[4] :: number
	local mark = Instance.new("Part")
	mark.Name = spot[1] :: string
	mark.Anchored, mark.CanCollide, mark.CanQuery, mark.CanTouch, mark.Transparency = true, false, false, false, 1
	mark.Size = Vector3.new(half * 2, 1, half * 2)
	mark.Position = ORIGIN:PointToWorldSpace(Vector3.new(x, 0.7, z))
	mark:SetAttribute("Count", spot[5])
	mark.Parent = marks
end
