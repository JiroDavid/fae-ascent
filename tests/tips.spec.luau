local Progression = require("../src/shared/Rules/Progression")
local Tips = require("../src/shared/Rules/Tips")

local STEPS: { (any) -> () } = {
	function(p)
		p.weapon.id = ""
	end,
	function(p)
		p.quests.active.first_blade = 0
	end,
	function(p)
		p.quests.active.earn_supper = 0
	end,
	function(p)
		p.quests.done.sharper_edge = true
	end,
	function(p)
		p.quests.active.iron_over_wood = 1
	end,
	function(p)
		p.quests.active.first_crossing = 0
	end,
	function(p)
		p.quests.active.tusks_on_the_path = 0
	end,
}

return {
	["every tip names the control of the device in hand"] = function()
		local want = {
			keys = { "press T ", "Click to", "Hold T ", "Press Q or E", "with B ", "ferry", "Press U " },
			pad = {
				"press D-pad up",
				"Press R2",
				"Hold D-pad up",
				"Press X or Y",
				"with D-pad left",
				"ferry",
				"with D-pad right",
			},
			touch = { "tap", "sword button", "finger", "round button", "Tap the bag", "ferry", "from the menu" },
		}
		for device, words in want do
			for i, step in STEPS do
				local p = Progression.newProfile()
				p.weapon.id = "training_greatsword"
				step(p)
				local tip = Tips.current(p, device :: any) or ""
				assert(string.find(tip, words[i], 1, true), `{device} {i}: {tip}`)
				assert(not string.find(tip, "Combo", 1, true), tip)
				if device == "touch" then
					assert(not string.find(tip, "[Pp]ress ") and not string.find(tip, "Click", 1, true), tip)
				end
			end
		end
	end,
	["tips follow what the player is doing"] = function()
		local p = Progression.newProfile()
		assert(string.find(Tips.current(p) or "", "Pip", 1, true))
		p.weapon.id = "training_greatsword"
		p.quests.active.first_blade = 0
		assert(string.find(Tips.current(p) or "", "attack", 1, true))
		p.quests.active.first_blade = 3
		assert(Tips.current(p) == nil)
		p.quests.active = { earn_supper = 0 }
		assert(string.find(Tips.current(p) or "", "Hold", 1, true))
	end,
}
