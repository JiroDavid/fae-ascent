--!strict
-- is something within reach, seen from a body the server knows the place of
local Near = {}

-- a prompt opens on the player's own machine; the server sees him this much further back or ahead
Near.SLACK = 4

-- a place that is no number is never near
function Near.fits(x: number, y: number, z: number, far: number): boolean
	return x * x + y * y + z * z <= far * far
end

return Near
