-- a player and his connection, for the tests of Rules/MoveCheck: what his own machine does (the speeds of
-- Movement.client, Traversal, Casts, AimMode and Finishers) and what the server sees of it. Only the way ahead and up
-- count, which is the worst case: nobody gets further than in a straight line
local Aim = require("../src/shared/Rules/Aim")
local Combat = require("../src/shared/Rules/Combat")
local Dodge = require("../src/shared/Rules/Dodge")
local MoveCheck = require("../src/shared/Rules/MoveCheck")
local Moves = require("../src/shared/Data/Moves")
local Swings = require("../src/shared/Data/Swings")
local Traverse = require("../src/shared/Rules/Traverse")

local Sim = {}
local FINE = 1 / 240
local GRAVITY = 196.2

---------------------------------------------------------------- what he does

-- ways: { t, x, y, z, air }, said: { t, what, ... }
function Sim.body(boost: number?)
	local b = {
		t = 0,
		x = 0,
		y = 0,
		z = 0,
		boost = boost or 1,
		air = false,
		ways = {},
		said = {},
		stamina = 100,
		rest = 0,
		used = {},
		dashDue = 0,
		rollDue = 0,
		aimDue = 0,
	}
	return b
end

function Sim.say(b: any, what: string, ...: any)
	table.insert(b.said, { t = b.t, what = what, args = { ... } })
end

-- vx, vy: studs a second at a moment of this stretch
function Sim.go(b: any, seconds: number, vx: (number) -> number, vy: ((number) -> number)?)
	local steps = math.max(1, math.round(seconds / FINE))
	local dt = seconds / steps
	for i = 1, steps do
		local t = (i - 0.5) * dt
		b.x += vx(t) * dt
		if vy then
			b.y += vy(t) * dt
		end
		b.t += dt
		b.rest -= dt
		if b.rest <= 0 then
			b.stamina = math.min(100, b.stamina + 32 * dt)
		end
		table.insert(b.ways, { b.t, b.x, b.y, b.z, b.air })
	end
end

local function steady(speed: number): (number) -> number
	return function()
		return speed
	end
end

local function pay(b: any, cost: number): boolean
	if b.stamina < cost then
		return false
	end
	b.stamina -= cost
	b.rest = 0.6
	return true
end

function Sim.run(b: any, seconds: number)
	b.air = false
	Sim.go(b, seconds, steady(36 * b.boost))
end
function Sim.stand(b: any, seconds: number)
	b.air = false
	Sim.go(b, seconds, steady(0))
end
function Sim.back(b: any, seconds: number)
	Sim.go(b, seconds, steady(-18 * b.boost))
end

function Sim.dash(b: any): boolean
	if b.t < b.dashDue or not pay(b, 25) then
		return false
	end
	b.dashDue = b.t + 1.2
	Sim.say(b, "move", "dash")
	Sim.go(b, 0.22, steady(105))
	return true
end

function Sim.roll(b: any): boolean
	if b.t < b.rollDue or not pay(b, Dodge.COST) then
		return false
	end
	b.rollDue = b.t + Dodge.COOLDOWN
	Sim.say(b, "move", "roll_f")
	Sim.go(b, Dodge.EXIT, function(t)
		return (Dodge.travelled(t + 1e-3) - Dodge.travelled(t - 1e-3)) / 2e-3
	end)
	return true
end

-- up at this speed and running on until the feet are down again, or for so long
function Sim.jump(b: any, up: number, seconds: number?, ahead: number?)
	b.air = true
	Sim.go(b, seconds or 2 * up / GRAVITY, steady(ahead or 36 * b.boost), function(t)
		return up - GRAVITY * t
	end)
end

function Sim.land(b: any)
	b.y, b.air = 0, false
end

function Sim.glide(b: any, seconds: number)
	b.air = true
	Sim.say(b, "move", "glide")
	Sim.go(b, seconds, function(t)
		return 36 * b.boost + (52 - math.min(52, 36 * b.boost)) * math.min(1, t * 3)
	end, steady(-12))
	Sim.say(b, "move", "stop")
