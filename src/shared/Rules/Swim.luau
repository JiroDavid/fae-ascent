--!strict
-- how a swimming body lies in the water. depth: studs the middle of the root is under the surface
local Swim = {}

-- from here on he swims under water, and from here on on it again
Swim.DEEP, Swim.SHALLOW = 3.2, 2.2
-- slower than this he goes nowhere
Swim.SLOW = 3
-- how far the body is lifted or sunk to lie right in the surface
local LEAST, MOST = -0.8, 1.6

-- nothing for depth: there is no surface near him
function Swim.under(depth: number?, was: boolean): boolean
	return depth == nil or depth > (if was then Swim.SHALLOW else Swim.DEEP)
end

-- the turn from straight ahead into the way he goes, seen by the root: to the left, and up. share: how much of up and down
function Swim.heading(x: number, y: number, z: number, share: number): (number, number)
	local flat = math.sqrt(x * x + z * z)
	local yaw = if flat > 1 then math.atan2(-x, -z) else 0
	return yaw, math.atan2(y, math.max(flat, 0.01)) * share
end

-- one angle after another the short way round
function Swim.follow(from: number, to: number, rate: number, dt: number): number
	local off = (to - from + math.pi) % (2 * math.pi) - math.pi
	return from + off * (1 - math.exp(-rate * dt))
end

-- how much higher than its root the body is drawn. sunk: how far under the surface its middle belongs
function Swim.lift(depth: number, sunk: number): number
	return math.clamp(depth - sunk, LEAST, MOST)
end

-- how big a splash is after falling at this speed
function Swim.splash(fall: number): number
	return math.clamp(fall / 60, 0.25, 1)
end

return Swim
