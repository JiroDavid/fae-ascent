--!strict
-- the ferry's rules: which dock serves a place, what to tell a passenger, who may board, and the line it sails
local Map = require("../Data/MapLayout")

local Ferry = {}

-- seconds: pulling away, fading into the mist, and coming in again
Ferry.DEPART, Ferry.MIST, Ferry.ARRIVE = 5.5, 1.4, 5.5
-- the mist waits this long at most for the far shore to load
Ferry.LOAD = 8
-- and once more for the passenger to say that it is there
Ferry.HOLD = 6
-- what he says then, in the place of a dock
Ferry.ASHORE = "ashore"
-- how close to the ferry post a passenger has to stand, and how long after being hurt nobody may board
Ferry.REACH = 24
-- how far the prompts at the post and of the ferryman reach (NpcRigService.TALK), a little less for him
Ferry.ASK, Ferry.TALK = 18, 9
Ferry.CALM = 10

-- the open deck above the waterline, and where passengers stand on it: across, and back from the middle
Ferry.DECK = 2.8
Ferry.SEATS = { { 4, 3 }, { -4, 3 }, { 4, 7 }, { -4, 7 }, { 4, 11 }, { -4, 11 } }

-- the ferryman's desk stands this far behind the post, and he this far on from the desk
Ferry.STAND_BACK, Ferry.STAND_ON = 0.9, 3.7

export type Sea = "depart" | "arrive"

function Ferry.dock(id: unknown): Map.Dock?
	for _, dock in Map.docks do
		if dock.id == id then
			return dock
		end
	end
	return nil
end

-- the dock that serves a place. Every point has one, so there is always a way back
function Ferry.nearest(x: number, z: number): Map.Dock
	local best, closest = Map.docks[1], math.huge
	for _, dock in Map.docks do
		local d = (dock.x - x) ^ 2 + (dock.z - z) ^ 2
		if d < closest then
			best, closest = dock, d
		end
	end
	return best
end

-- where the ferryman stands, beside his desk and looking to the shore
function Ferry.ferryman(dock: Map.Dock): (number, number)
	local along = dock.stand + math.sign(dock.stand) * Ferry.STAND_ON
	local back = Ferry.STAND_BACK + 0.2
	return dock.post[1] + dock.out[2] * along + dock.out[1] * back,
		dock.post[2] - dock.out[1] * along + dock.out[2] * back
end

-- which of the two things to ask at a dock is meant, the post or the ferryman: the nearer one. The one that is on stays
-- until the other is clearly nearer, so standing between them does not flicker. The post reaches further than he does
local CLEARLY = 1
function Ferry.asked(toPost: number, toMan: number, now: string?): string
	if toMan > Ferry.TALK then
		return "post"
	end
	local lead = toMan - toPost
	if now and math.abs(lead) < CLEARLY then
		return now
	end
	return if lead >= 0 then "post" else "man"
end

-- the enemy levels around a dock, nil where nothing attacks
function Ferry.levels(dock: Map.Dock): (number?, number?)
	local low: number?, high: number? = nil, nil
	for _, area in Map.areas do
		if area.levels and Ferry.nearest(area.x, area.z) == dock then
			local a = tonumber(string.match(area.levels, "^%d+")) :: number
			local b = tonumber(string.match(area.levels, "%d+$")) :: number
			low, high = math.min(low or a, a), math.max(high or b, b)
		end
	end
	return low, high
end

-- what the menu says about a destination, and whether to say it as a warning
function Ferry.advice(dock: Map.Dock, level: number): (string, boolean)
	local low, high = Ferry.levels(dock)
	if not (low and high) then
		return "Safe. No enemies.", false
	elseif level < low then
		return `Enemies level {low}-{high}. You are level {level}, come back stronger or stay near the dock.`, true
	end
	return `Enemies level {low}-{high}.`, false
end

-- nil when the passenger may board, else the reason. Level never bars the way: nobody may be stranded
function Ferry.refusal(x: number, z: number, to: unknown, sailing: boolean, calmFor: number): string?
	local dock = Ferry.dock(to)
	if not dock or sailing then
		return "The ferry cannot go there."
	end
	local here = Ferry.nearest(x, z)
	if here == dock then
		return "You are already here."
	elseif not ((here.post[1] - x) ^ 2 + (here.post[2] - z) ^ 2 <= Ferry.REACH ^ 2) then
		return "Come closer to the ferry post."
	elseif calmFor < Ferry.CALM then
		return "Catch your breath first. The ferry waits."
	end
	return nil
end

-- where the ferry is, and which way its bow points, at t from 0 to 1. It leaves the berth slowly and curves out to
-- sea; arriving is the same line on the other side of the berth, slowing down
function Ferry.lane(dock: Map.Dock, sea: Sea, t: number): (number, number, number, number)
	t = math.clamp(t, 0, 1)
	local way = 1
	local s = t * t * (2 - t)
	if sea == "arrive" then
		way = -1
		local left = 1 - t
		s = left * left * (2 - left)
	end
	local u = 1 - s
	local along = 3 * u * u * s * 40 + 3 * u * s * s * 75 + s ^ 3 * 90
	local off = 3 * u * s * s * 40 + s ^ 3 * 120
	local dAlong = 3 * u * u * 40 + 6 * u * s * 35 + 3 * s * s * 15
	local dOff = 6 * u * s * 40 + 3 * s * s * 80
	local hx, hz, ox, oz = dock.heading[1], dock.heading[2], dock.out[1], dock.out[2]
	local vx, vz = hx * dAlong + ox * dOff * way, hz * dAlong + oz * dOff * way
	local length = math.sqrt(vx * vx + vz * vz)
	return dock.berth[1] + hx * along * way + ox * off,
		dock.berth[2] + hz * along * way + oz * off,
		vx / length,
		vz / length
end

return Ferry
