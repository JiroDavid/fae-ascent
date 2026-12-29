--!strict
-- who has the buttons of a gamepad that a fight and the prompts in the world both want: the fight while there is one,
-- the prompt otherwise

local PadTurns = {}

-- studs. One that is after somebody counts from further off. It ends a bit later than it began, so that prompts do not
-- blink at the edge
PadTurns.NEAR, PadTurns.HUNTED, PadTurns.EDGE = 30, 60, 6
-- seconds after the last blow, given or taken
PadTurns.CALM = 3

export type Seen = { far: number, hunting: boolean }

-- ago: seconds since the last blow
function PadTurns.fight(was: boolean, foes: { Seen }, ago: number): boolean
	if ago < PadTurns.CALM then
		return true
	end
	local more = if was then PadTurns.EDGE else 0
	for _, foe in foes do
		if foe.far <= (if foe.hunting then PadTurns.HUNTED else PadTurns.NEAR) + more then
			return true
		end
	end
	return false
end

-- may the prompts of the world be seen. Without a pad they have keys of their own
function PadTurns.prompts(pad: boolean, fight: boolean, window: boolean): boolean
	return not (pad and (fight or window))
end

return PadTurns
