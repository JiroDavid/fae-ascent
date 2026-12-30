--!strict
-- how fights stay readable at night: a little more moonlight in the hunting fields of Elderwood, a faint moonlit rim
-- on whoever fights, and lit eyes on enemies. The city and everything outside of the fields keep their look
local Map = require("../Data/MapLayout")

local NightSight = {}

local function smooth(t: number): number
	t = math.clamp(t, 0, 1)
	return t * t * (3 - 2 * t)
end

local fields: { { area: Map.Area, lifted: boolean } } = {}
do
	local elder: Map.Area = Map.homelands[1]
	for _, land in Map.homelands do
		if land.name == "Elderwood" then
			elder = land
		end
	end
	local known: { [string]: boolean } = {}
	for _, name in Map.hunts do
		if not known[name] then
			known[name] = true
			local area = Map.areas[name]
			-- the meadow lies in the evening light of the city, which is bright enough
			local lifted = (area.x - elder.x) ^ 2 + (area.z - elder.z) ^ 2 < elder.r ^ 2
			table.insert(fields, { area = area, lifted = lifted })
		end
	end
end

-- studs past the edge of a field over which it fades out, long enough that nobody sees it change while running
NightSight.EDGE = 90

local function share(x: number, z: number, all: boolean): number
	local best = 0
	for _, field in fields do
		if all or field.lifted then
			local a = field.area
			local past = math.sqrt((x - a.x) ^ 2 + (z - a.z) ^ 2) - a.r
			best = math.max(best, smooth(1 - past / NightSight.EDGE))
		end
	end
	return best
end

-- 0 to 1: how much of the extra moonlight there is at a point, and how much it is a place to fight at all
function NightSight.lift(x: number, z: number): number
	return share(x, z, false)
end
function NightSight.field(x: number, z: number): number
	return share(x, z, true)
end

-- the extra light at full night in the middle of a field. Under the crowns only the ambient light reaches the ground, so
-- that takes most of it; the bloom threshold goes up with the exposure, so nothing glows wider than it did
NightSight.LIGHT = {
	ambient = 1.12,
	outdoor = 1.05,
	exposure = 0.14,
	threshold = 0.13,
	-- what the light is tinted with and how much
	color = { 104, 136, 200 },
	tint = 0.55,
}

export type Rim = { fill: number, line: number }
-- how strong the moonlight on a body is (0 none, 1 solid). An enemy that winds up stands out more
local RIMS: { [string]: Rim } = {
	enemy = { fill = 0.13, line = 0.42 },
	windup = { fill = 0.2, line = 0.8 },
	player = { fill = 0.1, line = 0.22 },
}
-- the places (LookZones.PLACES) where a fight is dark red on dark red even by day, and the rim that helps there
NightSight.GLOOM = { Redroot = true, Warden = true }
local DIM: { [string]: Rim } = {
	enemy = { fill = 0.12, line = 0.38 },
	windup = { fill = 0.18, line = 0.7 },
	player = { fill = 0.07, line = 0.22 },
}
-- the colour of it: cool, against the red
NightSight.COOL = { 172, 204, 232 }
-- studs round your own body in which a fight counts and is lit, and seconds it stays lit after it
NightSight.NEAR, NightSight.AFTER = 40, 3

-- gloom: 0 to 1, how much of the help of such a place there is
function NightSight.rim(who: string, night: number, gloom: number?): (number, number)
	local rim, dim, g = RIMS[who], DIM[who], gloom or 0
	return math.max(rim.fill * night, dim.fill * g), math.max(rim.line * night, dim.line * g)
end

-- how much of the eyes shows, and how much bigger they are
function NightSight.eyes(night: number, windup: boolean): (number, number)
	return night * (if windup then 1 else 0.75), if windup then 1.35 else 1
end

-- seconds a change of the rim runs behind
NightSight.EASE = 0.09

return NightSight
