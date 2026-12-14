--!strict
local Mobs = require("../Data/Mobs")
local Inventory = require("./Inventory")
local Progression = require("./Progression")
local Quest = require("./Quest")

local Reward = {}

-- returns how many levels were gained
function Reward.kill(p: Progression.Profile, mobId: string): number
	local mob = Mobs[mobId]
	if not mob then
		return 0
	end
	p.coins += mob.coins
	Inventory.add(p, mob.drop, 1)
	Quest.record(p, { kind = "kill", target = mobId })
	return Progression.addXp(p, mob.xp)
end

return Reward
