--!strict
-- how hard a blow of your own is felt when it touches somebody: how long the picture stands, how much the camera
-- shakes and how far it leans in. A miss gets none of it, which is what makes a hit feel like one.
local Impact = {}

export type Strength = "light" | "heavy" | "finisher"
export type Feel = { least: number, most: number, trauma: number, fov: number, volume: number }

-- frames of hit stop at 60 a second: 2 to 4, 6 to 10, at most 12
Impact.FEEL = {
	light = { least = 2 / 60, most = 4 / 60, trauma = 0.42, fov = 0, volume = 0.5 },
	heavy = { least = 6 / 60, most = 10 / 60, trauma = 0.62, fov = -3, volume = 0.65 },
	finisher = { least = 9 / 60, most = 12 / 60, trauma = 0.8, fov = -5, volume = 0.8 },
} :: { [string]: Feel }

-- what is left of the shake and the jolt of a kit when its blow meets only air
Impact.MISS = 0.35
-- a second of play never stands still for longer than this
Impact.BUDGET = 0.25

-- only the last blow of a move with several is a big one, the others are the way there
function Impact.strength(react: string?, finisher: boolean?, index: number, count: number): Strength
	if index < count then
		return "light"
	elseif finisher then
		return "finisher"
	end
	return if react == nil or react == "light" then "light" else "heavy"
end

-- given is what the kit asked for
function Impact.stop(strength: Strength, given: number?): number
	local feel = Impact.FEEL[strength]
	return math.clamp(given or (feel.least + feel.most) / 2, feel.least, feel.most)
end

export type Spent = { { at: number, time: number } }

-- as much of a stop as the last second still allows
function Impact.allow(spent: Spent, now: number, want: number): number
	local used = 0
	for i = #spent, 1, -1 do
		if now - spent[i].at >= 1 then
			table.remove(spent, i)
		else
			used += spent[i].time
		end
	end
	local time = math.clamp(Impact.BUDGET - used, 0, want)
	if time > 0 then
		table.insert(spent, { at = now, time = time })
	end
	return time
end

return Impact
