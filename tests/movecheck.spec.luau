local Moves = require("../src/shared/Data/Moves")
local MoveCheck = require("../src/shared/Rules/MoveCheck")

local TICK = 1 / 60

type Way = (number) -> (number, number, number, boolean)

-- lets somebody go along a way. The server only sees places when a packet comes: every gap seconds, delay seconds late,
-- and nothing at all while the connection hangs. Returns how often he was put back, and where he ended up on the server
local function travel(seconds: number, way: Way, o: { [string]: any }?): (number, any)
	local opts = o or {}
	local s = MoveCheck.new()
	local gap = opts.gap or 0.05
	local seen, last = { way(0) }, -math.huge
	local now = 0
	for _ = 1, math.round(seconds / TICK) do
		now += TICK
		if opts.each then
			opts.each(s, now)
		end
		local hangs = opts.hang and now % opts.hang.every > opts.hang.every - opts.hang.time
		if now - last >= gap and not hangs then
			last = now
			seen = { way(now) }
		end
		MoveCheck.step(s, seen[1], seen[2], seen[3], opts.boost or 1, seen[4], opts.ping or 0.1, now)
	end
	return s.corrected, s
end

-- a dash every 1.2 s on top of running
local function dashing(speed: number, seconds: number): (number) -> number
	return function(t)
		local whole, rest = math.floor(t / 1.2), t % 1.2
		local one = 105 * 0.22 + speed * 0.98
		return whole * one + (if rest < 0.22 then 105 * rest else 105 * 0.22 + speed * (rest - 0.22))
	end
end

local function fine(name: string, count: number)
	assert(count == 0, `{name}: put back {count} times`)
end

