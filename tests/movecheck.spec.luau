-- what honest players do at every connection, and what a changed client does. The player and the network: movesim.luau
local fs = require("@lune/fs")

local Combat = require("../src/shared/Rules/Combat")
local FinisherMoves = require("../src/shared/Data/FinisherMoves")
local Loadout = require("../src/shared/Rules/Loadout")
local MoveCheck = require("../src/shared/Rules/MoveCheck")
local Moves = require("../src/shared/Data/Moves")
local Races = require("../src/shared/Data/Races")
local Sim = require("./movesim")
local Swings = require("../src/shared/Data/Swings")

local TICK = 1 / 60
local NAN = 0 / 0

-- half a second of nothing every few seconds
local function hanging(every: number, last: number, from: number?): { { number } }
	local out = {}
	local at = from or every
	while at < last do
		table.insert(out, { at, 0.5 })
		at += every
	end
	return out
end

-- every connection a sequence is played over
local function lines(length: number): { [string]: any }
	return {
		["no delay"] = { ping = 0.01 },
		["200 ms"] = { ping = 0.2 },
		["200 ms, messages later than the body"] = { ping = 0.2, late = 0.08 },
		["200 ms, ten packets a second"] = { ping = 0.2, gap = 0.1 },
		["200 ms, half a second of nothing every 2.3 s"] = { ping = 0.2, stalls = hanging(2.3, length) },
		["200 ms, half a second of nothing every 3.1 s"] = { ping = 0.2, stalls = hanging(3.1, length, 0.7) },
	}
end

local function honest(name: string, make: () -> any, more: any?)
	local body = make()
	for line, o in lines(body.t + 1) do
		for key, value in more or {} do
			o[key] = value
		end
		local put, _, log = Sim.watch(body, o)
		local first = nil
		for _, l in log do
			first = first or (l.back and l)
		end
		assert(
			put == 0,
			first and `{name}, {line}: put back at {first.t} s from {first.x} to {first.back}: {first.why}`
		)
	end
end

-- what the server believes at the end of a cheat, and how often he was put back
local function cheat(make: (any) -> (), ping: number?): (number, number, any)
	local b = Sim.body()
	make(b)
	local put, s = Sim.watch(b, { ping = ping or 0.05 })
	return s.x, put, s
end

local function labRun(b: any)
	Sim.stand(b, 0.4)
	Sim.run(b, 1.8)
	Sim.dash(b)
	Sim.run(b, 0.48)
	Sim.roll(b)
	Sim.run(b, 0.4)
	Sim.jump(b, 50, 0.3)
	Sim.jump(b, 62, 0.2)
	Sim.dash(b)
	Sim.jump(b, 0, 0.35)
	Sim.land(b)
	Sim.cast(b, "cindren_m1_1")
	Sim.cast(b, "cindren_m1_2")
	Sim.cast(b, "cindren_m1_3")
	Sim.roll(b)
	Sim.cast(b, "cindren_q")
	Sim.stand(b, 1)
	Sim.back(b, 1.5)
	Sim.roll(b)
end

-- the same row of numbers for the same seed
local function dice(seed: number): any
	local state = seed * 7919 % 2147483647
	local out = {}
	function out.NextNumber(_, from: number?, to: number?): number
		state = state * 48271 % 2147483647
		local x = state / 2147483647
		return (from or 0) + x * ((to or 1) - (from or 0))
	end
	function out.NextInteger(self, from: number, to: number): number
		return math.min(to, from + math.floor(self:NextNumber() * (to - from + 1)))
	end
	return out
end

