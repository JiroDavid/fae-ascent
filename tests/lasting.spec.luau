local Boons = require("../src/shared/Data/Boons")
local Items = require("../src/shared/Data/Items")
local Boon = require("../src/shared/Rules/Boon")
local Lasting = require("../src/shared/Rules/Lasting")
local Progression = require("../src/shared/Rules/Progression")

local function none()
	return nil
end
local function reader(values)
	return function(name)
		return values[name]
	end
end

return {
	["nothing lasting shows nothing, before the profile is there too"] = function()
		assert(#Lasting.list(nil, none, none, 100) == 0)
		assert(#Lasting.list(Progression.newProfile(), none, none, 100) == 0)
	end,
	["a drink shows its item, its words and the enemies that are left, and goes with the last one"] = function()
		for id, boon in Boons do
			local p = Progression.newProfile()
			assert(Boon.take(p, id))
			for left = boon.kills, 1, -1 do
				local list = Lasting.list(p, none, none, 100)
				assert(#list == 1 and list[1].left == tostring(left), `{id}: {left}`)
				assert(string.find(list[1].words, boon.words, 1, true), id)
				assert(not list[1].item or Items[list[1].item].boon == id, id)
				Boon.kill(p, "nobody")
			end
			assert(#Lasting.list(p, none, none, 100) == 0, id)
		end
	end,
	["what runs out goes, the rest counts down in seconds"] = function()
		local body = reader({
			S_damage = 0.2,
			S_damage_until = 106.2,
			S_speed = 0.3,
			S_speed_until = 99,
			S_slow = 0.4,
			S_slow_until = 200,
			Shield = 41.5,
			ShieldUntil = 103,
		})
		local list = Lasting.list(nil, body, reader({ GuardUntil = 104 }), 100)
		assert(#list == 3)
		assert(list[1].id == "damage" and list[1].left == "7s" and list[1].words == "20% more damage")
		assert(list[2].id == "guard" and list[2].left == "4s")
		assert(list[3].id == "shield" and string.find(list[3].words, "42", 1, true))
		assert(#Lasting.list(nil, body, reader({ GuardUntil = 104 }), 300) == 0)
	end,
}
