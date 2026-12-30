--!strict
-- the training of Features.TrainingMode: after the opening a new player learns the weapon of his race from one of his
-- own people, in his homeland. The order, the numbers and when a lesson is over. What is said and where it happens is in
-- Data/Trainings, the server runs it (Services/TrainingService), the client shows it (client/Training.client)
local Balance = require("./Balance")
local Opening = require("./Opening")

local Training = {}

export type Lesson = "combo" | "skill" | "defend" | "bout"

-- the first two on a partner who only stands there, the last two on one who strikes
Training.ORDER = { "combo", "skill", "defend", "bout" } :: { Lesson }
-- how often a thing is done until it counts
Training.NEED = { combo = 5, skill = 1, defend = 2, bout = 1 } :: { [Lesson]: number }
-- seconds: without progress until the trainer says it again, and the longest a lesson lasts. He goes on kindly then
Training.HINT = 20
Training.MOST = { combo = 50, skill = 50, defend = 65, bout = 75 } :: { [Lesson]: number }

-- set on the player while he is away, so that the rest of the screen stands aside
Training.ATTRIBUTE = "Training"
Training.REMOTE = "Training"
-- what the client may ask for
Training.SKIP, Training.ASHORE = "skip", "ashore"
Training.LIMIT, Training.WINDOW = 6, 2

-- seconds: the screen goes dark, the longest wait for the ground, two lines of a person, one more line, the tick
Training.FADE, Training.HOLD, Training.HELLO, Training.LINE, Training.REST = 0.6, 6, 9, 4.5, 1.6
-- streaming may take this long
Training.LOAD = 8
-- studs from the middle of the yard, and for how many seconds, until he has plainly walked away
Training.FAR, Training.GONE = 55, 4
-- a new body has to have been put where it belongs by the others (CampService) before it is moved again
Training.BODY, Training.SETTLE = 25, 1.5

-- the partner of the bout gives in at this share of his health, and one of a lesson gets up again under it. High
-- enough that no single blow of a beginner takes the rest: a partner who dies would pay like a road cutter
Training.YIELD = 0.4
Training.CONTACT = 0.45
Training.REACH = 12
-- a roll this long before a blow is what saved him from it
Training.ROLLED = 0.8

-- what every trainer gives at the end
Training.PRIZE, Training.PRIZES = "mint_salve", 2

-- only right after the opening, which an old save never sees
function Training.due(p: Opening.Profile): boolean
	return Opening.due(p)
end

-- health of a partner who lasts a beginner of this strength so many seconds until he gives in
function Training.health(level: number, attack: number, seconds: number): number
	return math.round(Balance.output(level, attack, Training.CONTACT) * seconds / (1 - Training.YIELD))
end

function Training.next(lesson: Lesson?): Lesson?
	return Training.ORDER[if lesson then (table.find(Training.ORDER, lesson) :: number) + 1 else 1]
end

-- how a lesson stands: learned, given up kindly, or still going on
function Training.stands(lesson: Lesson, done: number, since: number): "learned" | "late" | nil
	if done >= Training.NEED[lesson] then
		return "learned"
	end
	return if since >= Training.MOST[lesson] then "late" else nil
end

-- did he meet this blow: his guard was up, or he had just rolled
function Training.met(far: number, guarded: boolean, sinceRoll: number): boolean
	return (guarded and far <= Training.REACH) or (sinceRoll >= 0 and sinceRoll <= Training.ROLLED)
end

---------------------------------------------------------------- a clear place

-- the world is asked through functions, so the rule can be tested without one
export type World = {
	floor: (x: number, y: number, z: number) -> number?,
	wet: (x: number, y: number, z: number) -> boolean,
	-- how far a body gets from there in this direction, at most distance
	room: (x: number, y: number, z: number, dx: number, dz: number, distance: number) -> number,
	-- nothing low over his head
	open: (x: number, y: number, z: number) -> boolean,
	-- nothing stands between two people at these places
	sees: (from: Spot, to: Spot) -> boolean,
}
export type Spot = { x: number, y: number, z: number }

-- the half width of the yard, first a good one, then the least that will do
Training.WIDE = { 10, 7, 5 }
-- studs from the trainer to the middle of the yard. At the first one he sees all of him, the others are the next best
Training.NEAR = { 10, 11, 9 }
-- a trainer further from the yard than this is not with him: somebody who looks the same stands so far from it then
Training.LONELY, Training.BY = 18, 11
local RINGS = { 13, 16, 20, 26, 33, 41 }
local WAYS = 24
-- the floor of the yard may differ this much from its middle, and that from where the trainer stands
local EVEN, STEP = 1.3, 5

function Training.clear(world: World, x: number, y: number, z: number, wide: number): number?
	local floor = world.floor(x, y, z)
	if not floor or math.abs(floor - y) > STEP or world.wet(x, floor, z) or not world.open(x, floor, z) then
		return nil
	end
	for i = 0, 7 do
		local dx, dz = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)
		if world.room(x, floor, z, dx, dz, wide) < wide - 0.1 then
			return nil
		end
		for _, share in { 0.5, 1 } do
			local px, pz = x + dx * wide * share, z + dz * wide * share
			local under = world.floor(px, floor, pz)
			if not under or math.abs(under - floor) > EVEN or world.wet(px, under, pz) then
				return nil
			end
		end
	end
	return floor
end

-- look: which way somebody faces who stands there, the yard is rather before him than behind him
export type Point = { at: Spot, on: boolean, look: { x: number, z: number }? }

local function round(world: World, point: Point, ring: number, wide: number, sees: boolean): Spot?
	local at, look = point.at, point.look
	local ahead = if look then math.atan2(look.z, look.x) else 0
	for i = 0, WAYS - 1 do
		-- from straight ahead of him to both sides in turn
		local angle = ahead + (if i % 2 == 0 then 1 else -1) * math.ceil(i / 2) / WAYS * 2 * math.pi
		local x, z = at.x + math.cos(angle) * ring, at.z + math.sin(angle) * ring
		local y = Training.clear(world, x, at.y, z, wide)
		if y and (not sees or world.sees({ x = x, y = y, z = z }, at)) then
			return { x = x, y = y, z = z }
		end
	end
	return nil
end

-- right before the trainer, where nothing hides him. Else the clear place nearest to the first of these points, else to
-- the next one. on: the point itself will do too, which it does not where somebody stands on it
function Training.spot(world: World, points: { Point }): Spot?
	for _, point in points do
		if not point.on then
			for _, wide in Training.WIDE do
				for _, ring in Training.NEAR do
					local found = round(world, point, ring, wide, true)
					if found then
						return found
					end
				end
			end
		end
		for _, wide in Training.WIDE do
			local at = point.at
			local y = if point.on then Training.clear(world, at.x, at.y, at.z, wide) else nil
			if y then
				return { x = at.x, y = y, z = at.z }
			end
			for _, ring in RINGS do
				local found = round(world, point, ring, wide, false)
				if found then
					return found
				end
			end
		end
	end
	return nil
end

-- where that one stands, rather on this side of the yard
function Training.stand(world: World, yard: Spot, toward: { x: number, z: number }): Spot?
	return round(world, { at = yard, on = true, look = toward }, Training.BY, 2, true)
end

return Training
