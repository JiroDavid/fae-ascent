--!strict
-- when a window that belongs to somebody or to a place closes by itself: the player walked off, was hit, fell, or the
-- other one is gone. client/Screens asks while such a window is open; the bag, the map and the like belong to nobody.
-- A window that hides the world closes on a blow, whoever it belongs to: nobody can defend himself behind it

local Leave = {}

export type State = {
	-- studs to who the window belongs to, nil when he or the player is not there any more
	far: number?,
	health: number,
	most: number,
	-- seconds without ground
	air: number,
}

Leave.FAR = 14
-- the bell of the ferry is heard from 18 studs, a window opened out there must not close at once
Leave.MORE = 4
-- a kerb or one hop on the spot is no fall
Leave.AIR = 0.7

-- a blow. Other armour changes the most and takes health with it, that is none
function Leave.hit(before: State, now: State): boolean
	return now.health < before.health - 0.5 and now.most == before.most
end

-- how far the player may go, from how far off the window was opened
function Leave.limit(opened: number?): number
	return math.max(Leave.FAR, (opened or 0) + Leave.MORE)
end

function Leave.why(before: State, now: State, limit: number): string?
	if not now.far or now.health <= 0 then
		return "gone"
	elseif now.far > limit then
		return "far"
	elseif Leave.hit(before, now) then
		return "hit"
	elseif now.air >= Leave.AIR then
		return "fall"
	end
	return nil
end

return Leave
