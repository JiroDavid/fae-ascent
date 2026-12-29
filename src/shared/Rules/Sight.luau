--!strict
-- whether a blow can get from one body to another. Two lines are tried, middle to middle and head to head, so a low
-- wall, a step or uneven ground does not eat a hit, but a real wall or a floor in between does
local Sight = {}

-- how far above the middle of a body the second line runs
Sight.HEAD = 1.6

export type Point = { number }

-- blocked(from, to) is true when something solid stands on that line. lift is for a point on the ground, such as the
-- middle of a field: how far up the line starts
function Sight.clear(blocked: (Point, Point) -> boolean, from: Point, to: Point, lift: number?): boolean
	local up = lift or 0
	if not blocked({ from[1], from[2] + up, from[3] }, to) then
		return true
	end
	return not blocked({ from[1], from[2] + up + Sight.HEAD, from[3] }, { to[1], to[2] + Sight.HEAD, to[3] })
end

return Sight
