--!strict
-- may an enemy appear here? The world is asked through functions (server/Map/SpawnProbe), so the rule can be tested
local SpawnCheck = {}

export type World = {
	-- where MobService would put its feet: the height, the up part of the normal, and whether that is a floor to live
	-- on (not the top of a wall or of a building). Nothing when there is no ground
	ground: (x: number, z: number) -> (number?, number, boolean),
	-- the highest solid thing over a point
	top: (x: number, z: number) -> number?,
	-- how deep the water is at a point, nothing where it is dry
	water: (x: number, z: number) -> number?,
	-- does something solid cross a body of this width and height with its feet here
	solid: (x: number, y: number, z: number, radius: number, height: number) -> boolean,
}
export type Body = { radius: number, height: number }
export type Field = { x: number, z: number, r: number }
export type Problem = "no ground" | "on a roof" | "in water" | "in a wall" | "under a roof" | "steep" | "off its field"

local LEVEL = 0.85
-- how far the ground under the edge of a body may differ from the ground under its middle
local STEP, SLOPE = 0.6, 0.6
-- a puddle this deep does not matter; under a roof is anything solid this far above the feet
local WET, OVER = 0.3, 0.6

-- nothing when the place is good. y: the height of the ground there
function SpawnCheck.judge(world: World, x: number, z: number, body: Body, field: Field?): (Problem?, number?)
	local y, up, floor = world.ground(x, z)
	if not y then
		return "no ground", nil
	elseif field and (x - field.x) ^ 2 + (z - field.z) ^ 2 > field.r ^ 2 then
		return "off its field", y
	elseif not floor then
		return "on a roof", y
	end
	local points = { { x, z } }
	local wide = body.radius + 1
	for i = 0, 7 do
		local angle = i * math.pi / 4
		table.insert(points, { x + math.cos(angle) * wide, z + math.sin(angle) * wide })
	end
	for _, point in points do
		local depth = world.water(point[1], point[2])
		if depth and depth > WET then
			return "in water", y
		end
	end
	if world.solid(x, y, z, body.radius, body.height) then
		return "in a wall", y
	end
	for _, point in points do
		local top, under = world.top(point[1], point[2]), world.ground(point[1], point[2])
		if top and top > (under or y) + OVER then
			return "under a roof", y
		end
	end
	if up < LEVEL then
		return "steep", y
	end
	for _, point in points do
		local under = world.ground(point[1], point[2])
		if not under or math.abs(under - y) > wide * SLOPE + STEP then
			return "steep", y
		end
	end
	return nil, y
end

return SpawnCheck
