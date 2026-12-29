--!strict
-- sprint without a key: on a phone the stick pushed all the way for a moment is a sprint, until it is let back
local Sprint = {}

-- how far the stick counts as all the way, how far it may come back after that, and the seconds it takes
Sprint.FULL, Sprint.KEEP, Sprint.TAKE = 0.95, 0.8, 0.35

-- held: seconds it has been all the way. Returns the new one and whether that is a sprint
function Sprint.push(held: number, push: number, dt: number): (number, boolean)
	local on = held >= Sprint.TAKE
	if push < (if on then Sprint.KEEP else Sprint.FULL) then
		return 0, false
	end
	held = math.min(held + dt, Sprint.TAKE)
	return held, held >= Sprint.TAKE
end

return Sprint
