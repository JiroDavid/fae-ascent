--!strict
-- where somebody wakes up after falling: the camp of the island he fell on, because nothing leads across the sea on foot
-- falling costs nothing else, everything in the save stays as it is
local Camps = require("../Data/Camps")

local Camp = {}

function Camp.nearest(x: number, z: number): Camps.Camp
	local best, closest = Camps[1], math.huge
	for _, camp in Camps do
		local far = (camp.x - x) ^ 2 + (camp.z - z) ^ 2
		if far < closest then
			best, closest = camp, far
		end
	end
	return best
end

return Camp
