--!strict
-- where the eyes are in first person, without the engine. Lengths in studs, places in the space of the root or the torso
local EyeView = {}

-- the middle of the head of somebody who stands still, over the middle of the root
EyeView.REST = 1.586
-- the lens is a little over and in front of it, further in front the more he looks down, or he would only see his chest
EyeView.UP = 0.2
local FRONT, LEAN = 0.25, 0.35
-- the lens stays this far away from the torso and from what he wears on it
EyeView.MARGIN = 0.35

function EyeView.front(down: number): number
	return FRONT + LEAN * math.clamp(down, 0, 1)
end

-- how much of the way the head has moved the eyes go along. The bobbing of steps and swings is mostly left out, a
-- crouch or a fall to the ground is a place of its own. calm: nothing at all of what is not such a place
local SMALL, LITTLE, WHOLE = 0.3, 0.3, 1.3
function EyeView.share(moved: number, calm: boolean): number
	local x = math.clamp((moved - LITTLE) / (WHOLE - LITTLE), 0, 1)
	x = x * x * (3 - 2 * x)
	return if calm then x else SMALL + (1 - SMALL) * x
end

-- the way out of the torso: up through the neck and a little forward. The point and the half sizes are those of the torso
EyeView.OUT = { 0.86, -0.51 }
function EyeView.clear(x: number, y: number, z: number, hx: number, hy: number, hz: number): number
	local side = hx - math.abs(x)
	if side <= 0 or math.abs(y) >= hy or math.abs(z) >= hz then
		return 0
	end
	return math.min((hy - y) / EyeView.OUT[1], (z + hz) / -EyeView.OUT[2]) * math.min(1, side / 0.3)
end

-- a hood, a collar or a scarf fixed to the torso stands round the lens: x, y, z is its middle and top its upper edge in
-- the space of the torso, neck the height where that ends
function EyeView.collar(x: number, z: number, top: number, neck: number): boolean
	return top > neck + 0.3 and math.abs(x) < 0.75 and math.abs(z) < 1.2
end

return EyeView
