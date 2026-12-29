--!strict
-- hears when a foot is set down, from nothing but how high it is above the lowest it has been lately. So it fits every
-- walk, every weapon and whatever pose is played, without any marks
local Steps = {}

-- studs a foot has to come up before the next step counts, how near the ground it is down, and how fast the
-- remembered ground follows somebody who stands up from a crouch
local LIFT, DOWN, FOLLOW = 0.2, 0.07, 0.35

export type Foot = { low: number, up: boolean }

function Steps.new(): Foot
	return { low = math.huge, up = false }
end

-- height: of the foot, seen from the root of the body
function Steps.feel(foot: Foot, height: number, dt: number): boolean
	foot.low = math.min(foot.low + FOLLOW * dt, height)
	if height > foot.low + LIFT then
		foot.up = true
	elseif foot.up and height < foot.low + DOWN then
		foot.up = false
		return true
	end
	return false
end

return Steps
