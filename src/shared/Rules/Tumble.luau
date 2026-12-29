--!strict
-- how a piece of something that broke falls: it drops, tumbles, bounces twice and comes to rest flat on the ground.
-- Everything follows from the start and the time, so whoever looks later sees the same. Plain numbers, turns are
-- quaternions { x, y, z, w }. client/MobEnd draws it
export type Turn = { number }
export type Spec = {
	-- its middle, how it is turned, and half of its size along its own axes
	at: { number },
	turn: Turn,
	half: { number },
	-- where it comes to rest, the height of the ground under the start and there, and which way up is there
	x: number,
	z: number,
	from: number,
	to: number,
	up: { number },
	-- full turns on the way, how much of its speed a bounce keeps, studs a second it is thrown up with
	turns: number,
	keeps: number,
	lift: number,
}
type Hop = { start: number, length: number, a: number, b: number, speed: number, p0: number, p1: number }
export type Fall = {
	spec: Spec,
	rest: Turn,
	axis: { number },
	hops: { Hop },
	-- how far it stuck in the ground when it began
	stuck: number,
	-- seconds until it lies still, and until it first touches the ground
	time: number,
	lands: number,
}
export type Disc = { x: number, z: number, r: number }

local Tumble = {}

-- studs a second squared. Less than a player has: big things look slow
local GRAVITY = 62
-- how much of the way it has covered at every touch
local SHARES = { 0.64, 0.88, 1 }
-- a mesh does not fill the corners of its box, so it would hang over the ground
local FILLS = 0.86
Tumble.FILLS = FILLS

local function mul(a: Turn, b: Turn): Turn
	return {
		a[4] * b[1] + a[1] * b[4] + a[2] * b[3] - a[3] * b[2],
		a[4] * b[2] - a[1] * b[3] + a[2] * b[4] + a[3] * b[1],
		a[4] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[4],
		a[4] * b[4] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3],
	}
end

local function about(axis: { number }, angle: number): Turn
	local s = math.sin(angle / 2)
	return { axis[1] * s, axis[2] * s, axis[3] * s, math.cos(angle / 2) }
end

local function unit(q: Turn): Turn
	local l = math.sqrt(q[1] * q[1] + q[2] * q[2] + q[3] * q[3] + q[4] * q[4])
	return { q[1] / l, q[2] / l, q[3] / l, q[4] / l }
end

local function slerp(a: Turn, b: Turn, x: number): Turn
	local d = a[1] * b[1] + a[2] * b[2] + a[3] * b[3] + a[4] * b[4]
	local sign = if d < 0 then -1 else 1
	d = math.min(math.abs(d), 1)
	local p, q = 1 - x, x
	if d < 0.9995 then
		local angle = math.acos(d)
		p, q = math.sin((1 - x) * angle) / math.sin(angle), math.sin(x * angle) / math.sin(angle)
	end
	q *= sign
	return unit({ a[1] * p + b[1] * q, a[2] * p + b[2] * q, a[3] * p + b[3] * q, a[4] * p + b[4] * q })
end

-- where the three axes of a body point
local function axes(q: Turn): { { number } }
	local x, y, z, w = q[1], q[2], q[3], q[4]
	return {
		{ 1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w) },
		{ 2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w) },
		{ 2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y) },
	}
end

-- how far below its middle a turned box ends
function Tumble.support(q: Turn, half: { number }): number
	local a = axes(q)
	return (math.abs(a[1][2]) * half[1] + math.abs(a[2][2]) * half[2] + math.abs(a[3][2]) * half[3]) * FILLS
end

-- the nearest way to lie on its broad side
function Tumble.rest(q: Turn, half: { number }, up: { number }): Turn
	local thin = 1
	for i = 2, 3 do
		if half[i] < half[thin] then
			thin = i
		end
	end
	local a = axes(q)[thin]
	local dot = a[1] * up[1] + a[2] * up[2] + a[3] * up[3]
	if dot < 0 then
		a, dot = { -a[1], -a[2], -a[3] }, -dot
	end
	local x, y, z = a[2] * up[3] - a[3] * up[2], a[3] * up[1] - a[1] * up[3], a[1] * up[2] - a[2] * up[1]
	local l = math.sqrt(x * x + y * y + z * z)
	if l < 1e-4 then
		return q
	end
	return unit(mul(about({ x / l, y / l, z / l }, math.acos(math.min(dot, 1))), q))
end

local function turned(fall: Fall, p: number): Turn
	local q = slerp(fall.spec.turn, fall.rest, p)
	return if fall.spec.turns > 0 then mul(about(fall.axis, 2 * math.pi * fall.spec.turns * p), q) else q
