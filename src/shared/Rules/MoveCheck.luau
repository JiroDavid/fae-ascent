--!strict
-- can a player have come this far? He has a small purse of studs that fills as fast as he can run and pays for every
-- step. On top of it, each for its own reason and only for a moment:
--   stall   a connection that stood still catches up: as much as he could have run in that time
--   grants  what the server knows of and moves him further than running: a dash, a hop, a skill, a blow
-- Upwards he has a height he can get to from the ground. It comes back while he stands or falls and not in the air, and
-- grants add only a little to it until he stands again, so nobody flies.
-- All of them begin empty. When he is overdrawn for a moment longer than an unsteady connection explains, he goes back
-- to where he was before it began, not to the edge of what would have been possible.
--
-- the server sees a jump as a quick slide, because the engine glides a body from one packet to the next. After the
-- server has moved somebody, packets from the old place still arrive: until they have run out only the new place and
-- what can be reached from it count.
-- No engine types; Services/MoveGuard feeds it and moves the body back when it says so
-- studs: what is left of all
export type Grant = { all: number, studs: number, at: number, til: number, why: string }
type Place = { t: number, x: number, y: number, z: number }
export type State = {
	-- where he belongs, nil until the first look
	x: number?,
	y: number,
	z: number,
	at: number,
	-- studs along the ground and upwards he may still go. Below nothing he owes them
	flat: number,
	up: number,
	stall: number,
	stallAt: number,
	grants: { Grant },
	-- what he may still spend of grants. It fills slowly, so asking for them all the time gives nothing
	budget: number,
	-- since when he owes, nil while he does not
	since: number?,
	-- the server put him here then, and until when packets from before count for nothing
	home: Place?,
	homeTil: number,
	-- all that was granted since then, and the fastest he could go
	homeExtra: number,
	homeRate: number,
	-- how far up he could go from there
	homeUp: number,
	-- the last place he stood on, what grants may still lift him until he stands again, and until when a hop counts as
	-- ground: the server has seen the perch it goes to, but may miss the moment on it
	floor: Place,
	lift: number,
	hopTil: number,
	-- flips and wall runs that are still believed before he stands again
	flips: number,
	walls: number,
	-- the last place that needed nothing but the purse, and the ones of the last seconds
	good: Place,
	trail: { Place },
	-- the glide or the wall run his machine told of, and when each move may be told of again
	hold: string?,
	due: { [string]: number },
	corrected: number,
	-- the last correction in words
	why: string?,
}

local MoveCheck = {}

-- Movement.client: running, gliding, along a wall
MoveCheck.RUN, MoveCheck.GLIDE, MoveCheck.WALL = 36, 52, 40
-- everything may be this much faster than it should be
MoveCheck.MORE = 1.05
-- what fits the purse, and what is always left in it before anything else pays
MoveCheck.PURSE = 18
local KEEP = MoveCheck.PURSE / 2
-- up: stairs at a run or a tower of hops, and in one go a jump, a second one and a kick off a wall
MoveCheck.CLIMB, MoveCheck.RISE = 40, 34
-- what grants add to that before he stands again
MoveCheck.LIFT = 40
-- seconds a hop counts as ground, and wall runs in one go that give the flip back
local HOP, WALLS = 0.6, 8
-- a connection may stand still this long, and has this long to catch up
MoveCheck.LAG = 1.5
local CATCH = 0.6
-- the looks at both ends of it saw only half of the standing
local SPARE = 1.2
-- all grants at once, and how many studs of them come back a second
MoveCheck.EXTRA, MoveCheck.REFILL = 120, 30
-- what somebody new has of it: a dash and a skill
local FIRST = 60
-- he may owe this long: the message about a dash comes behind the body that dashes
local PATIENCE = 0.25
-- seconds between two looks, a body that trembles must not pay for it
local LOOK = 0.1
-- he goes back to where he was this long before he owed anything
local BEFORE = 1
-- seconds for the news of a correction, on top of the way there and back
MoveCheck.DEAF = 0.6

