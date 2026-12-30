-- the third attacks, what a hit does to a body of a player's size, and rolls that run out
local Dodge = require("../src/shared/Rules/Dodge")
local Enemy = require("../src/shared/Rules/Enemy")
local MobClip = require("../src/shared/Rules/MobClip")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local Mobs = require("../src/shared/Data/Mobs")
local Stamina = require("../src/shared/Rules/Stamina")

return {
	["every enemy has three attacks, and their warnings differ"] = function()
		for kind, mob in Mobs do
			local first = {}
			for _, attack in mob.attacks do
				table.insert(first, Enemy.firstBlow(attack))
			end
			table.sort(first)
			assert(#first >= 3, `{kind} has {#first} attacks`)
			assert(first[#first] - first[1] >= 0.35, `{kind} always warns about as long`)
		end
	end,
	["a borrowed clip lands its blows on the frame the enemy hurts"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				local borrow = attack.clip
				if not borrow then
					continue
				end
				local name = `{kind} {id}`
				local base = MobClipIndex.raw[kind][`attack_{borrow.of}`]
				assert(base and mob.attacks[borrow.of], `{name} borrows nothing`)
				local knots = borrow.knots
				assert(knots[1][1] == 0 and knots[1][2] == 0, `{name} start`)
				assert(math.abs(knots[#knots][1] - attack.duration) < 1e-6, `{name} end`)
				for i = 2, #knots do
					assert(knots[i][1] > knots[i - 1][1], `{name} knots out of order`)
					assert(knots[i][2] >= 0 and knots[i][2] <= base.length + 0.05, `{name} leaves the clip`)
				end
				for _, hit in attack.hits do
					local at = MobClip.warp(knots, hit)
					local lands = false
					for mark, moment in base.marks do
						lands = lands or (string.sub(mark, 1, 3) == "hit" and math.abs(moment - at) <= 1 / 30)
					end
					assert(lands, `{name} hurts at {hit} while the clip is at {at}`)
				end
			end
		end
		local knots = { { 0, 0 }, { 1, 0.5 }, { 2, 0.2 } }
		assert(MobClip.warp(knots, 0.5) == 0.25 and math.abs(MobClip.warp(knots, 1.5) - 0.35) < 1e-9)
		assert(MobClip.warp(knots, -1) == 0 and MobClip.warp(knots, 5) == 0.2)
	end,
	["a heavy blow slides a body of a player's size, even one that keeps its stance"] = function()
		local function slid(kind: string, react: string): number
			local b = Enemy.new(kind, 1, 0, 0, 0)
			b.guardTill = 100
			Enemy.hit(b, react, 0, 5, 1)
			return if b.slide then math.abs(b.slide.z) * b.slide.left / (1 - b.data.tough.pull) else 0
		end
		assert(math.abs(slid("wolf", "heavy") - Enemy.KNOCK.heavy) < 0.01, `{slid("wolf", "heavy")}`)
		assert(slid("wolf", "light") < 1)
		assert(slid("oni", "heavy") < Enemy.KNOCK.heavy * 0.6, "an oni is bigger than a player")
	end,
	["the last blow of a combo throws a small one down, not a big one, and not again at once"] = function()
		for kind, mob in Mobs do
			local b = Enemy.new(kind, 1, 0, 0, 0)
			b.guardTill = 100
			Enemy.hit(b, "light", 0, -5, 1, 0.05, true)
			assert((b.state == "launched") == Enemy.small(mob), `{kind} is {b.state}`)
		end
		assert(Enemy.small(Mobs.bandit) and Enemy.small(Mobs.wolf) and not Enemy.small(Mobs.oni))
		local b = Enemy.new("boar", 1, 0, 0, 0)
		-- the blows before it have already made it stagger
		Enemy.hit(b, "heavy", 0, -5, 1)
		Enemy.hit(b, "heavy", 0, -5, 1.2)
		assert(b.state == "stagger")
		assert(Enemy.hit(b, "light", 0, -5, 1.4, 0, true) == "break" and b.state == "launched")
		local started = b.start
		Enemy.hit(b, "light", 0, -5, 1.6, 0, true)
		assert(b.start == started, "thrown again while it flies")
		b.state, b.guardTill = "chase", 0
		Enemy.hit(b, "light", 0, -5, 1.4 + Enemy.FLOORED - 0.1, 0, true)
		assert(b.state ~= "launched", "floored again too soon")
		b.state = "chase"
		Enemy.hit(b, "light", 0, -5, 1.4 + Enemy.FLOORED + 0.1, 0, true)
		assert(b.state == "launched")
	end,
	["a combo that always ends in a knockdown still leaves it room to fight"] = function()
		for kind, mob in Mobs do
			if not Enemy.small(mob) then
				continue
			end
			local b = Enemy.new(kind, 1, 0, 0, 0)
			local held, frames, tick = 0, 0, 0
			local now = 0
			for _ = 1, 60 * 30 do
				now += 1 / 60
				Enemy.step(
					b,
					{
						target = { x = 0, z = -4, seen = true },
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
					1 / 60
				)
				frames += 1
				held += if Enemy.controlled(b) then 1 else 0
				if now // (1 / 3) ~= tick then
					tick = now // (1 / 3)
					Enemy.hit(b, "light", b.x, b.z - 4, now, 0, tick % 3 == 0)
				end
			end
			assert(held / frames < 0.72, `{kind} is held {held / frames} of the time`)
		end
	end,
	["a third roll in a row is the last until he stands a moment"] = function()
		local ledger, state, rolled = Stamina.new(), Dodge.new(), 0
		local now = 0
		while now < 6 do
			now += 1 / 60
			if Stamina.can(ledger, Dodge.COST, now) and Dodge.begin(state, now) then
				Stamina.spend(ledger, Dodge.COST, now)
				rolled += 1
			end
			if now < 2.3 then
				assert(rolled <= 3, `{rolled} rolls in {now} s`)
			end
		end
		assert(rolled >= 4, "it never comes back")
	end,
}
