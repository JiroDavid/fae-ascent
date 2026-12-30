--!strict
-- how high the middle of the root is over the soles. No engine types: the tests have none
local Stand = {}

-- the legs of an R6 body are not in its HipHeight
Stand.LEGS = 2

function Stand.of(hum: Humanoid, root: BasePart): number
	local rig = hum.RigType :: any
	local legs = if rig and rig.Name == "R6" then Stand.LEGS else 0
	return hum.HipHeight + root.Size.Y / 2 + legs
end

return Stand
