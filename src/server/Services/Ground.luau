--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Map = require(ReplicatedStorage.Shared.Data.MapLayout)

-- what may be stood on besides the terrain. Buildings, trees and props are left out, so nothing lands on a roof.
-- Baseplate and LabSpots are the lab's floors
local FLOORS = {
	"AsterIsle",
	"AsterFoundation",
	"AsterPaving",
	"AsterSquares",
	"AsterDenseGround",
	"AsterDocks",
	"ElderwoodDock",
	"ForgeDock",
	"Baseplate",
	"LabSpots",
	"Warden",
	"LabAssayer",
}

-- in the main map the Warden's court lies inside the infected forest's folder, and of the cloister's home only its
-- floors count, so that nothing lands on a wall
local function floorOf(child: Instance): Instance?
	if child.Name == "InfectedForest" then
		return child:FindFirstChild("Warden")
	elseif child.Name == "CloisterHome" then
		return child:FindFirstChild("Floors")
	end
	return if table.find(FLOORS, child.Name) then child else nil
end

local floors: { Instance } = { workspace.Terrain }
for _, child in workspace:GetChildren() do
	local floor = floorOf(child)
	if floor then
		table.insert(floors, floor)
	end
end

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = floors
params.RespectCanCollide = true

-- the lab builds its fields while the server starts, so a floor may come after this list was made
workspace.ChildAdded:Connect(function(child: Instance)
	local floor = floorOf(child)
	if floor then
		table.insert(floors, floor)
		params.FilterDescendantsInstances = floors
	end
end)

-- height of the ground under a point, and whether it was really found.
-- On a miss it is the sampled height of the built map, never a bare 0
return function(x: number, z: number): (number, boolean)
	local expected = Map.height(x, z)
	-- close to where the ground should be first, so a bridge or an arch far above does not count
	local hit = workspace:Raycast(Vector3.new(x, expected + 40, z), Vector3.new(0, -120, 0), params)
		or workspace:Raycast(Vector3.new(x, 1000, z), Vector3.new(0, -1200, 0), params)
	if hit then
		return hit.Position.Y, true
	end
	return expected, false
end
