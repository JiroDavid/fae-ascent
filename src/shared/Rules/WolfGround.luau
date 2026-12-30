--!strict
-- the shape of the wolves' hollow (Data/WolfSite): how high the ground is to be at a place, from how high it was. No
-- engine types
local Site = require("../Data/WolfSite")

local WolfGround = {}

-- how far outside the floor, under 0 on it
function WolfGround.outside(x: number, z: number): number
	local den = Site.den
	return math.min(
		math.sqrt((x - Site.x) ^ 2 + (z - Site.z) ^ 2) - Site.r,
		math.sqrt((x - den.x) ^ 2 + (z - den.z) ^ 2) - den.r
	)
end

local function floor(z: number): number
	local den = Site.den
	local t = math.clamp((den.slope[1] - z) / (den.slope[1] - den.slope[2]), 0, 1)
	return Site.floor + (den.height - Site.floor) * t
end

-- how high the ledge stands at an angle: all of it on its flat, less along its ramp
local function ledge(angle: number): number
	for _, l in Site.ledges do
		local mid = (l.a0 + l.a1) / 2
		local a = (angle - mid + 180) % 360 - 180 + mid
		if a >= l.a0 and a <= l.a1 then
			return l.high
		end
		local edge = if l.foot < l.a0 then l.a0 else l.a1
		local t = (a - l.foot) / (edge - l.foot)
		if t > 0 and t < 1 then
			return l.high * t
		end
	end
	return 0
end

local function mix(a: number, b: number, t: number): number
	return a + (b - a) * math.clamp(t, 0, 1)
end

-- the new height, and whether this place is touched at all
function WolfGround.height(x: number, z: number, was: number): (number, boolean)
	local d = WolfGround.outside(x, z)
	local wall = Site.wall
	if d <= 0 then
		return floor(z), true
	elseif d >= wall.out then
		return was, false
	end
	local angle = math.deg(math.atan2(z - Site.z, x - Site.x))
	local off = math.abs((angle - Site.door.at + 180) % 360 - 180)
	-- the way in runs level out to the old ground, and its sides rise steeply to the wall
	local shut = math.clamp((off - Site.door.half) / 10, 0, 1)
	local open = mix(floor(z), was, (d - 8) / (wall.out - 8))
	-- 0 on the road, 1 well off it
	local clear = (Site.roadDistance(x, z) - 7) / 8
	if shut == 0 then
		return mix(was, open, clear), true
	end
	local step = ledge(angle)
	local bumps = 3 * math.sin(angle * 0.21) + 2 * math.sin(angle * 0.53 + x * 0.1)
	local crest = floor(z) + wall.height + bumps
	local top: number
	if d <= wall.ledge and step > 0 then
		top = floor(z) + step
	else
		local start = if step > 0 then wall.ledge else 0
		top = mix(floor(z) + step, crest, (d - start) / (wall.face - start))
	end
	-- the hill behind the den stays where it is higher
	if d > wall.ledge or (math.sin(math.rad(angle)) < -0.5 and d > 3) then
		top = math.max(top, was)
	end
	if d > wall.crest then
		top = mix(top, was, (d - wall.crest) / (wall.out - wall.crest))
	end
	return mix(was, mix(open, top, shut), clear), true
end

return WolfGround
