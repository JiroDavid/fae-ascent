--!strict
-- how the moves of somebody else are timed. What he says arrives at once, his body comes through the engine's
-- interpolation a moment later: so a move waits until the body sets off, then the clip follows the body, and a foot that
-- stands is kept where it stands. Client/OtherPlayers draws with it, tests/remote.spec plays it at 100 to 250 ms
local Remote = {}

-- seconds the body comes after the word, until it has been seen, and the most a move waits for it
Remote.LAG, Remote.MOST = 0.1, 0.3
-- a change of speed that can be told from the jitter
local CLEAR = 15
-- studs a body may be drawn beside its root to keep a foot still, and studs a second it goes back with
Remote.ASIDE = 1
-- from far away it comes back faster, but never a stud in a frame
local BACK, FAST = 7, 50

-- along the ground and up, studs a second
export type Speed = { flat: number, up: number }
local function apart(a: Speed, b: Speed): number
	return math.sqrt((a.flat - b.flat) ^ 2 + (a.up - b.up) ^ 2)
end

-- whether the body has begun what was said `waited` seconds ago. kick: the speed the move sets off with
function Remote.ready(waited: number, lag: number, before: Speed, seen: Speed, kick: Speed?): boolean
	if waited >= Remote.MOST then
		return true
	elseif kick and apart(kick, before) > CLEAR then
		return apart(seen, kick) < apart(seen, before) or waited >= lag + 0.1
	end
	return waited >= lag
end

-- only a move that was seen to set off says something about the connection
function Remote.learn(lag: number, waited: number): number
	return lag + (math.clamp(waited, 0, 0.25) - lag) * 0.3
end

export type Way = {
	length: number,
	-- { seconds, x, y, z, yaw }
	travel: { { number } }?,
	-- from and to in which a foot stands on something
	feet: { { number } },
}
export type Follow = {
	way: Way,
	time: number,
	-- studs gone since it set off, and where the body was seen last
	gone: number,
	last: { number },
	-- how far beside its root it is drawn
	aside: { number },
}

