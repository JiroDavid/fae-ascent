--!strict
-- weather comes from the server clock like the time of day, so everyone sees the same sky without any messages.
-- Only the extremes: clear sun, or a downpour with thunder, or a bright spring with drifting petals. Never a grey, flat overcast.
local Weather = {}

Weather.SLOT_SECONDS = 420
local FADE = 35
local BOLT_WINDOW = 19

export type Sky = { rain: number, spring: number }

local function hash(n: number, salt: number): number
	local x = math.sin(n * 127.1 + salt * 311.7) * 43758.5453
	return x - math.floor(x)
end

local function kindOf(slot: number): string
	local roll = hash(slot, 1)
	local kind = if roll < 0.5 then "sunny" elseif roll < 0.78 then "rain" else "spring"
	-- two downpours in a row would feel gloomy
	if kind == "rain" and slot > 0 and kindOf(slot - 1) == "rain" then
		return "sunny"
	end
	return kind
end
Weather.kindOf = kindOf

local function ease(t: number): number
	t = math.clamp(t, 0, 1)
	return t * t * (3 - 2 * t)
end

-- how much rain and how much spring there is, each 0 to 1
function Weather.read(seconds: number): Sky
	local slot = math.floor(seconds / Weather.SLOT_SECONDS)
	local inside = seconds - slot * Weather.SLOT_SECONDS
	local fade = ease(inside / FADE) * ease((Weather.SLOT_SECONDS - inside) / FADE)
	local kind = kindOf(slot)
	return { rain = if kind == "rain" then fade else 0, spring = if kind == "spring" then fade else 0 }
end

-- the sky to show; a tester can pin "rain", "spring" or "sunny" from a workspace attribute
function Weather.sky(seconds: number, pinned: any): Sky
	if pinned == "rain" then
		return { rain = 1, spring = 0 }
	elseif pinned == "spring" then
		return { rain = 0, spring = 1 }
	elseif pinned == "sunny" then
		return { rain = 0, spring = 0 }
	end
	return Weather.read(seconds)
end

-- 0 to 1: a bolt flashes, flickers once and fades. Bolts only come in the thick of a downpour.
function Weather.flash(seconds: number, rain: number): number
	if rain < 0.6 then
		return 0
	end
	local bin = math.floor(seconds / BOLT_WINDOW)
	local best = 0
	for _, b in { bin - 1, bin } do
		if hash(b, 2) > 0.3 then
			local since = seconds - (b * BOLT_WINDOW + hash(b, 3) * (BOLT_WINDOW - 3))
			local level = 0
			if since >= 0 and since < 0.08 then
				level = 1
			elseif since >= 0.08 and since < 0.16 then
				level = 0.15
			elseif since >= 0.16 and since < 0.26 then
				level = 0.8
			elseif since >= 0.26 and since < 0.9 then
				level = 0.8 * (1 - (since - 0.26) / 0.64)
			end
			best = math.max(best, level)
		end
	end
	return best
end

return Weather