-- moves his own machine tells of: studs further than running in that time, and seconds until the next one
MoveCheck.MOVES = {
	dash = { 18, 1.2 },
	hop = { 16, 0.4 },
	flip = { 8, 0.3 },
	push_off = { 8, 0.3 },
	mantle = { 6, 0.3 },
	wall_up = { 6, 0.8 },
	vault_l = { 6, 0.3 },
	vault_r = { 6, 0.3 },
} :: { [string]: { number } }
-- a message may come this much early
local JITTER = 0.15
local GRANTED = 1.5

function MoveCheck.new(): State
	return {
		x = nil,
		y = 0,
		z = 0,
		at = 0,
		flat = 0,
		up = 0,
		stall = 0,
		stallAt = -math.huge,
		grants = {},
		budget = FIRST,
		since = nil,
		home = nil,
		homeTil = 0,
		homeExtra = 0,
		homeRate = 0,
		homeUp = 0,
		floor = { t = 0, x = 0, y = 0, z = 0 },
		lift = 0,
		hopTil = 0,
		flips = 1,
		walls = WALLS,
		good = { t = 0, x = 0, y = 0, z = 0 },
		trail = {},
		hold = nil,
		due = {},
		corrected = 0,
		why = nil,
	}
end

-- studs a second. boost: 1 + everything that makes him faster
function MoveCheck.rate(boost: number, grounded: boolean, hold: string?): number
	local run = MoveCheck.RUN * math.max(boost, 1)
	if hold == "glide" and not grounded then
		run = math.max(run, MoveCheck.GLIDE)
	elseif hold == "wall" and not grounded then
		-- the pull towards the wall comes on top
		run = math.max(math.sqrt(run * run + 256), MoveCheck.WALL)
	end
	return run * MoveCheck.MORE
end

local function settle(s: State, x: number, y: number, z: number, now: number)
	s.x, s.y, s.z, s.at = x, y, z, now
	s.flat, s.up, s.stall, s.since = MoveCheck.PURSE, MoveCheck.RISE, 0, nil
	s.good = { t = now, x = x, y = y, z = z }
	s.trail = { s.good }
	s.floor, s.lift = s.good, MoveCheck.LIFT
end

function MoveCheck.reset(s: State)
	s.x, s.home, s.since, s.hold = nil, nil, nil, nil
	table.clear(s.grants)
end

-- the server has put him here. For wait seconds places from before are still on their way and count for nothing
function MoveCheck.rebase(s: State, x: number, y: number, z: number, now: number, wait: number)
	settle(s, x, y, z, now)
	table.clear(s.grants)
	s.home = if wait > 0 then { t = now, x = x, y = y, z = z } else nil
	s.homeTil, s.homeExtra, s.homeRate, s.homeUp = now + wait, 0, 0, MoveCheck.RISE
end

-- the server lets him go further for a moment
function MoveCheck.grant(s: State, studs: number, seconds: number, now: number, why: string?)
	table.insert(s.grants, { all = studs, studs = studs, at = now, til = now + seconds, why = why or "?" })
	s.homeExtra = math.min(s.homeExtra + studs, MoveCheck.EXTRA)
	-- a list that somebody floods stays short, the oldest go
	if #s.grants > 24 then
		table.remove(s.grants, 1)
	end
end

-- his machine tells of a move (Rules/MoveWire)
function MoveCheck.move(s: State, name: string, now: number)
	local one = MoveCheck.MOVES[name]
	if name == "flip" then
		-- a second jump comes once before he stands again, and once more after every wall
		if s.flips <= 0 then
			one = nil
		end
		s.flips = math.max(s.flips - 1, 0)
	elseif name == "wall" and s.walls > 0 then
		s.walls -= 1
		s.flips = 2
	end
	if one then
		local due = s.due[name] or -math.huge
		if due - now <= JITTER then
			-- after a connection stood still the messages of all that time come at once, so they count from when they
			-- could have been sent
			local sent = if now - s.stallAt < CATCH then now - MoveCheck.LAG else now
			s.due[name] = math.max(sent, due) + one[2]
			MoveCheck.grant(s, one[1], GRANTED, now, name)
			if name == "hop" then
				s.hopTil = now + HOP
			end
		end
	end
	-- a hold lasts until his machine says something else
	s.hold = if name == "glide" or name == "wall" then name else nil