-- everything a hand can ask for in any order, as tightly as stamina and cooldowns let it
local function fuzz(seed: number, seconds: number, swings: { string }, skills: { string }): any
	local rng = dice(seed)
	local b = Sim.body(({ 1, 1.15, 1.3, 1.3 * 1.25 })[rng:NextInteger(1, 4)])
	local step = 0
	while b.t < seconds do
		local pick = rng:NextInteger(1, 14)
		if pick <= 2 then
			Sim.run(b, rng:NextNumber(0.05, 0.8))
		elseif pick == 3 then
			Sim.dash(b)
		elseif pick == 4 then
			Sim.roll(b)
		elseif pick <= 7 then
			step = step % #swings + 1
			Sim.cast(b, swings[step])
		elseif pick <= 9 and #skills > 0 then
			Sim.cast(b, skills[rng:NextInteger(1, #skills)])
		elseif pick == 10 then
			Sim.strike(b)
		elseif pick == 11 then
			Sim.jump(b, 50, 0.3)
			Sim.jump(b, 62, rng:NextNumber(0.1, 0.6))
			if rng:NextNumber() < 0.6 then
				Sim.dash(b)
			end
			if rng:NextNumber() < 0.5 then
				Sim.glide(b, rng:NextNumber(0.2, 1.5))
			end
			Sim.land(b)
		elseif pick == 12 and rng:NextNumber() < 0.3 then
			Sim.dash(b)
			Sim.up(b)
			Sim.land(b)
		elseif pick == 12 then
			Sim.wall(b, rng:NextNumber(0.2, 1.6))
			Sim.land(b)
		elseif pick == 13 then
			for _ = 1, rng:NextInteger(1, 5) do
				Sim.hop(b, rng:NextNumber(10, 28), rng:NextNumber(0, 6))
			end
			Sim.land(b)
		elseif rng:NextNumber() < 0.5 then
			Sim.finisher(b)
			Sim.land(b)
		else
			Sim.stand(b, rng:NextNumber(0.1, 1.2))
		end
	end
	return b
end

-- the combo and the skills somebody can have on his keys
local function hands(): { [string]: { swings: { string }, skills: { string } } }
	local out = {}
	for race, row in Races do
		local kit = Loadout.kit(race, row.training)
		if kit then
			local skills = {}
			for id, move in Moves do
				if move.kit == race and move.mana then
					table.insert(skills, id)
				elseif string.sub(id, 1, #race + 1) == race .. "_" and not move.kit and move.mana then
					table.insert(skills, id)
				end
			end
			table.sort(skills)
			out[race] = { swings = kit.combo, skills = skills }
		end
	end
	for id in Moves do
		local weapon, number = string.match(id, "^(%a+_?%a*)(%d+)$")
		if weapon and not Moves[id].kit and Moves[id].mana == nil and Swings.moves[id] then
			local hand = out[weapon] or { swings = {}, skills = { "crescent", "emberCleave", "starfall" } }
			out[weapon] = hand
			table.insert(hand.swings, id)
			table.sort(hand.swings)
		end
	end
	return out
end

return {
	["what was played in the lab, after LabGoTo"] = function()
		local function make()
			local b = Sim.body()
			labRun(b)
			return b
		end
		honest("without the trip", make)
		-- 127 studs from the spawn to the oni, and to the far fields
		for _, far in { 20, 60, 127, 400, 900 } do
			honest(`put {far} studs away`, make, { moves = { { at = 0.1, x = far, y = 0 } } })
			honest(`put {far} studs away and running`, function()
				local b = Sim.body()
				Sim.run(b, 1)
				labRun(b)
				return b
			end, { moves = { { at = 0.9, x = -far, y = 10 } } })
		end
	end,
	["every combo and skill there is, on its own and right behind a dash and a roll"] = function()
		for id, move in Moves do
			honest(id, function()
				local b = Sim.body(1.3)
				Sim.run(b, 0.5)
				Sim.cast(b, id)
				Sim.dash(b)
				b.used = {}
				b.stamina = 100
				Sim.cast(b, id)
				Sim.roll(b)
				b.used, b.stamina = {}, 100
				Sim.cast(b, id)
				if not move.mana then
					for _ = 1, 8 do
						b.used = {}
						Sim.cast(b, id)
					end
				end
				Sim.run(b, 1)
				return b
			end)
		end
	end,
	["every race and weapon, 40 seconds of everything as fast as stamina allows"] = function()
		local count = 0
		for name, hand in hands() do
			count += 1
			for seed = 1, 4 do
				honest(`{name} {seed}`, function()
					return fuzz(seed * 100 + #name, 40, hand.swings, hand.skills)
				end)
			end
		end
		assert(count >= 9 + 8, `only {count} kinds of hands`)
	end,
	["hops over many roofs, wall runs with kicks and long glides"] = function()
		honest("hops", function()
			local b = Sim.body()
			for i = 1, 24 do
				Sim.hop(b, 28, i % 5)
			end
			return b
		end)
		honest("hops up a tower", function()
			local b = Sim.body()
			for _ = 1, 8 do
				Sim.hop(b, 22, 13)
			end
			return b
		end)
		honest("walls", function()
			local b = Sim.body(1.3)
			for _ = 1, 6 do
				Sim.wall(b, 1.6)
			end
			return b
		end)
		honest("glide", function()
			local b = Sim.body()
			b.y = 300
			for _ = 1, 4 do
				Sim.dash(b)
				Sim.glide(b, 4)
			end
			return b
		end)
	end,
	["running with every boost, up stairs and down a cliff"] = function()
		for _, boost in { 1, 1.3, 1.3 * 1.25 } do
			honest(`boost {boost}`, function()
				local b = Sim.body(boost)
				Sim.run(b, 30)
				return b
			end)
		end
		honest("stairs", function()
			local b = Sim.body()
			Sim.go(b, 12, function()
				return 28
			end, function()
				return 26
			end)
			return b
		end)
		honest("a cliff", function()
			local b = Sim.body()
			b.air = true
			Sim.go(b, 5, function()
				return 36
			end, function(t)
				return -196 * t
			end)
			return b
		end)
	end,
	["a connection that stands still for more than a second"] = function()
		local b = Sim.body()
		for _ = 1, 12 do
			Sim.run(b, 1)
			Sim.dash(b)
		end
		for _, long in { 0.8, 1.1, 1.4 } do
			local put = Sim.watch(b, { ping = 0.2, stalls = { { 2, long }, { 6, long }, { 9.5, long } } })
			assert(put == 0, `{long} s: put back {put} times`)
		end
	end,
	["a finisher never goes further than its grant"] = function()
		for race, classes in FinisherMoves.races do
			for class, entry in classes :: any do
				local far = 0
				local travel = entry.travel or {}
				for i = 2, #travel do
					far += math.abs(travel[i][4] - travel[i - 1][4]) + math.abs(travel[i][2] - travel[i - 1][2])
				end
				-- reach, slack and the way to the mark
				assert(far <= 16, `{race} {class} travels {far}`)
			end
		end
	end,

	["a jump of 200 studs is undone completely"] = function()
		for _, wait in { 0.05, 0.6, 1.2, 3, 10 } do
			for _, ping in { 0.01, 0.2 } do
				local x, put = cheat(function(b)
					Sim.stand(b, wait)
					Sim.go(b, TICK, function()
						return 200 / TICK
					end)
					Sim.stand(b, 4)
				end, ping)
				assert(put >= 1 and math.abs(x) < 1, `after {wait} s he is at {x}, put back {put} times`)
			end
		end
	end,
	["a jump out of a run comes back to where he jumped"] = function()
		local x, put = cheat(function(b)
			Sim.run(b, 3)
			Sim.go(b, TICK, function()
				return 200 / TICK
			end)
			Sim.stand(b, 3)
		end)
		assert(put >= 1 and x > 80 and x < 112, `{x}, the jump began at 108`)
	end,
	["a little too fast all the time is noticed within seconds and gets nobody anywhere"] = function()
		for _, case in { { 41, 8 }, { 43, 4.5 }, { 45, 3.5 }, { 60, 2 }, { 90, 1.5 }, { 400, 1 } } do
			local speed, within = case[1], case[2]
			local b = Sim.body()
			Sim.go(b, 30, function()
				return speed
			end)
			local put, s, log = Sim.watch(b, { ping = 0.05 })
			local first = nil
			for _, l in log do
				first = first or (l.back and l.t)
			end
			assert(first and first <= within, `{speed} studs/s was noticed after {first} s`)
			assert(put > 1)
			assert(s.x <= 36 * 1.06 * 30 + 40, `{speed} studs/s got to {s.x} in 30 s`)
		end
	end,
	["announcing dashes, hops and glides all the time gives little"] = function()
		local function claims(speed: number): number
			local s = MoveCheck.new()
			MoveCheck.rebase(s, 0, 0, 0, 0, 0)
			local x, now = 0, 0
			while now < 30 do
				now += TICK
				for _, name in { "dash", "hop", "flip", "vault_l", "push_off", "glide" } do
					MoveCheck.move(s, name, now)
				end
				MoveCheck.grant(s, 16, 1, now, "swing")
				x += speed * TICK
				if not MoveCheck.step(s, x, 0, 0, 1, true, 0.05, now) then
					x = s.x :: number
				end
			end
			return s.x :: number
		end
		for _, speed in { 70, 90, 150 } do
			local got = claims(speed)
			assert(got < 30 * (36 * 1.06 + MoveCheck.REFILL) + 60, `{speed} studs/s: {got}`)
		end
	end,
	["nobody flies up, and a place that is no number is none"] = function()
		local s = MoveCheck.new()
		MoveCheck.rebase(s, 0, 0, 0, 0, 0)
		local back = false
		for i = 1, 60 do
			back = back or not MoveCheck.step(s, 0, 300, 0, 1, false, 0.05, i * TICK)
		end
		assert(back and s.y == 0)
		local n = MoveCheck.new()
		MoveCheck.rebase(n, 1, 2, 3, 0, 0)
		assert(not MoveCheck.step(n, NAN, 0, 0, 1, true, 0.1, 0.1) and n.x == 1)
	end,
	["staying where he was when the server put him somewhere does not work"] = function()
		local s = MoveCheck.new()
		MoveCheck.rebase(s, 0, 0, 0, 0, 1)
		local back = 0
		for i = 1, 60 * 6 do
			if not MoveCheck.step(s, 900, 0, 0, 1, true, 0.2, i * TICK) then
				back += 1
				assert(s.x == 0)
			end
		end
		assert(back >= 3)
	end,
	["a seat has to be in reach"] = function()
		local s = MoveCheck.new()
		MoveCheck.rebase(s, 0, 0, 0, 0, 0)
		assert(MoveCheck.near(s, 14, 1, 0) and not MoveCheck.near(s, 200, 0, 0) and not MoveCheck.near(s, NAN, 0, 0))
	end,
	["the longest dash of a skill fits the grant, and an unused one runs out"] = function()
		for id, move in Moves do
			assert((move.dash or 0) <= 40, `{id} dashes {move.dash}`)
			assert(Combat.cancel(id) > 0)
		end
		local s = MoveCheck.new()
		MoveCheck.rebase(s, 0, 0, 0, 0, 0)
		for i = 1, 20 do
			MoveCheck.grant(s, 40, 1, 0, "skill")
			MoveCheck.step(s, 0, 0, 0, 1, true, 0.1, i * TICK)
		end
		local back = false
		for i = 1, 60 do
			back = back or not MoveCheck.step(s, 150, 0, 0, 1, true, 0.1, 2 + i * TICK)
		end
		assert(back and s.x == 0, "too late")
	end,
	["the line in the log says when, where, how fast, what he had and why"] = function()
		local s = MoveCheck.new()
		MoveCheck.rebase(s, 0, 3, 0, 0, 0)
		local line = nil
		for i = 1, 240 do
			local now = i * TICK
			if i == 100 then
				MoveCheck.move(s, "dash", now)
			end
			if not MoveCheck.step(s, if i > 120 then 200 else 0, 3, 0, 1, true, 0.1, now) then
				line = line or s.why
			end
		end
		assert(line)
		for _, part in { "too far", "200.0, 3.0, 0.0", "0.0, 3.0, 0.0", "studs/s", "allowed", "dash 18", "ping 100 ms" } do
			assert(string.find(line :: string, part, 1, true), `{part} is not in: {line}`)
		end
	end,
	["nobody gets higher than one go without ground, whatever he says he does"] = function()
		local function climbs(speed: number, says: { string }, ping: number): number
			local s = MoveCheck.new()
			MoveCheck.rebase(s, 0, 0, 0, 0, 0)
			local y, now, highest = 0, 0, 0
			while now < 60 do
				now += TICK
				for _, name in says do
					MoveCheck.move(s, name, now)
				end
				if #says > 0 then
					MoveCheck.grant(s, 16, 1, now, "swing")
				end
				y += speed * TICK
				if not MoveCheck.step(s, 0, y, 0, 1, y < 2, ping, now) then
					y = s.y
				end
				-- right after he was put back his place is not believed, only looked at
				highest = math.max(highest, s.y)
			end
			return highest
		end
		for _, ping in { 0.01, 0.2 } do
			for _, speed in { 5, 20, 39, 60, 200 } do
				-- the last step on the ground and what he gets to before it is noticed come on top
				local over = speed * 0.5 + 3
				local plain = climbs(speed, {}, ping)
				assert(plain <= MoveCheck.RISE + over, `{speed} studs/s up: {plain}`)
				local most = MoveCheck.RISE + MoveCheck.LIFT + over
				for _, says in { { "flip" }, { "wall", "flip", "wall_up", "mantle", "push_off", "vault_l", "dash" } } do
					local got = climbs(speed, says, ping)
					assert(got <= most, `{speed} studs/s up saying {says[1]}: {got}`)
				end
			end
		end
	end,
	["being put back for being too fast gives no new height"] = function()
		local s = MoveCheck.new()
		MoveCheck.rebase(s, 0, 0, 0, 0, 0)
		local x, y, now, highest = 0, 0, 0, 0
		while now < 60 do
			now += TICK
			x, y = x + 90 * TICK, y + 20 * TICK
			if MoveCheck.step(s, x, y, 0, 1, y < 2, 0.05, now) then
				highest = math.max(highest, y)
			else
				x, y = s.x :: number, s.y
			end
		end
		assert(highest <= MoveCheck.RISE + MoveCheck.LIFT + 9, `{highest}`)
	end,
	["ladders and water carry a body like ground"] = function()
		local source = fs.readFile("src/server/Services/MoveGuard.luau")
		assert(string.find(source, "or onLadder(at) or Walls.sunk(at)", 1, true))
	end,
	["a flip counts once before he stands again, and again after a wall"] = function()
		local s = MoveCheck.new()
		MoveCheck.rebase(s, 0, 0, 0, 0, 0)
		MoveCheck.step(s, 0, 0, 0, 1, true, 0, 1)
		local function flips(): number
			local count = 0
			for _, grant in s.grants do
				count += if grant.why == "flip" then 1 else 0
			end
			return count
		end
		MoveCheck.move(s, "flip", 1)
		MoveCheck.move(s, "flip", 1.5)
		assert(flips() == 1)
		MoveCheck.move(s, "wall", 1.8)
		MoveCheck.move(s, "flip", 2)
		assert(flips() == 2)
		MoveCheck.step(s, 0, 0, 0, 1, true, 0, 2.2)
		MoveCheck.move(s, "flip", 2.4)
		assert(flips() == 3)
	end,
	["bobbing in the air, a long ladder and a jump with everything in it stay free"] = function()
		honest("bobbing", function()
			local b = Sim.body()
			b.air = true
			Sim.go(b, 60, function()
				return 0
			end, function(t)
				return 8 * math.cos(t * 3)
			end)
			return b
		end)
		honest("a ladder", function()
			local b = Sim.body()
			Sim.go(b, 1.7, function()
				return 0
			end, function()
				return 20
			end)
			Sim.run(b, 2)
			return b
		end)
		honest("jump, double jump, wall, kick, double jump", function()
			local b = Sim.body(1.3)
			Sim.run(b, 1)
			for _ = 1, 4 do
				Sim.jump(b, 50, 0.25)
				Sim.say(b, "move", "flip")
				Sim.jump(b, 62, 0.3)
				Sim.wall(b, 0.5)
				Sim.say(b, "move", "flip")
				Sim.jump(b, 62, 0.3)
				Sim.jump(b, -20, 0.6)
				Sim.land(b)
				Sim.run(b, 0.3)
			end
			return b
		end)
	end,
	["two jumps, a run up a wall and over its edge at every turn"] = function()
		honest("up walls", function()
			local b = Sim.body(1.3)
			for _ = 1, 6 do
				Sim.run(b, 0.8)
				Sim.up(b)
				Sim.run(b, 0.8)
			end
			return b
		end)
	end,
}
