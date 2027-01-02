--!strict
-- which place of Data/Sights somebody stands at
local Map = require("../Data/MapLayout")
local Sights = require("../Data/Sights")

local Visit = {}

-- studs up and down that still count as the same floor
Visit.FLOOR = 24

function Visit.at(x: number, y: number, z: number): string?
	for id, sight in Sights do
		if (sight.x - x) ^ 2 + (sight.z - z) ^ 2 <= sight.r ^ 2 and math.abs(sight.y - y) <= Visit.FLOOR then
			return id
		end
	end
	return nil
end

-- the field of MapLayout around a point
function Visit.field(x: number, z: number): string?
	for id, area in Map.areas do
		if area.levels and (area.x - x) ^ 2 + (area.z - z) ^ 2 <= area.r ^ 2 then
			return id
		end
	end
	return nil
end

return Visit
