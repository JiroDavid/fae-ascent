--!strict
-- the numbers of the ribbon a blade leaves, see client/BladeTrail: at which moments of the clip the blade is looked at
-- and how each piece of the ribbon grows old. No engine types.
local BladePath = {}

-- seconds of the clip between two looks at the blade: for your own, and for everybody else's
BladePath.STEP, BladePath.FAR_STEP = 1 / 120, 1 / 60
-- how long a piece lives, and how long its edge is white
BladePath.LIFE, BladePath.CORE = 0.15, 0.04
-- while a blow stands still the ribbon stands with it, almost
BladePath.HELD = 0.35

-- the moments after from up to and including to, evenly spread and never further apart than step
function BladePath.times(from: number, to: number, step: number): { number }
	local out = {}
	local count = math.ceil((to - from) / step - 1e-6)
	for i = 1, count do
		out[i] = from + (to - from) * i / count
	end
	return out
end

-- how far an edge is through its life; at is 0 at the guard and 1 at the tip, the guard is gone first
function BladePath.old(age: number, at: number): number
	return math.clamp(age / (BladePath.LIFE * (0.55 + 0.45 * at)), 0, 1)
end

-- transparency: stands for two or three frames, then thins out
function BladePath.see(age: number, at: number, clear: number): number
	local x = BladePath.old(age, at)
	local gone = math.clamp((x - 0.3) / 0.7, 0, 1)
	return clear + (1 - clear) * gone ^ 0.8
end

-- how white the edge is
function BladePath.hot(age: number): number
	return 1 - math.clamp(age / BladePath.CORE, 0, 1)
end

-- a blade that hardly moves draws nothing. speed is studs a second of the clip at the tip
function BladePath.moving(speed: number): number
	return math.clamp((speed - 22) / 30, 0, 1)
end

return BladePath