return {
	["running, with every boost there is, is never stopped"] = function()
		for _, boost in { 1, 1.3, 1.3 * 1.25 } do
			fine(
				`boost {boost}`,
				travel(30, function(t)
					return 36 * boost * t, 0, 0, true
				end, { boost = boost })
			)
		end
	end,
	["dashing whenever it is ready while running is fine"] = function()
		local x = dashing(36, 30)
		fine(
			"dash and run",
			travel(30, function(t)
				return x(t), 0, 0, true
			end)
		)
	end,
	["gliding, falling and running up stairs are fine"] = function()
		fine(
			"glide",
			travel(20, function(t)
				return 52 * t, 300 - 12 * t, 0, false
			end)
		)
		fine(
			"fall",
			travel(6, function(t)
				return 20 * t, 3000 - 98 * t * t, 0, false
			end)
		)
		fine(
			"stairs",
			travel(20, function(t)
				return 28 * t, 26 * t, 0, true
			end)
		)
	end,
	["hop after hop between markers is fine"] = function()
		-- 28 studs in 0.55 s, a short breath on every one
		fine(
			"hops",
			travel(12, function(t)
				local whole, rest = math.floor(t / 0.7), t % 0.7
				local x = math.min(rest / 0.55, 1)
				return (whole + x) * 28, 4 * 6 * x * (1 - x), 0, false
			end)
		)
	end,
	["jumps, second jumps, wall kicks and thrown bodies are fine"] = function()
		fine(
			"jumps",
			travel(12, function(t)
				local rest = t % 1.4
				local y = if rest < 0.3
					then 50 * rest - 98 * rest * rest
					else 6.2 + 62 * (rest - 0.3) - 98 * (rest - 0.3) ^ 2
				return 36 * t, math.max(y, 0), 0, false
			end)
		)
		-- a blow throws him 22 studs a second on top of running
		fine(
			"knockback",
			travel(10, function(t)
				return 36 * t + (if t % 3 < 0.4 then 22 * (t % 3) else 22 * 0.4) + math.floor(t / 3) * 8.8, 0, 0, true
			end)
		)
	end,
	["a skill that dashes is fine because the server knows of it"] = function()
		local x = dashing(36, 20)
		local cast = -1
		fine(
			"skill",
			travel(20, function(t)
				-- 26 studs in 0.1 s every four seconds on top of everything else
				return x(t) + math.floor(t / 4) * 26 + math.min((t % 4) / 0.1, 1) * 26, 0, 0, true
			end, {
				each = function(s, now)
					if math.floor(now / 4) ~= cast then
						cast = math.floor(now / 4)
						MoveCheck.grant(s, 26, 1.5, now)
					end
				end,
			})
		)
	end,
	["a bad connection is not cheating"] = function()
		local way = function(t)
			return 36 * t, 0, 0, true
		end
		fine("ten packets a second", travel(30, way, { gap = 0.1, ping = 0.3 }))
		fine("hangs for half a second", travel(30, way, { hang = { every = 2, time = 0.5 } }))
		fine("hangs for 1.4 seconds", travel(40, way, { hang = { every = 5, time = 1.4 } }))
		local x = dashing(36, 30)
		fine(
			"hangs in a dash",
			travel(30, function(t)
				return x(t), 0, 0, true
			end, { hang = { every = 3, time = 0.6 } })
		)
	end,
	["a new body, a ferry or a teleport of the server starts over"] = function()
		local s = MoveCheck.new()
		assert(MoveCheck.step(s, 0, 0, 0, 1, true, 0.1, 1))
		MoveCheck.reset(s)
		assert(MoveCheck.step(s, 5000, 90, -3000, 1, true, 0.1, 1.1) and s.corrected == 0)
	end,
	["a teleport is put back to where he came from"] = function()
		local s = MoveCheck.new()
		for i = 1, 120 do
			assert(MoveCheck.step(s, i * 0.6, 0, 0, 1, true, 0.1, i * TICK))
		end
		assert(not MoveCheck.step(s, 400, 0, 0, 1, true, 0.1, 121 * TICK))
		assert(math.abs((s.x :: number) - 72) < 1e-6 and s.y == 0)
		-- straight up as well
		local u = MoveCheck.new()
		MoveCheck.step(u, 0, 0, 0, 1, true, 0.1, 0)
		assert(not MoveCheck.step(u, 0, 300, 0, 1, true, 0.1, 0.1))
	end,
	["running too fast gets nobody further than running"] = function()
		for _, speed in { 90, 150, 400 } do
			-- a cheat that always goes on from where the server put it
			local s, now, x = MoveCheck.new(), 0, 0
			local known = 0
			for _ = 1, 60 * 30 do
				now += TICK
				x += speed * TICK
				if not MoveCheck.step(s, x, 0, 0, 1, true, 0.05, now) then
					x = s.x :: number
				end
				known = s.x :: number
			end
			assert(s.corrected > 0, `{speed} was never noticed`)
			local honest = MoveCheck.rate(1, true) * 30 + MoveCheck.rate(1, true) * MoveCheck.LAG + MoveCheck.BURST * 2
			assert(known < honest * 1.25, `{speed}: {known} studs in 30 s, honest are {honest}`)
		end
	end,
	["a dash that is far too long is put back"] = function()
		local s = MoveCheck.new()
		MoveCheck.step(s, 0, 0, 0, 1, true, 0.1, 0)
		local back = false
		-- three dashes of 60 studs within a second
		for i = 1, 60 do
			back = back or not MoveCheck.step(s, math.min(i * 6, 180), 0, 0, 1, true, 0.1, i * TICK)
		end
		assert(back)
	end,
	["packets from before a correction do not lead to a second one, ignoring it does"] = function()
		local s = MoveCheck.new()
		MoveCheck.step(s, 0, 0, 0, 1, true, 0.2, 0)
		assert(not MoveCheck.step(s, 500, 0, 0, 1, true, 0.2, 0.1))
		for i = 1, 20 do
			assert(MoveCheck.step(s, 501, 0, 0, 1, true, 0.2, 0.1 + i * TICK), "still on its way")
			assert(s.x == 0, "that place does not count")
		end
		assert(not MoveCheck.step(s, 520, 0, 0, 1, true, 0.2, 1.2) and s.x == 0)
	end,
	["a place that is no number does not break it"] = function()
		local s = MoveCheck.new()
		MoveCheck.step(s, 1, 2, 3, 1, true, 0.1, 0)
		assert(not MoveCheck.step(s, 0 / 0, 0, 0, 1, true, 0.1, 1) and s.x == 1)
	end,
	["what a grant gives runs out"] = function()
		local s = MoveCheck.new()
		MoveCheck.step(s, 0, 0, 0, 1, true, 0.1, 0)
		for _ = 1, 50 do
			MoveCheck.grant(s, 26, 1, 0)
		end
		assert(s.extra <= 120)
		assert(not MoveCheck.step(s, 260, 0, 0, 1, true, 0.1, 2), "too late")
	end,
	["the longest dash of a skill fits the grant"] = function()
		for id, move in Moves do
			assert((move.dash or 0) <= 40, `{id} dashes {move.dash}`)
		end
	end,
}
