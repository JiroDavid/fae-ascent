--!strict
-- the stamina bar beside the body, without the engine
local BarView = {}

-- from the middle of the body to the bar, and how close it may come in a narrow picture: an arm ends at 2
local AWAY, LEAST = 2.6, 2.3

-- body: how far right of the middle of the picture he stands, half: from there to the edge, both at his distance
function BarView.side(body: number, half: number): number
	return math.clamp(half * 0.92 + body, LEAST, AWAY)
end

-- 0 green, 1 yellow, 2 red, and everything between
function BarView.tint(level: number): number
	if level >= 0.35 then
		return math.clamp((0.75 - level) / 0.3, 0, 1)
	end
	return 1 + math.clamp((0.35 - level) / 0.2, 0, 1)
end

-- how much of it is seen: at once when stamina goes, and softly away a moment after it is full
local HOLD, COME, GO = 0.35, 0.12, 0.45
function BarView.seen(shown: number, full: number, dt: number): number
	return if full < HOLD then math.min(1, shown + dt / COME) else math.max(0, shown - dt / GO)
end

return BarView
