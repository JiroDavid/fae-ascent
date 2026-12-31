--!strict
-- the rules of a paired finisher: how far it reaches, how the two bodies stand to each other, its clock and what it
-- hurts. Plain numbers, so server, attacker and onlookers come to the same answer. How it fits together:
-- docs/combat/FINISHERS.md
local Finisher = {}

-- seconds of the clip. The attacker has reached his mark at meet, the blade goes in at contact and stays until hold, the
-- exit cut lands at cut, from free on any other move may take over
export type Beats = {
	meet: number,
	contact: number,
	hold: number,
	cut: number,
	free: number,
	length: number,
	-- what part of the damage lands when. The last one ends it
	blows: { { at: number, part: number } },
	-- seconds in which the hold is played when it is not seen in full
	keep: number?,
}

-- studs between the two bodies' surfaces from which it may start, and how much height may lie between them
Finisher.REACH, Finisher.HEIGHT = 9, 6
-- a body on the server is a little behind
Finisher.SLACK = 6
-- a slope between the two
Finisher.SLOPE = 2.5
-- nothing hurts the attacker until this long after the exit cut
Finisher.SAFE = 0.2
-- the client says when it pressed. The server believes at most this much
Finisher.EARLY = 0.25
-- so many in so many seconds, and the next one is short
Finisher.OFTEN, Finisher.WITHIN = 3, 20
-- seconds after one that was broken off before he may start another, or breaking them off would protect him for good
Finisher.REST = 3
-- of the held contact the short version keeps this much
Finisher.KEEP = 0.15
-- share of its full health that a boss loses to one. Finishers are for bosses only (Rules/Enemy.canFinish), HURTS is
-- what the old clip tools still reckon with for others
Finisher.HURTS, Finisher.BOSS = 0.5, 0.12
-- races whose hold is a still picture against anything but a boss: it is played in so many seconds. Umbral drags his victim
-- along in it, faster than this nobody sees that
Finisher.QUICK =
	{ cindren = 0.2, zephyrin = 0.2, felyn = 0.22, noxling = 0.2, terran = 0.2, umbral = 0.3 } :: { [string]: number }
-- degrees the victim is turned, and degrees the attacker walks round it, before more is asked of the victim
Finisher.TURN, Finisher.ROUND = 60, 60

-- a boss this tall has to be climbed
Finisher.GIANT = 12
-- a tall person (the captain of the road band, 6.3) is still finished like a person
Finisher.BIG = 6.6

function Finisher.class(height: number, boss: boolean?): "small" | "big" | "boss" | "giant"
	return if boss and height >= Finisher.GIANT
		then "giant"
		elseif boss then "boss"
		elseif height >= Finisher.BIG then "big"
		else "small"
end

-- how far a hand has to move, seen by the root, so that its weapon points through the chest, at most so many studs.
-- to: from the hand to the chest, look and up: of the hand. rest: the head of a blunt weapon lies on the body with the
-- side under the hand's up, its middle this many studs from that of the chest
function Finisher.lead(to: { number }, look: { number }, up: { number }, rest: number?, most: number): { number }
	local lift, along = rest or 0, 0
	local off = {}
	for i = 1, 3 do
		off[i] = to[i] + up[i] * lift
		along += off[i] * look[i]
	end
	local size = 0
	for i = 1, 3 do
		off[i] -= look[i] * along
		size += off[i] * off[i]
	end
	size = math.sqrt(size)
	if size > most then
		for i = 1, 3 do
			off[i] *= most / size
		end
	end
	return off
end

-- broke: when his last one was broken off
function Finisher.rested(broke: number?, now: number): boolean
	return broke == nil or now - broke >= Finisher.REST
end

-- seconds the hold is seen
function Finisher.kept(b: Beats, short: boolean): number
	local whole = b.hold - b.contact
	return math.min(whole, if short then Finisher.KEEP else b.keep or whole)
end

-- how much of the clip is left out
function Finisher.skipped(b: Beats, short: boolean): number
	return b.hold - b.contact - Finisher.kept(b, short)
end

-- the moment of the clip t seconds in. It runs through the hold faster, so nothing jumps
function Finisher.clock(b: Beats, t: number, short: boolean): number
	local kept = Finisher.kept(b, short)
	if t <= b.contact then
		return t
	elseif t < b.contact + kept then
		return b.contact + (t - b.contact) * (b.hold - b.contact) / kept
	end
	return t + Finisher.skipped(b, short)
end

-- when a moment of the clip comes
function Finisher.when(b: Beats, mark: number, short: boolean): number
	if mark <= b.contact then
		return mark
	elseif mark < b.hold then
		return b.contact + (mark - b.contact) * Finisher.kept(b, short) / (b.hold - b.contact)
	end
	return mark - Finisher.skipped(b, short)
