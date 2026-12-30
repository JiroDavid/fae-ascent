--!strict
-- which of the block body's clips a fall, a landing or a dash is shown with (art/combat/r6/races6/move_air.py)
local AirLook = {}

-- studs a second downwards. A plain jump comes back at 53, from 70 on Movement asks for land_heavy
AirLook.SOFT, AirLook.DEEP, AirLook.FAST = 40, 58, 88

function AirLook.land(velocity: number): string
	return if velocity > -AirLook.SOFT then "land_soft" elseif velocity > -AirLook.DEEP then "land" else "land_deep"
end

function AirLook.fall(velocity: number): string
	return if velocity > -AirLook.FAST then "fall" else "fall_fast"
end

-- turn: the way of the dash as the body sees it, in radians to its left
function AirLook.dash(turn: number): string
	local far = math.abs(turn)
	if far < math.pi / 4 then
		return "dash"
	elseif far > math.pi * 3 / 4 then
		return "dash_b"
	end
	return if turn > 0 then "dash_l" else "dash_r"
end

return AirLook