end

function Sim.wall(b: any, seconds: number)
	b.air = true
	Sim.say(b, "move", "wall")
	-- drawn in to the wall at most 16 a second while it runs along it
	Sim.go(b, seconds, function(t)
		return if t < 0.2 then math.sqrt((36 * b.boost) ^ 2 + 256) else 36 * b.boost
	end, function(t)
		return 2 - t * 6
	end)
	Sim.say(b, "move", "flip")
	Sim.jump(b, 55, 0.45, math.max(math.sqrt(38 ^ 2 + 20 ^ 2), 36 * b.boost))
end

-- up a wall out of a sprint and over its edge
function Sim.up(b: any)
	b.air = true
	Sim.say(b, "move", "wall_up")
	Sim.go(b, 0.3, steady(8), steady(8 / 0.3))
	Sim.say(b, "move", "mantle")
	Sim.go(b, 0.35, steady(5 / 0.35), steady(5 / 0.35))
	b.air = false
end

function Sim.hop(b: any, far: number, rise: number)
	b.air = true
	local flat = math.sqrt(far * far - rise * rise)
	local arc = Traverse.arc(flat, rise, GRAVITY) :: any
	assert(arc, "no such hop")
	Sim.say(b, "move", "hop")
	Sim.go(b, arc.time, steady(arc.along), function(t)
		return arc.up - GRAVITY * t
	end)
end

function Sim.strike(b: any): boolean
	if b.t < b.aimDue or not pay(b, Aim.WAYS.strike.cost) then
		return false
	end
	b.aimDue = b.t + Aim.WAYS.strike.cooldown
	Sim.say(b, "grant", Aim.WAYS.strike.range + 6, 1.5)
	local delay = Aim.WAYS.strike.delay
	Sim.go(b, delay, function(t)
		return Aim.WAYS.strike.range * 2 * (1 - t / delay) / delay
	end)
	return true
end

function Sim.finisher(b: any)
	Sim.say(b, "grant", 24, 2.5)
	-- to the mark, then over the enemy
	Sim.go(b, 0.13, steady(13 / 0.13))
	Sim.go(b, 0.3, steady(0))
	Sim.go(b, 0.4, steady(7 / 0.4), function(t)
		return if t < 0.2 then 50 else -50
	end)
	Sim.go(b, 0.4, steady(5 / 0.4))
end

-- everything a move does to the body, one after the other at the moments of its clip. fade: seconds until a push has
-- died away
function Sim.cast(b: any, id: string, fade: number?): boolean
	local move = Moves[id]
	if (b.used[id] or 0) > b.t or not pay(b, move.stamina or 0) then
		return false
	end
	b.used[id] = b.t + move.cooldown
	local open, last = Combat.cancel(id), fade or 0.25
	Sim.say(b, "grant", if move.mana then 40 else 16, move.duration + 0.5)
	local pushes, dashes = {}, {}
	local at = move.hit * 0.6
	for _, event in move.timeline or {} do
		if event.dash then
			table.insert(dashes, { at, event.dash, math.max(event.over or 0, FINE) })
			at += event.over or 0
		end
		if event.push and event.push > 0 then
			table.insert(pushes, { at, event.push })
			at += 0.1
		end
	end
	if not move.kit then
		local swing = Swings.moves[id]
		for _, push in swing and swing.push or {} do
			table.insert(pushes, push)
		end
		for _, part in move.parts or {} do
			for _, push in Swings.moves[part.swing].push or {} do
				if not move.leap and not move.dash then
					table.insert(pushes, { part.at + push[1] / part.speed, push[2] })
				end
			end
		end
		if move.dash then
			table.insert(dashes, { move.hit, move.dash, FINE })
		end
		if move.lunge then
			table.insert(pushes, { move.hit, move.lunge })
		end
		if move.leap then
			table.insert(pushes, { 0, 18 })
		end
	end
	local burden = 36 * b.boost * (move.burden or 0.35)
	Sim.go(b, open, function(t)
		local speed = burden
		for _, dash in dashes do
			if t >= dash[1] and t < dash[1] + dash[3] then
				speed = math.max(speed, dash[2] / dash[3])
			end
		end
		for _, push in pushes do
			if t >= push[1] and t < push[1] + last then
				speed += push[2] * (1 - (t - push[1]) / last)
			end
		end
		return speed
	end)
	return true