end

local function left(s: State, now: number): number
	local sum = 0
	for i = #s.grants, 1, -1 do
		if s.grants[i].til < now then
			table.remove(s.grants, i)
		else
			sum += s.grants[i].studs
		end
	end
	return math.min(sum, MoveCheck.EXTRA, s.budget)
end

-- takes studs out of the grants, the one that ends first pays first
local function spend(s: State, studs: number)
	s.budget -= studs
	while studs > 1e-6 do
		local first: Grant? = nil
		for _, grant in s.grants do
			if grant.studs > 0 and (not first or grant.til < first.til) then
				first = grant
			end
		end
		if not first then
			return
		end
		local part = math.min(first.studs, studs)
		first.studs -= part
		studs -= part
	end
end

local function at3(x: number, y: number, z: number): string
	return string.format("(%.1f, %.1f, %.1f)", x, y, z)
end

local function distance(a: Place, x: number, y: number, z: number): number
	return math.sqrt((a.x - x) ^ 2 + (a.y - y) ^ 2 + (a.z - z) ^ 2)
end

-- puts him back. x, y, z is where he was seen
local function correct(
	s: State,
	to: Place,
	x: number,
	y: number,
	z: number,
	now: number,
	rate: number,
	ping: number,
	why: string
)
	local recent = to
	for _, place in s.trail do
		if place.t <= now - 0.5 and place.t >= recent.t then
			recent = place
		end
	end
	local had = {}
	for _, grant in s.grants do
		table.insert(
			had,
			string.format("%s %.0f (%.0f left) %.1f s ago", grant.why, grant.all, grant.studs, now - grant.at)
		)
	end
	s.why = string.format(
		"%s: seen at %s, back to %s, %.0f studs. %.0f studs/s, allowed %.0f%s. Owed %.0f along and %.0f up. "
			.. "Granted: %s. ping %.0f ms",
		why,
		at3(x, y, z),
		at3(to.x, to.y, to.z),
		distance(to, x, y, z),
		distance(recent, x, y, z) / math.max(now - recent.t, 0.05),
		rate,
		if s.hold then ` ({s.hold})` else "",
		math.max(-s.flat, 0),
		math.max(-s.up, 0),
		if #had > 0 then table.concat(had, ", ") else "nothing",
		ping * 1000
	)
	s.corrected += 1
	local hold, floor, lift = s.hold, s.floor, s.lift
	MoveCheck.rebase(s, to.x, to.y, to.z, now, ping + MoveCheck.DEAF)
	-- being put back into the air is no ground to rise from again
	s.hold, s.floor, s.lift = hold, floor, lift
	s.up = math.clamp(MoveCheck.RISE - (to.y - floor.y), 0, MoveCheck.RISE)
	s.homeUp = s.up
end

-- he stands, or nothing has come from him: that is what he may catch up on, for a moment after it
local function stood(s: State, far: number, rate: number, passed: number, now: number)
	local gain = rate * passed
	if far < gain / 2 then
		s.stall, s.stallAt = math.min(s.stall + (gain - far) * SPARE, rate * MoveCheck.LAG), now
	elseif now - s.stallAt > CATCH then
		s.stall = 0
	end
end

-- somebody who has just been put somewhere: could he have come here from there by now?
local function fromHome(s: State, home: Place, x: number, y: number, z: number, now: number): boolean
	local far = math.sqrt((x - home.x) ^ 2 + (z - home.z) ^ 2)
	local passed = now - home.t
	return far <= MoveCheck.PURSE + s.homeRate * passed + s.homeExtra
		and y - home.y <= s.homeUp + math.min(s.homeExtra, s.lift)
end

