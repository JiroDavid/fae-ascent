--!strict
-- how well known somebody is. It is worked out from the finished jobs in the save, so there is nothing extra to keep
local Fames = require("../Data/Fames")
local Mobs = require("../Data/Mobs")
local Quests = require("../Data/Quests")
local Progression = require("./Progression")

local Fame = {}

-- the tier at which the counter without a sign opens (Shops.market)
Fame.MARKET = 4

-- what one job adds
function Fame.worth(id: string): number
	local quest = Quests[id]
	if not quest then
		return 0
	end
	if quest.line == "race" then
		return if string.sub(id, -2) == "_5" then Fames.TRIAL else Fames.RACE
	elseif quest.line then
		return Fames.SIDE
	end
	for target in quest.targets do
		local mob = Mobs[target]
		if quest.kind == "kill" and mob and mob.boss then
			return Fames.STORY + Fames.BOSS
		end
	end
	return Fames.STORY
end

function Fame.of(p: Progression.Profile): number
	local sum = 0
	for id in p.quests.done do
		sum += Fame.worth(id)
	end
	return sum
end

function Fame.tier(fame: number): number
	local at = 1
	for i, tier in Fames.tiers do
		if fame >= tier.fame then
			at = i
		end
	end
	return at
end

-- a price for him, in whole coins and never in his disfavour by rounding
function Fame.price(p: Progression.Profile, price: number): number
	local off = Fames.tiers[Fame.tier(Fame.of(p))].off
	return math.max(1, math.ceil(price * (100 - off) / 100))
end

-- what somebody in the street says about him, nil before he has done anything. roll is from 0 to below 1
function Fame.talk(p: Progression.Profile, roll: number): string?
	local lines: { string } = {}
	for _, deed in Fames.deeds do
		if p.quests.done[deed.quest] then
			lines = table.clone(deed.lines)
		end
	end
	if #lines == 0 then
		return nil
	end
	for _, line in Fames.tiers[Fame.tier(Fame.of(p))].lines do
		table.insert(lines, line)
	end
	return lines[math.floor(roll * #lines) + 1]
end

return Fame