end

-- the server has put him somewhere else, he hears of it when the news arrives
function Sim.moved(b: any, x: number, y: number)
	Sim.say(b, "moved", x, y)
end

---------------------------------------------------------------- what the server sees

-- o: ping there and back, gap between two packets, stalls { from, seconds }, moves { at, x, y } of the server,
-- how: "allow" or "born". Returns how often he was put back, the state, and everything the server saw
function Sim.watch(b: any, o: any): (number, any, { any })
	local s = MoveCheck.new()
	local ping, gap = o.ping or 0, o.gap or 0.05
	local function arrives(sent: number): number
		local at = sent + ping / 2
		for _, stall in o.stalls or {} do
			if at >= stall[1] and at < stall[1] + stall[2] then
				at = stall[1] + stall[2]
			end
		end
		return at
	end
	local offX, offY = 0, 0
	local news = 1
	local placed = o.moves or {}
	local nextMove = 1
	-- packets: his place every gap seconds
	local packets, k, sent = {}, 1, 0
	for _, w in b.ways do
		if w[1] >= sent then
			sent = w[1] + gap
			table.insert(packets, w)
		end
	end
	local x, y, z, air = b.ways[1][2], b.ways[1][3], b.ways[1][4], false
	local fromX, fromY, fromZ, toX, toY, toZ, since = x, y, z, x, y, z, 0
	local log = {}
	local put, back = 0, 0
	local now, last = 0, b.t + ping + 0.8
	MoveCheck.rebase(s, x, y, z, 0, 0)
	while now < last do
		now += 1 / 60
		while b.said[news] and arrives(b.said[news].t) + (o.late or 0) <= now do
			local said = b.said[news]
			news += 1
			if said.what == "grant" then
				MoveCheck.grant(s, said.args[1], said.args[2] + (o.more or 0), now, "test")
			else
				MoveCheck.move(s, said.args[1], now)
			end
		end
		while packets[k] and arrives(packets[k][1]) <= now do
			local w = packets[k]
			k += 1
			-- a machine that has not heard of the last move yet still says the old place
			local ox, oy = 0, 0
			for _, m in placed do
				if m.known and w[1] >= m.known then
					ox, oy = ox + m.x, oy + m.y
				end
			end
			if back > 0 and w[1] >= back then
				ox += offX
				oy += offY
			end
			fromX, fromY, fromZ = x, y, z
			toX, toY, toZ, since, air = w[2] + ox, w[3] + oy, w[4], now, w[5]
		end
		-- the engine slides a body from one place it was told to the next
		local part = math.clamp((now - since) / gap, 0, 1)
		x, y, z = fromX + (toX - fromX) * part, fromY + (toY - fromY) * part, fromZ + (toZ - fromZ) * part
		local m = placed[nextMove]
		if m and now >= m.at then
			nextMove += 1
			m.known = arrives(now)
			x, y = x + m.x, y + m.y
			fromX, toX, fromY, toY = x, x, y, y
			MoveCheck.rebase(s, x, y, z, now, ping + 1)
		end
		if not MoveCheck.step(s, x, y, z, b.boost, not air, ping, now) then
			put += 1
			local sx, sy, sz = s.x :: number, s.y, s.z
			-- he goes on from there as soon as he hears of it
			offX, offY = offX + sx - x, offY + sy - y
			back = arrives(now)
			table.insert(log, { t = now, x = x, back = sx, y = y, why = s.why })
			x, y, z = sx, sy, sz
			fromX, toX, fromY, toY, fromZ, toZ = x, x, y, y, z, z
		end
		table.insert(log, { t = now, seen = x, y = y })
	end
	return put, s, log
end

return Sim
