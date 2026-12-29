--!strict
-- the dodge roll: how far it has come, when nothing can touch you, what it costs. The player's machine moves the body,
-- the server keeps its own State from when the request arrived and never believes a time or place from the client
local Dodge = {}

Dodge.LENGTH = 0.36
Dodge.DISTANCE = 12
-- nothing hits you between these two moments
Dodge.FROM, Dodge.TO = 0.04, 0.26
-- from here an attack or a jump may start
Dodge.EXIT = 0.3
-- from the start of one roll to the start of the next
Dodge.COOLDOWN = 0.6
Dodge.COST = 18
-- a press this long before a roll is possible is kept
Dodge.BUFFER = 0.2
-- how far a body may have come on the server before the roll stops protecting: uneven connections and falling included
local SLACK = 7

export type State = { at: number, due: number }

function Dodge.new(): State
	return { at = -math.huge, due = -math.huge }
end

-- studs along the way: three times as fast at the start as at the end, where it runs on into a sprint
function Dodge.travelled(t: number): number
	local x = math.clamp(t / Dodge.LENGTH, 0, 1)
	return Dodge.DISTANCE * (0.5 * (1 - (1 - x) ^ 2) + 0.5 * x)
end

-- studs a second the body still has when the roll ends
Dodge.OUT = Dodge.DISTANCE / Dodge.LENGTH * 0.5

function Dodge.ready(state: State, now: number, grace: number?): boolean
	return state.due - now <= (grace or 0)
end

-- a request that comes a little early counts from when it was due, so being early never adds up
function Dodge.begin(state: State, now: number, grace: number?): boolean
	if not Dodge.ready(state, now, grace) then
		return false
	end
	state.at = math.max(now, state.due)
	state.due = state.at + Dodge.COOLDOWN
	return true
end

-- an attack ends the protection, not the cooldown
function Dodge.cancel(state: State)
	state.at = -math.huge
end

-- moved is how far the body has come since the roll began, as the server saw it
function Dodge.protects(state: State, now: number, moved: number?): boolean
	local t = now - state.at
	if t < Dodge.FROM or t > Dodge.TO then
		return false
	end
	return (moved or 0) <= Dodge.DISTANCE + SLACK
end

-- which clip goes with a push of the stick, x and z as seen by the body (-z is ahead), and how far the body turns
-- (radians, positive is left) so that it rolls along its own middle. No push is a hop back out of reach
function Dodge.pick(x: number, z: number): (string, number)
	if x * x + z * z < 0.01 then
		return "roll_b", 0
	end
	local angle = math.atan2(-x, -z)
	if math.abs(angle) > math.rad(135) then
		return "roll_b", angle - math.sign(angle) * math.pi
	end
	return "roll_f", angle
end

return Dodge