end

-- a boss that dies of one falls in its own way: from the moment the attacker is free its body goes over from the last
-- pose of the finisher into its own death. The share of the finisher's pose, so long after that moment
Finisher.HANDS = 0.4
function Finisher.leaves(since: number): number
	local x = math.clamp(since / Finisher.HANDS, 0, 1)
	return 1 - x * x * (3 - 2 * x)
end

-- how long it takes in all; the short one also gives its tail away
function Finisher.length(b: Beats, short: boolean): number
	local whole = Finisher.when(b, b.length, short)
	return if short then math.min(whole, Finisher.when(b, b.free, short) + 0.2) else whole
end

-- the attacker sees the exit cut stand still for a moment, then the picture catches up with the clock
function Finisher.stop(t: number, at: number, hold: number): number
	if t <= at or t >= at + hold * 4 then
		return t
	elseif t <= at + hold then
		return at
	end
	return at + (t - at - hold) * 4 / 3
end

function Finisher.short(times: { number }, now: number): boolean
	local count = 0
	for _, at in times do
		if now - at < Finisher.WITHIN then
			count += 1
		end
	end
	return count >= Finisher.OFTEN
end

-- weak: it is below the line at which it dies. The first blows never kill, or the body would fall off the blade
function Finisher.damage(
	last: boolean,
	part: number,
	health: number,
	most: number,
	weak: boolean,
	boss: boolean?
): number
	if weak and not boss then
		return if last then health else math.max(0, math.min(math.floor(most * part * 0.2), health - 1))
	end
	local whole = most * (if boss then Finisher.BOSS else Finisher.HURTS)
	local blow = math.max(1, math.floor(whole * part))
	return if last then math.min(blow, health) else math.max(0, math.min(blow, health - 1))
end

local function wrap(a: number): number
	return (a + math.pi) % (2 * math.pi) - math.pi
end

-- which way the victim may face, best first. facing: where it looks now, line: the direction from it to the attacker.
-- the first one turns the victim no further than it must; the others are for when something stands in the way
function Finisher.ways(facing: number, line: number): { number }
	local off = wrap(line - facing)
	local turn, round = math.rad(Finisher.TURN), math.rad(Finisher.ROUND)
	local rest = off - math.clamp(off, -turn, turn)
	local out = { wrap(line - math.clamp(rest, -round, round)), wrap(line) }
	-- all the way round in the end: E must find a side wherever there is one
	for _, degrees in { 30, -30, 60, -60, 90, -90, 120, -120, 150, -150, 180 } do
		table.insert(out, wrap(line + math.rad(degrees)))
	end
	return out
end

-- where something is along keys { t, ... }, with the pace of a body that starts and stops. The first column is time
function Finisher.along(keys: { { number } }, t: number): { number }
	local before = keys[1]
	if t <= before[1] then
		return before
	end
	for i = 2, #keys do
		local key = keys[i]
		if t < key[1] then
			local x = (t - before[1]) / (key[1] - before[1])
			x = x * x * (3 - 2 * x)
			local out = {}
			for j = 1, #key do
				out[j] = before[j] + (key[j] - before[j]) * x
			end
			return out
		end
		before = key
	end
	return before
end

-- the view while other enemies are close: over a shoulder from three quarters behind, so he sees them come and the blade
-- and the finished one as well. Everything is seen from the attacker's root at his mark, { x, y, z } with -z ahead.
-- side is where the camera is now, 1 for the right; clear says how free the line between two points is of the others,
-- in studs, less than 0 when somebody stands in it
Finisher.ANGLES = { 48, 40, 57 }
function Finisher.view(
	far: number,
	height: number,
	side: number,
	clear: (from: { number }, to: { number }) -> number
): ({ number }, { number })
	local look = { 0, math.min((height - 5) * 0.25, 3), -far * 0.5 }
	-- far enough back for both of them from head to foot
	local away = math.max(8.5, math.max(height, 5.5) * 0.85 + far * 0.35)
	local best, most = nil :: { number }?, -math.huge
	for _, way in { side, -side } do
		for i, degrees in Finisher.ANGLES do
			local a = math.rad(degrees)
			local eye = { look[1] + way * math.sin(a) * away, look[2] + away * 0.22, look[3] + math.cos(a) * away }
			local free = math.min(clear(eye, { 0, 0, 0 }), clear(eye, { 0, look[2], -far }), 1)
			local score = free - i * 0.05 - (if way == side then 0 else 0.25)
			if score > most then
				best, most = eye, score
			end
		end
	end
	return best :: { number }, look
end

return Finisher
