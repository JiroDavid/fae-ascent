--!strict
-- the dodge roll: how far it has come, when nothing can touch you, what it costs. The player's machine moves the body,
-- the server keeps its own State from when the request arrived and never believes a time or place from the client
local Dodge = {}

Dodge.LENGTH = 22 / 60
-- a roll backwards is a stud shorter
Dodge.DISTANCE, Dodge.BACK = 12, 11
-- nothing hits you between these two moments
Dodge.FROM, Dodge.TO = 0.04, 0.26
-- from here an attack or a jump may start
Dodge.EXIT = 0.3
-- from the start of one roll to the start of the next
Dodge.COOLDOWN = 0.6
-- three rolls in a row empty a full bar
Dodge.COST = 28
-- a press this long before a roll is possible is kept
Dodge.BUFFER = 0.2
-- how far a body may have come on the server before the roll stops protecting: uneven connections and falling included
local SLACK = 7

-- a roll of six stiff blocks is read by its one full turn and gets the time for it (roll in art/combat/r6/moves6.py).
-- Only for the machine that moves the body: the server's protection stays what it is, and a longer pause is no cheat
local QUICK = { LENGTH = Dodge.LENGTH, DISTANCE = Dodge.DISTANCE, EXIT = Dodge.EXIT, COOLDOWN = Dodge.COOLDOWN }
local READABLE = { LENGTH = 38 / 60, DISTANCE = 14, EXIT = 28 / 60, COOLDOWN = 0.8 }
function Dodge.readable(on: boolean)
	local from = if on then READABLE else QUICK
	Dodge.LENGTH, Dodge.DISTANCE = from.LENGTH, from.DISTANCE
	Dodge.EXIT, Dodge.COOLDOWN = from.EXIT, from.COOLDOWN
end

export type State = { at: number, due: number }

function Dodge.new(): State
	return { at = -math.huge, due = -math.huge }
end

-- studs along the way, the same curve the clips are drawn on (way in art/combat/movement.py), so the feet that come
-- down at the end stand still
function Dodge.travelled(t: number, clip: string?): number
	local x = math.clamp(t / Dodge.LENGTH, 0, 1)
	return (if clip == "roll_b" then Dodge.BACK else Dodge.DISTANCE) * (1 - (1 - x) ^ 2.1)
end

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
-- (radians, positive is left) so that it rolls along its own middle. No push is a hop back out of reach.
-- held: the camera keeps the body facing ahead, then it goes over a shoulder instead of turning far
function Dodge.pick(x: number, z: number, held: boolean?): (string, number)
	if x * x + z * z < 0.01 then
		return "roll_b", 0
	end
	local angle = math.atan2(-x, -z)
	if math.abs(angle) > math.rad(135) then
		return "roll_b", angle - math.sign(angle) * math.pi
	end
	if held and math.abs(angle) > math.rad(46) then
		local side = math.sign(angle)
		return if side > 0 then "roll_l" else "roll_r", angle - side * math.pi / 2
	end
	return "roll_f", angle
end

return Dodge
