local fs = require("@lune/fs")
local Boss = require("../src/shared/Rules/Boss")
local Bosses = require("../src/shared/Data/Bosses")
local Enemy = require("../src/shared/Rules/Enemy")
local Footing = require("../src/shared/Rules/Footing")
local Mobs = require("../src/shared/Data/Mobs")

local FRAME = 1 / 60

-- lands: heights along x
local function cliff(from: number, deep: number, slope: number)
	return function(x: number): number
		return -math.clamp((x - from) * math.tan(math.rad(slope)), 0, deep)
	end
end
local function hill(from: number, high: number, slope: number)
	local down = cliff(from, high, slope)
	return function(x: number): number
		return -down(x)
	end
end
local function wall(from: number, high: number)
	return function(x: number): number
		return if x >= from then high else 0
	end
end
local function stairs(rise: number, run: number)
	return function(x: number): number
		return math.max(0, math.floor((x - 10) / run) * rise)
	end
end

local function room(land, x: number, way: number, distance: number, up: number): number
	return Footing.clear(function(at)
		return land(x + way * at), false
	end, land(x), distance, up)
end

-- one enemy at home in 0, 0 after somebody who stands still at x. The way MobService does it
local function chase(kind: string, land, x: number, seconds: number)
	local b = Enemy.new(kind, 1, 0, 0, 0)
	b.hurt = true
	local up = Footing.up(b.data.stand)
	local s: any = {
		target = { x = x, z = 0, seen = true },
		ask = function()
			return true
		end,
		room = function(wx, _, distance)
			return room(land, b.x, if wx < 0 then -1 else 1, distance, up)
		end,
		roll = function()
			return 0.5
		end,
		slow = 0,
		pushX = 0,
		pushZ = 0,
	}
	local now, furthest, lowest, left, refused = 0, 0, 0, nil, false
	for frame = 1, math.round(seconds / FRAME) do
		now += FRAME
		local px, pz = b.x, b.z
		Enemy.step(b, s, now, FRAME)
		local way = if b.x < px then -1 else 1
		if b.x ~= px and Footing.edge(function(at)
			return land(px + way * at)
		end, up) then
			refused = refused or b.x > px
			b.x, b.z = px, pz
		end
		furthest, lowest = math.max(furthest, b.x), math.min(lowest, land(b.x))
		if frame % 9 == 0 then
			local out = Enemy.outOfReach(b.data, math.abs(x - b.x), land(x) - land(b.x))
			if Enemy.waits(b, out and refused, now) then
				left, s.target = now, nil
			end
			refused = false
		end
	end
	return b, furthest, lowest, left
end

local WALKERS = { "slime", "boar", "wolf", "oni", "wendigo" }