end

local function ground(s: Spec, p: number): number
	return s.from + (s.to - s.from) * p
end

function Tumble.new(s: Spec): Fall
	local dx, dz = s.x - s.at[1], s.z - s.at[3]
	local far = math.sqrt(dx * dx + dz * dz)
	local fall: Fall = {
		spec = s,
		rest = Tumble.rest(s.turn, s.half, s.up),
		-- it rolls the way it goes
		axis = if far > 1e-3 then { dz / far, 0, -dx / far } else { 1, 0, 0 },
		hops = {},
		stuck = math.max(0, s.from + Tumble.support(s.turn, s.half) - s.at[2]),
		time = 0,
		lands = 0,
	}
	local y, p, speed, t = s.at[2], 0, s.lift, 0
	for _, share in SHARES do
		local goal = ground(s, share) + Tumble.support(turned(fall, share), s.half)
		-- fast enough to get up there at all
		speed = math.max(speed, math.sqrt(2 * GRAVITY * math.max(goal - y + 0.05, 0)))
		local length = (speed + math.sqrt(math.max(speed * speed + 2 * GRAVITY * (y - goal), 0))) / GRAVITY
		table.insert(fall.hops, { start = t, length = length, a = y, b = goal, speed = speed, p0 = p, p1 = share })
		speed = (GRAVITY * length - speed) * s.keeps
		t += length
		y, p = goal, share
	end
	fall.time, fall.lands = t, fall.hops[1].length
	return fall
end

-- the middle and the turn after t seconds
function Tumble.at(fall: Fall, t: number): (number, number, number, Turn)
	local s, hops = fall.spec, fall.hops
	local hop = hops[#hops]
	for _, one in hops do
		if t < one.start + one.length then
			hop = one
			break
		end
	end
	local since = math.clamp(t - hop.start, 0, hop.length)
	local x = if hop.length > 0 then since / hop.length else 1
	local p = hop.p0 + (hop.p1 - hop.p0) * x
	local q = turned(fall, p)
	local y = if x >= 1 then hop.b else hop.a + hop.speed * since - GRAVITY * since * since / 2
	-- a corner that turns down pushes it up. What stuck in the ground comes out of it slowly
	local low = ground(s, p) + Tumble.support(q, s.half) - fall.stuck * math.max(1 - p / SHARES[1], 0)
	return s.at[1] + (s.x - s.at[1]) * p, math.max(y, low), s.at[3] + (s.z - s.at[3]) * p, q
end

-- pushes the places where pieces will lie out of the circles that stay free, and mostly out of each other
function Tumble.spread(discs: { Disc }, free: { Disc })
	local function out(d: Disc)
		for _, f in free do
			local x, z = d.x - f.x, d.z - f.z
			local far, need = math.sqrt(x * x + z * z), f.r + d.r
			if far < need then
				if far < 1e-3 then
					x, z, far = 1, 0, 1
				end
				-- a little more than needed, so that two circles do not play it back and forth
				d.x, d.z = f.x + x / far * (need + 0.05), f.z + z / far * (need + 0.05)
			end
		end
	end
	for _ = 1, 30 do
		for i, a in discs do
			for j = i + 1, #discs do
				local b = discs[j]
				local x, z = b.x - a.x, b.z - a.z
				local far, need = math.sqrt(x * x + z * z), (a.r + b.r) * 0.8
				if far < need and far > 1e-3 then
					-- the small one goes further
					local by = (need - far) * 0.5
					local mine = by * b.r / (a.r + b.r)
					a.x, a.z = a.x - x / far * mine, a.z - z / far * mine
					b.x, b.z = b.x + x / far * (by - mine), b.z + z / far * (by - mine)
				end
			end
			out(a)
		end
	end
	-- free means free. Between two circles it goes round the first one until there is room
	local function blocked(d: Disc): boolean
		for _, f in free do
			local x, z = d.x - f.x, d.z - f.z
			if x * x + z * z < (f.r + d.r) ^ 2 then
				return true
			end
		end
		return false
	end
	local first = free[1]
	for _, d in discs do
		if not blocked(d) then
			continue
		end
		local x, z = d.x - first.x, d.z - first.z
		local far, angle = math.max(math.sqrt(x * x + z * z), first.r + d.r + 0.05), math.atan2(z, x)
		for i = 0, 71 do
			local a = angle + (if i % 2 == 0 then 1 else -1) * math.ceil(i / 2) * math.rad(5)
			d.x, d.z = first.x + math.cos(a) * far, first.z + math.sin(a) * far
			if not blocked(d) then
				break
			end
		end
	end
end

return Tumble
