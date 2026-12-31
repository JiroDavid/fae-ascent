--!strict
-- how hard a blow of your own is felt when it touches somebody: how long the picture stands, how much the camera
-- shakes and how far it leans in. A miss gets none of it, which is what makes a hit feel like one.
local Impact = {}

export type Strength = "light" | "heavy" | "finisher"
export type Feel = { least: number, most: number, trauma: number, fov: number, punch: number, volume: number }

-- frames of hit stop at 60 a second: a light hit 4, a heavy one 8 to 10, the blow that closes a combo 8 to 12
Impact.FEEL = {
	light = { least = 4 / 60, most = 4 / 60, trauma = 0.5, fov = -1.2, punch = 0.9, volume = 0.5 },
	heavy = { least = 8 / 60, most = 10 / 60, trauma = 0.68, fov = -4, punch = 1.5, volume = 0.65 },
	finisher = { least = 8 / 60, most = 12 / 60, trauma = 0.85, fov = -6, punch = 2.2, volume = 0.8 },
} :: { [string]: Feel }

-- the jolt of the camera along the cut: JOLT x punch degrees, all there one frame after the blow and gone at the eighth
Impact.JOLT = 0.8
function Impact.jolt(age: number): number
	local f = age * 60
	if f <= 0 or f >= 8 then
		return 0
	elseif f <= 1 then
		return f
	end
	return ((8 - f) / 7) ^ 2
end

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

-- where a blow meets an upright body: on its skin, between the side it came from and the side the camera sees, about as
-- high as the blow was. The middle of the body is no use, a round enemy hides everything that is drawn in there.
-- Points are { x, y, z }, half is half its height
function Impact.touch(
	centre: { number },
	radius: number,
	half: number,
	from: { number },
	eye: { number }
): (number, number, number)
	local function toward(p: { number }): (number, number)
		local x, z = p[1] - centre[1], p[3] - centre[3]
		local far = math.sqrt(x * x + z * z)
		if far < 1e-3 then
			return 0, 0
		end
		return x / far, z / far
	end
	local ax, az = toward(from)
	local bx, bz = toward(eye)
	local x, z = ax + bx * 0.8, az + bz * 0.8
	local far = math.sqrt(x * x + z * z)
	if far < 1e-3 then
		x, z, far = ax, az, 1
	end
	local y = math.clamp(from[2] + 0.6, centre[2] - half * 0.5, centre[2] + half * 0.6)
	return centre[1] + x / far * radius, y, centre[3] + z / far * radius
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
