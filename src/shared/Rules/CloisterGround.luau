--!strict
-- how the terrain is levelled under the cloister (Data/CloisterSite): a height to go to, and how far to go there.
-- No engine types
local Site = require("../Data/CloisterSite")

local CloisterGround = {}

function CloisterGround.target(x: number, z: number): (number, number)
	local level, lair = Site.level, Site.lair
	local rect = level.rect
	local dx = math.max(rect[1] - x, 0, x - rect[2])
	local dz = math.max(rect[3] - z, 0, z - rect[4])
	local court = math.clamp(1 - math.sqrt(dx * dx + dz * dz) / level.feather, 0, 1)
	if court == 1 then
		return level.under, 1
	end
	local out = math.sqrt((x - lair.x) ^ 2 + (z - lair.z) ^ 2) - lair.r
	local den = math.clamp(1 - out / lair.feather, 0, 1)
	if court + den == 0 then
		return 0, 0
	end
	return (level.under * court + lair.height * den) / (court + den), math.max(court, den)
end

-- the ground once it is levelled, from the ground as it was
function CloisterGround.height(x: number, z: number, was: number): number
	local target, weight = CloisterGround.target(x, z)
	return was + (target - was) * weight
end

return CloisterGround
