-- the numbers and curves behind client/RedrootLife: how the Heart swells, when a sac twitches and how far it gapes.
-- Pure, so tests/redrootlife.spec.luau can walk through it without the engine
local Life = {}

-- nothing runs further than this from the camera
Life.REACH = 110
-- a sac opens for a player this near, and only shuts once he is this far again
Life.OPEN_AT = 16
Life.SHUT_AT = 22
Life.TWITCH_AT = 45
-- degrees a second
Life.OPEN_SPEED = 70
Life.SHUT_SPEED = 25
-- a torn web lets go past this share of the way open
Life.TEAR_AT = 0.45

Life.BEAT_PERIOD = 2.8
Life.SWELL = 0.035

Life.DRIPS = { High = 8, Medium = 4, Low = 0 }
Life.SPORES = { High = 5, Medium = 2.5, Low = 0 }

function Life.enabled(level: string): boolean
	return level ~= "Low"
end

local function bump(x: number, at: number, width: number): number
	local d = (x - at) / width
	return math.exp(-d * d)
end

-- 0..1: a slow heavy thump and a weaker second one, then rest
function Life.beat(t: number): number
	local x = (t % Life.BEAT_PERIOD) / Life.BEAT_PERIOD
	return math.min(1, bump(x, 0.16, 0.07) + 0.55 * bump(x, 0.42, 0.08))
end

function Life.swell(t: number): number
	return 1 + Life.SWELL * Life.beat(t)
end

-- degrees: still most of the time, then a short shudder. seed keeps neighbours out of step
function Life.twitch(t: number, seed: number): number
	local period = 3.5 + (seed * 0.618) % 2.5
	local x = (t + seed * 1.37) % period
	if x > 0.55 then
		return 0
	end
	return math.sin(x * 38) * 3.5 * math.sin(math.pi * x / 0.55)
end

function Life.wantsOpen(distance: number, isOpen: boolean): boolean
	if isOpen then
		return distance < Life.SHUT_AT
	end
	return distance < Life.OPEN_AT
end

-- degrees the flap stands at after dt seconds
function Life.step(now: number, open: boolean, degrees: number, dt: number): number
	if open then
		return math.min(degrees, now + Life.OPEN_SPEED * dt)
	end
	return math.max(0, now - Life.SHUT_SPEED * dt)
end

return Life