-- true when this place is fine. When it is not, s.x, s.y and s.z are where he belongs and s.why says what happened.
-- ping: seconds there and back
function MoveCheck.step(
	s: State,
	x: number,
	y: number,
	z: number,
	boost: number,
	grounded: boolean,
	ping: number,
	now: number
): boolean
	local rate = MoveCheck.rate(boost, grounded, s.hold)
	local oldX = s.x
	if x ~= x or y ~= y or z ~= z then
		if oldX then
			correct(s, s.good, x, y, z, now, rate, ping, "a place that is no number")
		end
		return oldX == nil
	end
	if not oldX then
		settle(s, x, y, z, now)
		return true
	end
	local passed = now - s.at
	if passed < LOOK then
		return true
	end
	s.at = now
	s.budget = math.min(s.budget + MoveCheck.REFILL * passed, MoveCheck.EXTRA)

	local stands = grounded or now < s.hopTil
	if grounded then
		s.flips, s.walls = 1, WALLS
	end

	local home = s.home
	if home then
		if stands then
			s.homeUp += MoveCheck.CLIMB * passed
		end
		s.homeRate = math.max(s.homeRate, rate)
		local fits = fromHome(s, home, x, y, z, now)
		if fits then
			stood(s, math.sqrt((x - oldX) ^ 2 + (z - s.z) ^ 2), rate, passed, now)
			s.x, s.y, s.z = x, y, z
		end
		if now < s.homeTil then
			return true
		end
		s.home = nil
		if not fits then
			correct(s, home, x, y, z, now, rate, ping, "did not come from where the server put him")
			return false
		end
		local stall, floor, rest = s.stall, s.floor, s.homeUp - (y - home.y)
		local lift = s.lift + math.min(rest, 0)
		settle(s, x, y, z, now)
		s.stall = stall
		if not grounded then
			s.floor, s.lift, s.up = floor, lift, math.clamp(rest, 0, MoveCheck.RISE)
		end
		return true
	end

	local far, gain = math.sqrt((x - oldX) ^ 2 + (z - s.z) ^ 2), rate * passed
	s.flat += gain - far
	-- falling gives back what rising took, so a body that bobs pays nothing
	s.up = math.min(s.up + (if stands then MoveCheck.CLIMB * passed else 0) - (y - s.y), MoveCheck.RISE)
	if grounded then
		s.lift = MoveCheck.LIFT
	end
	s.x, s.y, s.z = x, y, z
	s.flat = math.min(s.flat, MoveCheck.PURSE)
	stood(s, far, rate, passed, now)
	local own = true
	if s.flat < KEEP and s.stall > 0 then
		local part = math.min(KEEP - s.flat, s.stall)
		s.stall -= part
		s.flat += part
		own = false
	end
	if s.flat < KEEP or s.up < 0 then
		local most = left(s, now)
		local part = math.min(math.max(KEEP - s.flat, 0), most)
		local high = math.min(math.max(-s.up, 0), most - part, s.lift)
		if part + high > 0 then
			spend(s, part + high)
			s.flat += part
			s.up += high
			s.lift -= high
			own = false
		end
	end

	local here = { t = now, x = x, y = y, z = z }
	if s.flat >= 0 and s.up >= 0 then
		s.since = nil
		if grounded then
			s.floor = here
		end
		if own and s.flat >= KEEP then
			s.good = here
		end
	else
		s.since = s.since or now
	end
	table.insert(s.trail, here)
	while s.trail[1].t < now - BEFORE - 1 do
		table.remove(s.trail, 1)
	end
	local since = s.since
	if not since or now - since < PATIENCE then
		return true
	end
	-- the last good place, or for somebody who was a little too fast for long the one from a moment before
	local to = if s.up < 0 then s.floor else s.good
	for _, place in if s.up < 0 then {} else s.trail do
		if place.t > since - BEFORE then
			break
		elseif place.t > to.t then
			to = place
		end
	end
	correct(s, to, x, y, z, now, rate, ping, if s.up < 0 then "too high" else "too far")
	return false
end

-- is something close enough to where he belongs that he can sit on it
function MoveCheck.near(s: State, x: number, y: number, z: number): boolean
	local own = s.x
	return own == nil or (own - x) ^ 2 + (s.y - y) ^ 2 + (s.z - z) ^ 2 <= 30 * 30
end

return MoveCheck
