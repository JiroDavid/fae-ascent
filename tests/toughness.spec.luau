-- how long enemies last and how fast they kill somebody who only stands there, and what a blow does to their place
local Balance = require("../src/shared/Rules/Balance")
local Enemy = require("../src/shared/Rules/Enemy")
local Mobs = require("../src/shared/Data/Mobs")
local Turns = require("../src/shared/Rules/Turns")
local Difficulty = require("../tools/difficulty")

local FRAME = 1 / 60

-- damage a second for somebody who stands in the middle of so many and does nothing
local function standing(kind: string, count: number): number
	math.randomseed(3)
	local book, pack, struck, now, total = {}, {}, {}, 0, 0
	for i = 1, count do
		local a = i / count * 2 * math.pi
		pack[i] = Enemy.new(kind, i, math.cos(a) * 14, math.sin(a) * 14, 0)
	end
	for _ = 1, 60 * 90 do
		now += FRAME
		for i, b in pack do
			local was = b.attack
			local events = Enemy.step(
				b,
				{
					target = { x = 0, z = 0, seen = true },
					room = function(_, _, d)
						return d
					end,
					roll = math.random,
					slow = 0,
					pushX = 0,
					pushZ = 0,
					ask = function(blow, attack)
						return Turns.ask(book, "p", i, Turns.class(attack), blow, now)
					end,
				} :: any,
				now,
				FRAME
			)
			if b.attack ~= was then
				struck[i] = nil
			end
			Enemy.apart(b, 0, 0, FRAME)
			local attack = b.attack and b.data.attacks[b.attack]
			for _, event in if attack then events else {} do
				if
					event.type == "shoot" or (event.type == "hit" and Enemy.inShape(attack.shape, b.yaw, -b.x, -b.z, 1))
				then
					total += attack.damage
				elseif
					event.type == "sweep"
					and not struck[i]
					and b.x ^ 2 + b.z ^ 2 < (attack.sweep.radius + 1) ^ 2
				then
					struck[i] = true
					total += attack.damage
				end
			end
			if not Enemy.attacking(b) then
				Turns.done(book, i)
			end
		end
	end
	return total / 90 * Mobs[kind].damage
end

return {
	["health fits the time a kind should last"] = function()
		for kind, mob in Mobs do
			local wanted = Balance.health(kind)
			assert(math.abs(mob.health / wanted - 1) < 0.12, `{kind} has {mob.health}, {wanted} would fit`)
		end
	end,
	["who ignores every warning falls, but not before he can learn from it"] = function()
		for kind, mob in Mobs do
			if mob.boss then
				continue
			end
			-- in the armour of its level
			local health = Difficulty.of(kind).life
			local one, four = health / standing(kind, 1), health / standing(kind, 4)
			assert(one > 12 and one < 60, `{kind} alone kills in {one} seconds`)
			assert(four > 4.5 and four < 26, `four {kind} kill in {four} seconds`)
		end
	end,
	["a blow that takes most of its health throws an enemy further"] = function()
		local function moved(share: number): number
			local b = Enemy.new("slime", 1, 0, 0, 0)
			Enemy.hit(b, "heavy", 0, 5, 10, share)
			assert(b.slide, "it does not move")
			return math.abs(b.slide.z) * b.slide.left
		end
		assert(moved(0.9) > moved(0.1) * 1.8 and moved(0.1) > 1, `{moved(0.1)} and {moved(0.9)}`)
	end,
	["nobody ends inside of a player: charges run past, leaps stop short"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				if not attack.travel or mob.boss then
					continue
				end
				for _, away in { attack.from + 1, (attack.from + attack.to) / 2 } do
					local b = Enemy.new(kind, 1, 0, 0, 0)
					b.hurt = true
					for other in mob.attacks do
						b.ready[other] = if other == id then 0 else math.huge
					end
					local now = 0
					for _ = 1, 60 * 5 do
						now += FRAME
						Enemy.step(
							b,
							{
								target = { x = 0, z = -away, seen = true },
								ask = function()
									return true
								end,
								room = function(_, _, d)
									return d
								end,
								roll = function()
									return 0.5
								end,
								slow = 0,
								pushX = 0,
								pushZ = 0,
							} :: any,
							now,
							FRAME
						)
						Enemy.apart(b, 0, -away, FRAME)
						if b.state == "recover" then
							break
						end
					end
					assert(b.state == "recover", `{kind} {id} never happened`)
					local far = math.sqrt(b.x ^ 2 + (b.z + away) ^ 2)
					assert(far >= Enemy.gap(mob) - 0.6, `{kind} {id} ends {far} from him`)
				end
			end
		end
	end,
	["enemies who walk make room for one another, one that strikes keeps its place"] = function()
		local pack = {}
		for i = 1, 6 do
			pack[i] = Enemy.new("oni", i, 0, 0, 0)
			pack[i].state = "chase"
		end
		for _ = 1, 120 do
			for _, b in pack do
				for _, other in pack do
					Enemy.elbow(b, other, FRAME)
				end
			end
		end
		for i, b in pack do
			for j = i + 1, 6 do
				local other = pack[j]
				local far = math.sqrt((b.x - other.x) ^ 2 + (b.z - other.z) ^ 2)
				assert(far > b.data.radius * 1.6, `{i} and {j} stand {far} from each other`)
			end
		end
		local striker, walker = pack[1], pack[2]
		striker.attack = "slam"
		striker.x, striker.z, walker.x, walker.z = 0, 0, 0.5, 0
		for _ = 1, 60 do
			Enemy.elbow(striker, walker, FRAME)
			Enemy.elbow(walker, striker, FRAME)
		end
		assert(striker.x == 0 and walker.x > striker.data.radius * 1.6, `the walker ends at {walker.x}`)
	end,
}
