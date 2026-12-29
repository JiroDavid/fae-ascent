--!strict
-- being hurt: from which side it came and how the marks on the screen run off
local Flinch = {}

Flinch.LENGTH = 0.25
-- a roll may start again
Flinch.FREE = 0.3
-- the wash along the edges: full after this, gone after that
Flinch.PEAK, Flinch.GONE = 0.05, 0.5
-- the lost piece of health waits, then runs out
Flinch.WAIT, Flinch.DRAIN = 0.2, 0.6

export type Side = "front" | "back" | "left" | "right"

-- where the blow came from, seen from the body: x to the right, -z ahead
function Flinch.side(x: number, z: number): Side
	if math.abs(x) > math.abs(z) then
		return if x > 0 then "right" else "left"
	end
	return if z > 0 then "back" else "front"
end

-- 0 to 1 and back
function Flinch.wash(t: number): number
	if t < 0 or t >= Flinch.GONE then
		return 0
	elseif t < Flinch.PEAK then
		return t / Flinch.PEAK
	end
	return (1 - (t - Flinch.PEAK) / (Flinch.GONE - Flinch.PEAK)) ^ 1.6
end

-- how much of the lost piece is still there
function Flinch.chunk(t: number): number
	return 1 - math.clamp((t - Flinch.WAIT) / Flinch.DRAIN, 0, 1) ^ 1.5
end

-- there in two frames, then it eases out, with no way back past the middle
function Flinch.lean(t: number): number
	if t < 0 or t >= Flinch.LENGTH then
		return 0
	end
	local x = math.max(0, (t - 0.035) / (Flinch.LENGTH - 0.035))
	return math.min(1, t / 0.035) * (1 - x * x * (3 - 2 * x))
end

-- how strong it shows, from the share of the whole health that is gone
function Flinch.strength(share: number): number
	return math.clamp(0.35 + share * 2.2, 0.35, 1)
end

return Flinch
