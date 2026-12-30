--!strict
-- the numbers of climbing a ladder: which moment of the clip fits a height, where the hands rest, and the way over the edge.
-- The clips are drawn with the same numbers in art/combat/r6/races6/move_water.py
local Climb = {}

-- studs between two rungs, and how high over the middle of the root the upper hand takes hold of one
Climb.RUNG, Climb.REACH = 1.4, 1.7
-- a cycle of the clip: each hand goes up two rungs, twice what is between the two hands
Climb.CYCLE = 4
-- studs from the middle of the ladder to the middle of the body
Climb.HOLD = 1.3
-- studs a second, and with the sprint key
Climb.SPEED, Climb.FAST = 20, 30
-- the clip of the edge begins with the hands on it: the root is this far under the floor up there, and ends ahead by this
Climb.UNDER, Climb.AHEAD, Climb.OVER = 1.4, 3.2, 26 / 60

-- where in its cycle the clip is at this height, 0 to 1. first: the height of any rung
function Climb.phase(y: number, first: number, rung: number): number
	return (y + Climb.REACH - first) / (rung * Climb.CYCLE) % 1
end

-- the closest height at which both hands and both feet are on rungs
function Climb.rest(y: number, first: number, rung: number): number
	return math.round((y + Climb.REACH - first) / rung) * rung + first - Climb.REACH
end

-- who rests at this phase has the right hand up, or the left one: whichever is there already
function Climb.right(phase: number): boolean
	local quarter = math.round(phase * 4) % 4
	return quarter == 0 or quarter == 3
end

-- over the edge: how much of the way up and of the way ahead is done
function Climb.over(share: number): (number, number)
	local u = math.clamp(share, 0, 1)
	local on = math.clamp((u - 0.3) / 0.7, 0, 1)
	return math.sin(math.pi / 2 * math.min(1, u / 0.85)), on * on * (3 - 2 * on)
end

export type Latch = { x: number, y: number, way: number }
-- up (1), down (-1) or nothing (0). x and y are the stick as the camera sees it, y ahead. The push that took hold of the
-- ladder goes on meaning what it meant until the stick is let go or turned, wherever the camera looks
function Climb.way(x: number, y: number, latch: Latch?): (number, Latch?)
	local size = math.sqrt(x * x + y * y)
	if size < 0.1 then
		return 0, nil
	end
	x, y = x / size, y / size
	if latch and x * latch.x + y * latch.y > 0.85 then
		return latch.way, latch
	end
	return if y > 0.35 then 1 elseif y < -0.35 then -1 else 0, nil
end

return Climb
