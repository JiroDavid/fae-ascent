--!strict
-- the geometry of Data/InfectedSite, without a DataModel
local Site = require("../Data/InfectedSite")

local InfectedGround = {}

-- scene coordinates to the world, the same turn CFrame.Angles(0, yaw, 0) makes
function InfectedGround.world(scene: Site.Scene, x: number, z: number): (number, number)
	local c, s = math.cos(scene.yaw), math.sin(scene.yaw)
	return scene.x + x * c + z * s, scene.z - x * s + z * c
end

-- how sick an old tree here is: 1 where the forest or court stands (it has to go), 0 untouched, between on the way in
function InfectedGround.sickness(x: number, z: number): number
	if math.sqrt((x - Site.court.x) ^ 2 + (z - Site.court.z) ^ 2) < Site.courtClear then
		return 1
	end
	local d = math.sqrt((x - Site.forest.x) ^ 2 + (z - Site.forest.z) ^ 2)
	return math.clamp(1 - (d - Site.radius) / Site.fade, 0, 1)
end

-- how many of a field for so many players near
function InfectedGround.count(field: Site.Field, players: number): number
	return field.count[math.clamp(players, 1, #field.count)]
end

-- where the single roots come up on the last stretch of the path: x, z and size 0..1
function InfectedGround.roots(): { { number } }
	local out: { { number } } = {}
	local left = Site.creep
	for i = #Site.path, 2, -1 do
		local a, b = Site.path[i], Site.path[i - 1]
		local dx, dz = b[1] - a[1], b[2] - a[2]
		local length = math.sqrt(dx * dx + dz * dz)
		local at = 0
		while at < math.min(length, left) do
			local near = (left - at) / Site.creep
			local side = if #out % 2 == 0 then 1 else -1
			local off = side * (4 + (#out * 7) % 5)
			table.insert(out, {
				a[1] + dx * at / length - dz / length * off,
				a[2] + dz * at / length + dx / length * off,
				0.3 + 0.7 * near,
			})
			-- wider apart the further from the forest
			at += 6 + 22 * (1 - near)
		end
		left -= length
		if left <= 0 then
			break
		end
	end
	return out
end

return InfectedGround
