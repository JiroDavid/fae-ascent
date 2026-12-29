--!strict
-- can a player have come this far? He has a purse of studs that fills with time as fast as he can move and pays for
-- every step. A connection that stands still and then catches up finds the purse full, so nobody is stopped for lag.
-- What the server itself lets him do (a skill that dashes, a blow that throws him) puts something extra in.
-- No engine types; Services/MoveGuard feeds it and moves the body back when it says so
export type State = {
	-- the last place that was fine, nil until the first look
	x: number?,
	y: number,
	z: number,
	at: number,
	-- studs along the ground and upwards he may still go
	flat: number,
	up: number,
	-- extra on top of a full purse, and until when
	extra: number,
	extraTil: number,
	-- what he may still spend of extras. It fills slowly, so asking for them all the time gives nothing
	budget: number,
	-- after a correction: positions from before it are still on their way until then
	deafTil: number,
	corrected: number,
}

local MoveCheck = {}

-- what Movement.client does: running, gliding, and one dash of 105 studs a second for 0.22 s every 1.2 s
MoveCheck.RUN, MoveCheck.GLIDE, MoveCheck.DASH = 36, 52, 105 * 0.22 / 1.2
-- everything is allowed to be this much faster than it should be
MoveCheck.MORE = 1.15
-- seconds a connection may stand still and catch up, and studs that may come in one go: a dash and the end of a hop
MoveCheck.LAG, MoveCheck.BURST = 1.5, 34
-- climbing stairs at a run, and in one go: a jump, a second one and a kick off a wall
MoveCheck.CLIMB, MoveCheck.RISE = 40, 34
-- seconds nothing is judged after a correction, on top of the way there and back
MoveCheck.DEAF = 0.35
-- studs of extras at once, and how many come back a second. Only what running does not cover is spent
MoveCheck.EXTRA, MoveCheck.REFILL = 120, 24

function MoveCheck.new(): State
	return {
		x = nil,
		y = 0,
		z = 0,
		at = 0,
		flat = 0,
		up = 0,
		extra = 0,
		extraTil = 0,
		budget = MoveCheck.EXTRA,
		deafTil = 0,
		corrected = 0,
	}
end

-- studs a second. boost: 1 + everything that makes him faster
function MoveCheck.rate(boost: number, grounded: boolean): number
	local run = MoveCheck.RUN * math.max(boost, 1) + MoveCheck.DASH
	return math.max(run, if grounded then 0 else MoveCheck.GLIDE + MoveCheck.DASH / 2) * MoveCheck.MORE
end

function MoveCheck.reset(s: State)
	s.x, s.extra, s.deafTil = nil, 0, 0
end

local function full(rate: number): (number, number)
	return rate * MoveCheck.LAG + MoveCheck.BURST, MoveCheck.CLIMB * MoveCheck.LAG + MoveCheck.RISE
end

-- the server has put him here. For wait seconds places from before are still on their way and count for nothing
function MoveCheck.rebase(s: State, x: number, y: number, z: number, now: number, wait: number)
	s.x, s.y, s.z, s.at = x, y, z, now
	s.flat, s.up = full(MoveCheck.rate(1, true))
	s.extra, s.deafTil = 0, now + wait
end

-- the server lets him go further for a moment. More of them at once count together, but not without an end
function MoveCheck.grant(s: State, studs: number, seconds: number, now: number)
	s.extra = math.min((if now < s.extraTil then s.extra else 0) + studs, MoveCheck.EXTRA)
	s.extraTil = math.max(s.extraTil, now + seconds)
end

-- true when this place is fine. When it is not, s.x, s.y and s.z are where he belongs. ping: seconds there and back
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
	local rate = MoveCheck.rate(boost, grounded)
	local most, high = full(rate)
	if x ~= x or y ~= y or z ~= z then
		-- a place that is no number
		return s.x == nil
	end
	local oldX = s.x
	if not oldX then
		s.x, s.y, s.z, s.at, s.flat, s.up = x, y, z, now, most, high
		return true
	end
	local passed = math.max(now - s.at, 0)
	s.at = now
	s.flat = math.min(s.flat + rate * passed, most)
	s.up = math.min(s.up + MoveCheck.CLIMB * passed, high)
	s.budget = math.min(s.budget + MoveCheck.REFILL * passed, MoveCheck.EXTRA)
	if now >= s.extraTil then
		s.extra = 0
	end
	local far, rise = math.sqrt((x - oldX) ^ 2 + (z - s.z) ^ 2), math.max(y - s.y, 0)
	if now < s.deafTil then
		-- he has not heard of the correction yet. Near the place where he belongs he has
		if far > MoveCheck.BURST or rise > MoveCheck.RISE then
			return true
		end
		s.deafTil = 0
	end
	-- the purse first, then what was granted
	local short = math.max(far - s.flat, 0) + math.max(rise - s.up, 0)
	if short > math.min(s.extra, s.budget) then
		s.deafTil = now + ping + MoveCheck.DEAF
		s.corrected += 1
		-- nothing is given for being put back, or going too fast would pay
		s.extra = 0
		return false
	end
	s.extra -= short
	s.budget -= short
	s.flat, s.up = math.max(s.flat - far, 0), math.max(s.up - rise, 0)
	s.x, s.y, s.z = x, y, z
	return true
end

return MoveCheck
