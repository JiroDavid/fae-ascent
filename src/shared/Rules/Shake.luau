--!strict
-- how much the camera shakes. Every blow asks for a trauma from 0 to 1, the strongest one counts and it runs down in a
-- straight line; what is seen is its square, so small blows stay small. Smooth noise turns the view, never more than MAX
local Shake = {}

-- degrees, everything together
Shake.MAX = 3
-- trauma lost in a second
Shake.DECAY = 1.9
-- swings of the noise in a second
local SPEED = 17
-- up, left and clockwise; their length is 1, so all three together stay under MAX
local SHARE = { 0.6, 0.5, 0.62 }

export type State = { trauma: number, time: number }

function Shake.new(): State
	return { trauma = 0, time = 0 }
end

-- the kits and the older effects give their shake as 0.1 (a tap) to 1.8 (a meteor)
function Shake.trauma(kick: number): number
	return math.min(1, 0.7 * math.max(kick, 0) ^ 0.6)
end

function Shake.add(state: State, trauma: number)
	state.trauma = math.max(state.trauma, math.clamp(trauma, 0, 1))
end

function Shake.step(state: State, dt: number)
	state.trauma = math.max(0, state.trauma - dt * Shake.DECAY)
	state.time += dt
end

local function point(i: number, seed: number): number
	local x = math.sin(i * 127.1 + seed * 311.7) * 43758.5453
	return (x - math.floor(x)) * 2 - 1
end

-- from -1 to 1, without jumps
function Shake.noise(t: number, seed: number): number
	local i = math.floor(t)
	local x = t - i
	x = x * x * (3 - 2 * x)
	local a, b = point(i, seed), point(i + 1, seed)
	return a + (b - a) * x
end

-- degrees: up, left, clockwise
function Shake.angles(state: State): (number, number, number)
	local size = state.trauma * state.trauma * Shake.MAX
	if size <= 0 then
		return 0, 0, 0
	end
	local t = state.time * SPEED
	return Shake.noise(t, 1) * SHARE[1] * size, Shake.noise(t, 2) * SHARE[2] * size, Shake.noise(t, 3) * SHARE[3] * size
end

return Shake
