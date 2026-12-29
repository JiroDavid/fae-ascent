local fs = require("@lune/fs")
local Limits = require("../src/shared/Rules/Limits")

return {
	["a flood of requests is cut to the limit, each remote on its own"] = function()
		for name, rule in Limits.RULES do
			local book, passed = {}, 0
			for i = 0, 499 do
				if Limits.allow(book, name, i * 0.002) then
					passed += 1
				end
			end
			assert(passed == rule[1], `{name} let {passed} of 500 through`)
			assert(Limits.allow(book, name, 5), `{name} never opens again`)
		end
	end,
	["nobody who plays normally ever meets a limit"] = function()
		local book = {}
		for i = 0, 200 do
			assert(Limits.allow(book, "UseMove", i * 0.1) and Limits.allow(book, "Block", i * 0.1))
		end
		-- five oni that fall in the same moment
		for _ = 1, 40 do
			assert(Limits.allow(book, "CollectOrb", 100))
		end
	end,
	["every remote of the fight asks for its limit"] = function()
		local source = fs.readFile("src/server/Services/CombatService.luau")
			.. fs.readFile("src/server/Services/MobService.luau")
		for name in Limits.RULES do
			assert(string.find(source, `allow%(%w+, "{name}"`), `{name} has no limit on the server`)
		end
	end,
}