local function at(way: Way, t: number): (number, number, number)
	local keys = way.travel
	if not keys then
		return 0, 0, 0
	end
	for i = 2, #keys do
		local a, b = keys[i - 1], keys[i]
		if t <= b[1] then
			local x = math.clamp((t - a[1]) / (b[1] - a[1]), 0, 1)
			return a[2] + (b[2] - a[2]) * x, a[3] + (b[3] - a[3]) * x, a[4] + (b[4] - a[4]) * x
		end
	end
	local last = keys[#keys]
	return last[2], last[3], last[4]
end

-- when the clip has gone that far
local function when(way: Way, gone: number): number
	local keys = way.travel :: { { number } }
	local sum = 0
	for i = 2, #keys do
		local a, b = keys[i - 1], keys[i]
		local piece = math.sqrt((b[2] - a[2]) ^ 2 + (b[3] - a[3]) ^ 2 + (b[4] - a[4]) ^ 2)
		if sum + piece >= gone and piece > 0 then
			return a[1] + (b[1] - a[1]) * (gone - sum) / piece
		end
		sum += piece
	end
	return way.length
end

function Remote.follow(way: Way, x: number, y: number, z: number, aside: { number }?): Follow
	return { way = way, time = 0, gone = 0, last = { x, y, z }, aside = aside or { 0, 0, 0 } }
end

-- one frame: the time of the clip and how far beside its root the body is drawn. paced: the clip goes as fast as the body
-- does; yaw: which way the clip looks in the world
function Remote.step(f: Follow, dt: number, x: number, y: number, z: number, yaw: number, paced: boolean)
	local way, last = f.way, f.last
	local dx, dy, dz = x - last[1], y - last[2], z - last[3]
	f.last = { x, y, z }
	f.gone += math.sqrt(dx * dx + dy * dy + dz * dz)
	local before, rate = f.time, 1
	if paced and way.travel then
		rate = math.clamp(1 + (when(way, f.gone) - before - dt) * 12, 0.6, 1.8)
	end
	f.time += dt * rate
	local stands = false
	for _, foot in way.feet do
		stands = stands or (before >= foot[1] and f.time <= foot[2] + dt)
	end
	local off = f.aside
	if stands then
		-- what the clip went on the ground minus what the root went
		local ax, ay, az = at(way, before)
		local bx, by, bz = at(way, f.time)
		local tx, tz = bx - ax, bz - az
		off[1] += tx * math.cos(yaw) + tz * math.sin(yaw) - dx
		off[2] += by - ay - dy
		off[3] += tz * math.cos(yaw) - tx * math.sin(yaw) - dz
		local far = math.sqrt(off[1] ^ 2 + off[2] ^ 2 + off[3] ^ 2)
		if far > Remote.ASIDE then
			Remote.home(off, dt)
		end
	else
		Remote.home(off, dt)
	end
end

-- close enough to its root to be left there
function Remote.still(off: { number }): boolean
	return off[1] ^ 2 + off[2] ^ 2 + off[3] ^ 2 <= Remote.ASIDE ^ 2
end

-- back over the root, for whoever is not standing on a foot
function Remote.home(off: { number }, dt: number)
	local far = math.sqrt(off[1] ^ 2 + off[2] ^ 2 + off[3] ^ 2)
	local step = math.clamp(far * 7, BACK, FAST) * dt
	local keep = if far > step then 1 - step / far else 0
	for i = 1, 3 do
		off[i] *= keep
	end
end

-- how long the clip of an attack waits in front of its dash for word of where that ends
Remote.PATIENCE = 0.12
-- how far the clip may run this frame, and how long it has waited. ahead: seconds of the clip until the dash
function Remote.hold(run: number, ahead: number, waited: number, dt: number): (number, number)
	if ahead >= run or waited >= Remote.PATIENCE then
		return run, waited
	end
	return math.max(0, ahead), waited + dt
end

-- a step built into a swing is a push that the ground takes back within about FADE seconds. How fast exactly is up to the
-- engine; being wrong by less than ASIDE is not seen, because the body is then left standing where it is
Remote.FADE = 0.17
function Remote.stepped(push: number): number
	return push * Remote.FADE / 2
end

-- the legs of somebody who runs into his attack run on until the ground under him stands still
Remote.ARRIVE = 0.35
function Remote.stands(share: number, speed: number, age: number, dt: number): number
	return if speed > 6 and share < 1 and age < Remote.ARRIVE then share else math.min(1, share + dt * 10)
end

-- a body on its way to where an attack ends. It is drawn on that way at the time of the clip, whatever the root does,
-- and waits at the end until the root has come after it
export type Lunge = {
	from: { number },
	to: { number },
	over: number,
	time: number,
	-- fast at first and slower into the end, the way a shadow strike goes
	soft: boolean,
	near: number,
}

-- x, z: where the body is drawn now
function Remote.lunge(x: number, z: number, toX: number, toZ: number, over: number, soft: boolean?): Lunge
	return { from = { x, z }, to = { toX, toZ }, over = over, time = 0, soft = soft == true, near = math.huge }
end

-- one frame: writes how far beside its root the body is drawn, false when the root has it back. speed: of the root
function Remote.lunged(l: Lunge, off: { number }, dt: number, x: number, z: number, speed: number): boolean
	l.time += dt
	local share = if l.over > 0 then math.clamp(l.time / l.over, 0, 1) else 1
	if l.soft then
		share = 1 - (1 - share) ^ 2
	end
	off[1] = l.from[1] + (l.to[1] - l.from[1]) * share - x
	off[3] = l.from[2] + (l.to[2] - l.from[2]) * share - z
	if share < 1 then
		return true
	end
	local far = math.sqrt(off[1] ^ 2 + off[3] ^ 2)
	l.near = math.min(l.near, far)
	-- it never came: somebody was in the way, or the move was broken off
	if l.time - l.over > Remote.MOST and far > Remote.ASIDE then
		return false
	end
	-- it was there and goes on
	return not (l.near < Remote.ASIDE and (far > Remote.ASIDE or (speed > 6 and l.time - l.over > Remote.MOST)))
end

-- what is seen of a body: its speed, whether it is in the air, and the studs to the edge it holds on to
export type Seen = { flat: number, up: number, air: boolean, away: number? }

-- a pose that lasts until he says stop has to end without it as well: the word can be lost, late or never said.
-- wrong: for how long the body has done something else
function Remote.wrong(id: string, seen: Seen): boolean
	if id == "wall" then
		return not seen.air or seen.flat < 6
	elseif id == "glide" then
		return not seen.air
	elseif id == "crouch" or id == "crawl" then
		return seen.flat > 30
	elseif id == "hang" then
		return (seen.away or 0) > 5 or seen.flat > 10
	elseif id == "crouch_up" or id == "hop_land" then
		return seen.flat > 6 or seen.air
	end
	return false
end
function Remote.patience(id: string): number
	return if id == "wall" or id == "glide" or id == "hang" or id == "crouch" or id == "crawl"
		then 0.25
		else 0.03
end

-- how much the legs of an attack stand (1) or run along with the body that is carried (0)
function Remote.planted(share: number, speed: number, dt: number): number
	return math.clamp(share + (if speed > 1.5 then -dt * math.max(7, speed) else dt * 7), 0, 1)
end

-- a body that is drawn somewhere else than its root gets there within TAKE seconds and never faster than it can be
-- followed; too far away to be true it is left with its root
Remote.TAKE = 0.3
function Remote.lead(age: number, far: number): number
	local x = math.clamp(age / Remote.TAKE, 0, 1)
	return x * x * (3 - 2 * x) * (1 - math.clamp((far - 10) / 4, 0, 1))
end

return Remote
