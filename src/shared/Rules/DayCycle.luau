--!strict
-- time of day comes from the server clock, so every player and every server agrees without any messages
local DayCycle = {}

DayCycle.DAY_SECONDS = 14 * 60
DayCycle.NIGHT_SECONDS = 10 * 60

export type Time = { clock: number, night: number }

function DayCycle.read(seconds: number): Time
	local length = DayCycle.DAY_SECONDS + DayCycle.NIGHT_SECONDS
	local t = seconds % length
	local clock = if t < DayCycle.DAY_SECONDS
		then 6 + t / DayCycle.DAY_SECONDS * 12
		else (18 + (t - DayCycle.DAY_SECONDS) / DayCycle.NIGHT_SECONDS * 12) % 24
	return { clock = clock, night = math.floor(seconds / length) }
end

function DayCycle.phase(clock: number): string
	if clock >= 5 and clock < 7 then
		return "dawn"
	elseif clock >= 7 and clock < 17 then
		return "day"
	elseif clock >= 17 and clock < 19 then
		return "dusk"
	end
	return "night"
end

-- true inside [from, to), also when the window wraps past midnight
function DayCycle.between(clock: number, from: number, to: number): boolean
	if from <= to then
		return clock >= from and clock < to
	end
	return clock >= from or clock < to
end

function DayCycle.nightness(clock: number): number
	local function ease(t: number): number
		t = math.clamp(t, 0, 1)
		return t * t * (3 - 2 * t)
	end
	if clock >= 12 then
		return ease((clock - 17) / 2)
	end
	return 1 - ease((clock - 5) / 2)
end

return DayCycle
