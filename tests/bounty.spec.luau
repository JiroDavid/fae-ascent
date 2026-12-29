local Bounties = require("../src/shared/Data/Bounties")
local Bounty = require("../src/shared/Rules/Bounty")
local Mobs = require("../src/shared/Data/Mobs")
local Npcs = require("../src/shared/Data/Npcs")
local Progression = require("../src/shared/Rules/Progression")
local Quests = require("../src/shared/Data/Quests")

local DAY = 86400
-- a Tuesday
local NOW = 20816 * DAY + 3600

local function ready(level)
	local p = Progression.newProfile()
	p.level = level or 4
	p.quests.done = { first_blade = true, first_crossing = true }
	Bounty.refresh(p, NOW)
	return p
end

local function split(p)
	local daily, weekly = {}, {}
	for id in p.bounties.active do
		table.insert(if Bounties[id].weekly then weekly else daily, id)
	end
	table.sort(daily)
	return daily, weekly
end

return {
	["every bounty is complete, and no id is also a quest"] = function()
		for id, bounty in Bounties do
			assert(Npcs[bounty.npc] and not Quests[id] and bounty.count >= 1, id)
			assert(bounty.offer ~= "" and bounty.complete ~= "" and bounty.from <= bounty.to, id)
			for target in bounty.targets do
				assert(bounty.kind ~= "kill" or Mobs[target], `{id} {target}`)
			end
		end
	end,
	["three a day and one a week at every level, once Pip knows you"] = function()
		local p = Progression.newProfile()
		assert(not Bounty.refresh(p, NOW) and next(p.bounties.active) == nil)
		for _, level in { 1, 2, 3, 5, 8, 10, 40, 150 } do
			for day = 0, 20 do
				local q = Progression.newProfile()
				q.level, q.quests.done = level, { first_blade = true, first_crossing = true }
				assert(Bounty.refresh(q, NOW + day * DAY))
				local daily, weekly = split(q)
				assert(#daily == 3 and #weekly == 1, `level {level}: {#daily} {#weekly}`)
			end
		end
	end,
	["before the first crossing nobody gets work across the sea"] = function()
		for day = 0, 20 do
			local p = Progression.newProfile()
			p.level, p.quests.done.first_blade = 4, true
			Bounty.refresh(p, NOW + day * DAY)
			local daily = split(p)
			assert(#daily == 3, #daily)
			for _, id in daily do
				assert(Bounties[id].npc == "guide" or Bounties[id].npc == "cook", id)
			end
		end
	end,
	["the same day brings the same jobs, another day others"] = function()
		assert(table.concat((split(ready(5)))) == table.concat((split(ready(5)))))
		local seen = {}
		for day = 0, 9 do
			local p = Progression.newProfile()
			p.level, p.quests.done = 5, { first_blade = true, first_crossing = true }
			Bounty.refresh(p, NOW + day * DAY)
			seen[table.concat((split(p)))] = true
		end
		local different = 0
		for _ in seen do
			different += 1
		end
		assert(different >= 3, different)
	end,
	["a job counts, pays once and is not back before tomorrow"] = function()
		local p = ready()
		local id = split(p)[1]
		local bounty = Bounties[id]
		local target = next(bounty.targets)
		assert(not Bounty.turnIn(p, id, bounty.npc))
		for _ = 1, bounty.count + 3 do
			Bounty.record(p, { kind = bounty.kind, target = target })
		end
		assert(p.bounties.active[id] == bounty.count and not Bounty.turnIn(p, id, "nobody"))
		assert(Bounty.turnIn(p, id, bounty.npc) and p.coins == bounty.coins)
		assert(not Bounty.turnIn(p, id, bounty.npc) and p.coins == bounty.coins)
		assert(not Bounty.refresh(p, NOW + 60) and p.bounties.active[id] == nil and p.bounties.done[id])
		assert(Bounty.refresh(p, NOW + DAY) and #split(p) == 3 and not p.bounties.done[id])
	end,
	["a finished job waits to be handed in, a half done one makes room"] = function()
		local p = ready()
		local daily = split(p)
		p.bounties.active[daily[1]] = Bounties[daily[1]].count
		p.bounties.active[daily[2]] = 1
		Bounty.refresh(p, NOW + DAY)
		assert(p.bounties.active[daily[1]] == Bounties[daily[1]].count and #split(p) == 4)
		assert(Bounty.turnIn(p, daily[1], Bounties[daily[1]].npc))
	end,
	["the week changes on Monday and the clock never runs backwards"] = function()
		assert(Bounty.week(NOW) == Bounty.week(NOW + 5 * DAY) and Bounty.week(NOW + 6 * DAY) == Bounty.week(NOW) + 1)
		local p = ready()
		p.bounties.active.weekly_wilds = 30
		Bounty.refresh(p, NOW + 5 * DAY)
		assert(p.bounties.active.weekly_wilds == 30)
		assert(not Bounty.refresh(p, NOW - 9 * DAY))
		Bounty.refresh(p, NOW + 6 * DAY)
		assert(p.bounties.active.weekly_wilds == 0)
	end,
}
