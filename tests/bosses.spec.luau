local Boss = require("../src/shared/Rules/Boss")
local Bosses = require("../src/shared/Data/Bosses")
local Enemy = require("../src/shared/Rules/Enemy")
local Hazard = require("../src/shared/Rules/Hazard")
local Map = require("../src/shared/Data/MapLayout")
local NewMobs = require("../src/shared/Data/NewMobs")
local Mobs = require("../src/shared/Data/Mobs")
local Turns = require("../src/shared/Rules/Turns")

local FRAME = 1 / 60

local function one(far: number, near: number?, alive: boolean?)
	return { far = far, near = near or far, alive = alive ~= false }
end

local function fight()
	return Boss.new(Bosses.bramble_witch, 56)
end

local function has(events, wanted: string): boolean
	return table.find(events, wanted) ~= nil
end

return {
	["every boss has a fight, an arena on the map and an answer to every attack"] = function()
		for kind, mob in Mobs do
			assert((mob.boss == true) == (Bosses[kind] ~= nil), kind)
		end
		for kind, spec in Bosses do
			local mob = Mobs[kind]
			-- a fight that is a row stands in the lab until it has its place on the map
			assert(
				(mob :: any).fight or Map.areas[Map.hunts[NewMobs.replaces[kind] or kind]].boss,
				`{kind} has no arena`
			)
			local answers, used = {}, {}
			for id, ask in spec.asks do
				assert(mob.attacks[id], `{kind} {id}`)
				assert(not answers[ask], `{ask} twice`)
				answers[ask] = true
			end
			local from = math.huge
			for i, phase in spec.phases do
				assert(phase.from < from, "phases go down")
				from = phase.from
				assert(i > 1 or phase.from == 1)
				for _, id in phase.attacks do
					assert(mob.attacks[id] and spec.asks[id], `{kind} {id}`)
					used[id] = true
				end
				assert(not phase.opens or table.find(phase.attacks, phase.opens), `{kind} opens with {phase.opens}`)
			end
			for id, attack in mob.attacks do
				assert(used[id] or (attack :: any).onlyAfter, `{kind} never uses {id}`)
			end
		end
	end,
	["it wakes for who comes close, not for who walks past the edge"] = function()
		local f = fight()
		assert(#Boss.step(f, { a = one(50, 45) }, false, true, 1, 1) == 0 and f.stage == "asleep")
		assert(#Boss.step(f, { a = one(70, 10) }, true, true, 1, 2) == 0, "outside of the arena")
		assert(#Boss.step(f, { a = one(20, 20, false) }, false, true, 1, 3) == 0, "the dead do not wake it")
		assert(has(Boss.step(f, { a = one(20) }, false, true, 1, 4), "wake") and f.stage == "on")
		local g = fight()
		assert(has(Boss.step(g, { a = one(50, 45) }, true, true, 1, 1), "wake"), "a shot from inside wakes it")
	end,
	["who can strike it can wake it, and the other way round"] = function()
		for _, far in { 0, 30, 55.9, 56, 56.1, 57, 59, 200, 0 / 0 } do
			for _, up in { -200, -45, -44, 0, 30, 44.9, 45, 60, 0 / 0 } do
				local f = fight()
				local counts = Boss.within(f, far, up)
				local wakes = has(Boss.step(f, if counts then { a = one(far) } else {}, true, true, 1, 1), "wake")
				assert(counts == wakes and counts == (far <= 56 and math.abs(up) < 45), `{far} away, {up} up`)
			end
		end
		local source = require("@lune/fs").readFile("src/server/Services/MobService.luau")
		local _, uses = string.gsub(source, "Boss%.within%(fight, far, ", "")
		assert(uses == 2, "blows and targets ask the same question")
		assert(not string.find(source, "fight.arena + 3", 1, true))
	end,
	["phases begin at their share, one after the other, never in the middle of a reaction"] = function()
		local f = Boss.new(Bosses.thorn_golem, 72)
		Boss.step(f, { a = one(10) }, false, true, 1, 0)
		assert(not has(Boss.step(f, { a = one(10) }, false, true, 0.7, 1), "phase"))
		assert(not has(Boss.step(f, { a = one(10) }, false, false, 0.2, 2), "phase"), "it kneels")
		assert(has(Boss.step(f, { a = one(10) }, false, true, 0.2, 3), "phase") and f.phase == 2, "none is left out")
		assert(has(Boss.step(f, { a = one(10) }, false, true, 0.2, 4), "phase") and f.phase == 3)
		assert(not has(Boss.step(f, { a = one(10) }, false, true, 0.01, 5), "phase"))
	end,
	["who joins late makes it stronger, who is gone for long does not count"] = function()
		local f = fight()
		assert(has(Boss.step(f, { a = one(10) }, false, true, 1, 0), "scale") and f.count == 1)
		assert(has(Boss.step(f, { a = one(10), b = one(12) }, false, true, 1, 1), "scale") and f.count == 2)
		-- b falls and comes back from the respawn: nothing changes meanwhile
		for t = 2, 15 do
			assert(not has(Boss.step(f, { a = one(10), b = one(300) }, false, true, 1, t), "scale"))
		end
		assert(not has(Boss.step(f, { a = one(10), b = one(12) }, false, true, 1, 16), "scale") and f.count == 2)
		local later = false
		for t = 17, 40 do
			later = later or has(Boss.step(f, { a = one(10) }, false, true, 1, t), "scale")
		end
		assert(later and f.count == 1)
		local h1, s1 = Boss.strength(1)
		local h4, s4 = Boss.strength(4)
		assert(h1 == 1 and s1 == 1 and h4 > 2.5 and h4 < 4 and s4 > 2.5)
		assert(Boss.strength(50) == Boss.strength(Boss.MOST))
	end,
	["it starts over when nobody stands inside, but not for a short step out"] = function()
		local f = fight()
		Boss.step(f, { a = one(10) }, false, true, 1, 0)
		assert(not has(Boss.step(f, { a = one(80) }, false, true, 0.4, 1), "reset"))
		assert(not has(Boss.step(f, { a = one(80) }, false, true, 0.4, 5), "reset"))
		Boss.step(f, { a = one(20) }, false, true, 0.4, 6)
		assert(not has(Boss.step(f, { a = one(80) }, false, true, 0.4, 8), "reset"), "the time starts again")
		-- one dead inside is nobody
		assert(has(Boss.step(f, { a = one(10, 10, false) }, false, true, 0.4, 14.1), "reset") and f.stage == "home")
		assert(#Boss.step(f, { a = one(10) }, true, true, 0.4, 15) == 0, "on its way home nobody wakes it")
		Boss.rest(f)
		assert(f.stage == "asleep" and f.phase == 1 and next(f.people) == nil)
		assert(has(Boss.step(f, { a = one(10) }, false, true, 1, 30), "wake"))
		-- everybody left the game
		assert(not has(Boss.step(f, {}, false, true, 1, 31), "reset"))
		assert(has(Boss.step(f, {}, false, true, 1, 40), "reset"))
	end,
	["it does not run after one player for ever"] = function()
		local f = fight()
		local crowd = { a = one(10), b = one(20) }
		Boss.step(f, crowd, false, true, 1, 0)
		assert(Boss.pick(f, crowd, 0) == "a" and Boss.pick(f, crowd, 5) == "a")
		assert(Boss.pick(f, crowd, 10) == "b")
		assert(Boss.pick(f, crowd, 12) == "b", "and it stays with the new one for a while")
		assert(Boss.pick(f, { a = one(10), b = one(20, 20, false) }, 13) == "a", "never after the dead")
		local alone = { a = one(10) }
		Boss.step(f, alone, false, true, 1, 14)
		for t = 14, 60 do
			assert(Boss.pick(f, alone, t) == "a", "alone he is always the one")
		end
	end,
	["paid is who did enough damage, or stayed and helped, once each"] = function()
		local f = fight()
		for t = 0, 60 do
			local crowd: { [string]: any } = { big = one(10), helper = one(12), idler = one(14) }
			if t > 52 then
				crowd.late = one(10)
			end
			Boss.step(f, crowd, false, true, 0.5, t)
		end
		local paid = Boss.credit(f, { "big" }, { big = 9000, helper = 40, late = 40 }, 60, function(who)
			return who
		end)
		assert(table.concat(paid, ",") == "big,helper", table.concat(paid, ","))
	end,
	["a boss stays in its arena, uses everything it has and never strikes from inside a player"] = function()
		for kind, spec in Bosses do
			for number, phase in spec.phases do
				math.randomseed(number)
				local b = Enemy.new(kind, 1, 0, 0, 0)
				local bound = 56 - b.data.radius
				b.bound, b.hurt, b.allowed, b.breath, b.next = bound, true, {}, phase.breath, phase.opens
				b.phase = number
				for _, id in phase.attacks do
					(b.allowed :: any)[id] = true
				end
				local used, first, now = {}, nil, 0
				local px, pz, goalX, goalZ, seenAt = 20, 0, 20, 0, 0
				for frame = 1, 60 * 240 do
					now += FRAME
					if frame % 120 == 0 then
						-- he runs about, sometimes to the very edge
						local a, far = math.random() * 6.28, math.random() * 54
						goalX, goalZ = math.cos(a) * far, math.sin(a) * far
					end
					local dx, dz = goalX - px, goalZ - pz
					local far = math.sqrt(dx * dx + dz * dz)
					if far > 0.5 then
						px, pz = px + dx / far * 18 * FRAME, pz + dz / far * 18 * FRAME
					end
					Enemy.step(
						b,
						{
							target = { x = px, z = pz, seen = true },
							ask = function()
								return true
							end,
							room = function(_, _, d)
								return d
							end,
							roll = math.random,
							slow = 0,
							pushX = 0,
							pushZ = 0,
						} :: any,
						now,
						FRAME
					)
					Enemy.apart(b, px, pz, FRAME)
					Enemy.keepIn(b)
					assert(b.x ^ 2 + b.z ^ 2 <= (bound + 0.01) ^ 2, `{kind} left its arena`)
					if b.attack then
						first = first or b.attack
						used[b.attack] = true
						seenAt = now
					end
					assert(now - seenAt < 9, `{kind} phase {number} does nothing for 9 seconds`)
				end
				assert(not phase.opens or first == phase.opens, `{kind} opens with {first}`)
				for _, id in phase.attacks do
					-- a row has many more, bossfight.spec counts its choices
					assert(used[id] or (b.data :: any).fight, `{kind} phase {number} never does {id} in four minutes`)
				end
			end
		end
	end,
	["every attack leaves the way out that it asks for"] = function()
		local witch, golem = Mobs.bramble_witch.attacks, Mobs.thorn_golem.attacks
		local function safe(attack, far: number, angle: number, turn: number?): boolean
			local a = math.rad(angle)
			return not Enemy.inShape(attack.shape, math.rad(turn or 0), -math.sin(a) * far, -math.cos(a) * far, 1)
		end
		assert(not safe(witch.lash, 15, 0) and not safe(witch.lash, 28, 0) and safe(witch.lash, 15, 14))
		assert(not safe(witch.fan, 15, 0) and not safe(witch.fan, 15, 36) and safe(witch.fan, 15, 18))
		assert(not safe(witch.coil, 15, 0) and safe(witch.coil, 6, 0) and safe(witch.coil, 27, 0))
		assert(safe(golem.sweep, 10, 180) and not safe(golem.sweep, 10, 0))
		for angle = 0, 359, 5 do
			local near = safe(golem.spines, 14, angle)
				or safe(golem.spines, 14, angle + 20)
				or safe(golem.spines, 14, angle - 20)
			assert(near, "a gap is never far")
		end
		assert(safe(golem.spines, 14, 30) and not safe(golem.spines, 14, 30, 30), "the second fan fills the first gaps")
	end,
	["nothing touches it while it roars or runs home, and a phase does not cut a finisher short"] = function()
		local b = Enemy.new("thorn_golem", 1, 0, 0, 0)
		Enemy.roar(b, 2, 1)
		assert(b.state == "roar" and Enemy.immune(b) and Enemy.hit(b, "slam", 5, 0, 1.5) == nil and b.poise == 0)
		Enemy.stun(b, 5, 1.6)
		Enemy.daze(b, 3, 1.6)
		assert(b.state == "roar")
		local c = Enemy.new("thorn_golem", 1, 0, 0, 0)
		c.state, c.holder = "pinned", "me"
		Enemy.roar(c, 2, 1)
		assert(c.state == "pinned")
	end,
	["its stance breaks faster through the open chest, and slower every time"] = function()
		local function blows(open: boolean, falls: number): number
			local b = Enemy.new("thorn_golem", 1, 0, 0, 0)
			b.falls = falls
			if open then
				b.state, b.attack = "telegraph", "heart"
			end
			for i = 1, 200 do
				if Enemy.hit(b, "heavy", 5, 0, 10 + i * 0.1) == "break" then
					return i
				end
			end
			return 200
		end
		assert(blows(true, 0) <= blows(false, 0) / 3, `{blows(true, 0)} against {blows(false, 0)}`)
		assert(blows(false, 3) > blows(false, 0) * 1.8)
	end,
	["an aimed shot brings an enemy to its knee once in a while, a boss never at once"] = function()
		local b = Enemy.new("oni", 1, 0, 0, 0)
		assert(Enemy.pierce(b, 1) and b.state == "kneel")
		assert(not Enemy.pierce(b, 1.5))
		b.state = "chase"
		assert(not Enemy.pierce(b, 12), "too soon")
		assert(Enemy.pierce(b, 1 + Enemy.PIERCED))
		local w = Enemy.new("bramble_witch", 1, 0, 0, 0)
		assert(Enemy.pierce(w, 1) and w.state ~= "kneel" and w.poise > 0)
		local before = w.poise
		assert(not Enemy.pierce(w, 3) and w.poise == before)
	end,
	["a common swing reaches a giant from beside it, but not from afar"] = function()
		local Combat = require("../src/shared/Rules/Combat")
		local golem = Mobs.thorn_golem
		local first = require("../src/shared/Data/KitIndex").kits.cindren.combo[1]
		local function reaches(away: number): boolean
			local x, y, z = Boss.surface(0, 3, away, golem.radius, golem.height)
			return Combat.hits(first, x, y - 3, z - away, 0)
		end
		local near, far = reaches(golem.radius + 3), reaches(golem.radius + 20)
		assert(near and not far)
	end,
	["patches lie in the arena and leave a way through, waves pass once"] = function()
		math.randomseed(4)
		local middle = { x = 100, z = -50 }
		for _ = 1, 30 do
			local spots = Hazard.scatter(12, 6.5, middle, 56, math.random)
			assert(#spots >= 8, `only {#spots}`)
			for i, a in spots do
				assert((a.x - 100) ^ 2 + (a.z + 50) ^ 2 <= 56 ^ 2)
				for j = i + 1, #spots do
					assert(math.sqrt((a.x - spots[j].x) ^ 2 + (a.z - spots[j].z) ^ 2) > 13 + 4.9, "no way between")
				end
			end
		end
		local under = Hazard.under({ { x = 100, z = -50 }, { x = 400, z = -50 } }, 1, 5, middle, 56, math.random)
		assert(#under == 2 and under[1].x == 100 and math.abs(under[2].x - 156) < 1e-6)
		local met = 0
		for i = 1, 200 do
			met += if Hazard.crossed(32, 60, (i - 1) * FRAME, i * FRAME, 20) then 1 else 0
		end
		assert(met == 1)
		assert(not Hazard.crossed(32, 60, 1.8, 3, 61))
	end,
	["a blow of a boss that lasts keeps others from striking in the middle of it"] = function()
		local book = {}
		assert(Turns.ask(book, "p", "boss", "heavy", 1, 0, 2.4))
		assert(not Turns.free(book, "p", "add", "light", 1.7, 0) and Turns.free(book, "p", "add", "light", 2.9, 0))
	end,
}