return {
	["nobody walks, pounces or charges off a drop, however smooth the cliff"] = function()
		for _, kind in WALKERS do
			for _, slope in { 62, 70, 80, 89.9 } do
				local b, furthest, lowest, left = chase(kind, cliff(20, 40, slope), 42, 30)
				assert(lowest > -0.01, `{kind} went {lowest} down a cliff of {slope} degrees`)
				assert(furthest <= 20, `{kind} went {furthest}`)
				assert(left and left > Enemy.SHORE, `{kind} waits for ever`)
				assert(b.state == "idle" and math.abs(b.x) < 12, `{kind} is not home: {b.state} at {b.x}`)
			end
		end
	end,
	["nobody walks up a wall or a steep rock"] = function()
		for _, kind in WALKERS do
			for _, land in { wall(20, 12), wall(20, 3), hill(20, 12, 70) } do
				local up = Footing.up(Mobs[kind].stand)
				if land(30) > up then
					local _, furthest = chase(kind, land, 42, 20)
					assert(furthest <= 21, `{kind} climbed to {land(furthest)}`)
				end
			end
		end
	end,
	["hills, stairs, kerbs and gaps between planks stop nobody"] = function()
		local lands = {
			fall = cliff(10, 30, 50),
			rise = hill(10, 30, 50),
			stairs = stairs(1, 1),
			steep = stairs(1.5, 1.5),
			down = function(x)
				return -stairs(1, 1)(x)
			end,
			kerb = wall(20, 1.8),
			ledge = wall(20, -3.5),
			planks = function(x)
				return if x % 3 < 0.4 then -30 else 0
			end,
		}
		for name, land in lands do
			for start = 0, 3, 0.1 do
				local from = start + 0.45
				local far = if land(from) == -30 then 40 else room(land, from, 1, 40, Footing.UP)
				assert(far == 40, `{name} stops it after {far} from {start}`)
			end
			for x = 0.5, 40, 0.05 do
				if land(x) > -30 or name ~= "planks" then
					-- back up a drop of three and a half is a wall
					for _, way in if name == "ledge" then { 1 } else { -1, 1 } do
						assert(not Footing.edge(function(at)
							return land(x + way * at)
						end, Footing.UP), `{name} at {x}`)
					end
				end
			end
		end
	end,
	["a leap ends where it could have walked, never past the edge"] = function()
		for edge = 5, 25, 0.13 do
			for _, land in { cliff(edge, 40, 89.9), cliff(edge, 40, 65), wall(edge, 9) } do
				local far = room(land, 0, 1, 30, Footing.UP)
				assert(far < edge and far > edge - 6, `{far} of {edge}`)
				assert(far == 0 or not Footing.edge(function(at)
					return land(far + at)
				end, Footing.UP), `it lands at {far} where it may not walk, edge {edge}`)
			end
		end
		assert(room(function()
			return 0 / 0
		end, 0, 1, 10, 2) == 0)
	end,
	["who stands on a pillar over its head is out of reach, who jumps or stands on a step is not"] = function()
		for kind, data in Mobs do
			if not data.boss then
				assert(not Enemy.outOfReach(data, 3, 0), kind)
				assert(not Enemy.outOfReach(data, 3, 2), `{kind} and a step`)
				assert(Enemy.outOfReach(data, Enemy.arm(data) + 1, 0), kind)
				assert(Enemy.outOfReach(data, 3, 20), `{kind} and a pillar`)
				assert(Enemy.outOfReach(data, 0 / 0, 0), kind)
			end
		end
		assert(not Enemy.outOfReach(Mobs.spitter, 30, 20), "a shot flies up")
	end,
	["cut off for half a second, and blows from there count for nothing"] = function()
		local b = Enemy.new("wolf", 1, 0, 0, 0)
		b.state = "chase"
		assert(not Enemy.severed(b, 10))
		Enemy.waits(b, true, 10)
		assert(not Enemy.severed(b, 10.2), "it may only be waiting for its path")
		assert(Enemy.severed(b, 10.6))
		Enemy.waits(b, false, 10.7)
		assert(not Enemy.severed(b, 10.8), "he came down")
	end,
	["a big blow stops at the next phase, the last phase can be ended"] = function()
		for kind, spec in Bosses do
			local f = Boss.new(spec, 60)
			local health, now, roars = 1000, 0, 0
			local crowd = { a = { far = 5, near = 5, alive = true } }
			Boss.step(f, crowd, false, true, 1, now)
			for i = 2, #spec.phases do
				health -= Boss.most(f, health, 1000, 1e9)
				assert(math.abs(health - spec.phases[i].from * 1000) < 1e-6, `{kind} is at {health}`)
				assert(Boss.gated(f, health, 1000) and Boss.most(f, health, 1000, 50) == 0)
				now += 0.15
				assert(table.find(Boss.step(f, crowd, true, true, health / 1000, now), "phase"), kind)
				roars += 1
				assert(f.phase == i and not Boss.gated(f, health, 1000))
			end
			assert(roars == #spec.phases - 1)
			assert(Boss.most(f, health, 1000, 1e9) == health, `{kind} cannot be killed`)
		end
	end,
	["the gate holds when players come and go, and small blows are not touched"] = function()
		local f = Boss.new(Bosses.thorn_golem, 72)
		assert(Boss.most(f, 1000, 1000, 40) == 40)
		for _, max in { 3333, 5661, 7989.3, 12345.678 } do
			local health = max
			health -= Boss.most(f, health, max, max)
			assert(health / max <= 0.65 + 1e-6, "the phase would never begin")
			assert(Boss.gated(f, health, max))
			-- Roblox keeps health in 32 bits
			local rounded = string.unpack("f", string.pack("f", health)) / string.unpack("f", string.pack("f", max))
			local g = Boss.new(Bosses.thorn_golem, 72)
			local crowd = { a = { far = 5, near = 5, alive = true } }
			Boss.step(g, crowd, false, true, 1, 0)
			assert(table.find(Boss.step(g, crowd, true, true, rounded, 0.2), "phase"), `stuck at {rounded}`)
		end
	end,
	["a boss that walked home is whole again: first phase, one player's strength, no old attack"] = function()
		for kind, spec in Bosses do
			local f = Boss.new(spec, 60)
			local b = Enemy.new(kind, 1, 0, 0, 0)
			b.bound = 50
			local two = { a = { far = 5, near = 5, alive = true }, b = { far = 9, near = 9, alive = true } }
			Boss.step(f, two, false, true, 1, 0)
			Boss.step(f, two, false, true, 0.3, 1)
			assert(f.phase == 2 and f.count == 2)
			b.x, b.state, b.next, b.poise, b.falls, b.hurt = 40, "kneel", spec.phases[2].opens, 50, 3, true
			local dead = { a = { far = 5, near = 5, alive = false } }
			local now, reset = 1, false
			while now < 12 and not reset do
				now += 0.15
				reset = table.find(Boss.step(f, dead, true, true, 0.3, now), "reset") ~= nil
			end
			assert(reset and now > 1 + Boss.EMPTY and now < 1.4 + Boss.EMPTY, `{kind} at {now}`)
			Enemy.goHome(b, now)
			local healed = false
			for _ = 1, 60 * 20 do
				now += FRAME
				for _, event in Enemy.step(b, { slow = 0, pushX = 0, pushZ = 0, roll = math.random } :: any, now, FRAME) do
					healed = healed or event.type == "heal"
				end
				if not healed then
					assert(Enemy.immune(b), "struck on its way home")
				end
			end
			assert(healed and b.state == "idle" and b.poise == 0 and b.falls == 0 and not b.next and not b.hurt)
			Boss.rest(f)
			assert(f.phase == 1 and f.count == 1 and f.stage == "asleep" and not next(f.people))
		end
	end,
	-- the engine side cannot run here, so these only read the source
	["MobService: names who struck, keeps to the edge, gates the damage, clears what a boss called"] = function()
		local source = fs.readFile("src/server/Services/MobService.luau")
		local function before(first: string, second: string)
			local a = string.find(source, first, 1, true)
			local b = a and string.find(source, second, a, true)
			assert(a and b and b - a < 1500, `{first} ... {second}`)
		end
		before('player:SetAttribute("HurtBy", mob.brain.kind)', "victim.hum:TakeDamage(")
		-- a fall long after a fight is nobody's work
		before("struck[player] = at", 'player:SetAttribute("HurtBy", nil)')
		before("Walls.edge(", "b.x, b.z = x, z")
		before("Boss.most(", "hum:TakeDamage(")
		before('event == "reset"', "dismiss(mob, gone)")
		-- taken away by the lab, its helpers and patches go as well
		before("mob.slot > field.count", "dismiss(mob, die)")
		assert(string.find(source, 'MoveGuard.grant(player, 20, 1.5, "blow")', 1, true))
		assert(string.find(fs.readFile("src/server/Services/Walls.luau"), "Footing.clear(", 1, true))
	end,
	["whoever comes late reads the bar from the boss itself, not from what was sent before"] = function()
		local server = fs.readFile("src/server/Services/MobService.luau")
		local client = fs.readFile("src/client/BossFeed.luau")
		for _, name in { "BossStage", "BossPhase", "BossPlayers", "BossMarks", "BossMiddle", "BossArena" } do
			assert(string.find(server, `SetAttribute("{name}"`, 1, true), name)
			assert(string.find(client, `GetAttribute("{name}")`, 1, true), name)
		end
		-- the count of perfect guards is each player's own
		assert(string.find(server, 'SetAttribute("Parry" ..', 1, true))
		assert(string.find(client, 'GetAttribute("Parry" ..', 1, true))
		assert(not string.find(client, "OnClientEvent", 1, true))
	end,
}
