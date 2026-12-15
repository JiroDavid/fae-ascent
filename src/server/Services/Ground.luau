--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Map = require(ReplicatedStorage.Shared.Data.MapLayout)

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { workspace.Terrain }

-- height of the terrain surface under a point
return function(x: number, z: number): number
	local hit = workspace:Raycast(Vector3.new(x, Map.height(x, z) + 40, z), Vector3.new(0, -120, 0), params)
	return if hit then hit.Position.Y else 0
end
