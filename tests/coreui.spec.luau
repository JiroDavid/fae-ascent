local CoreUi = require("../src/shared/Rules/CoreUi")

local function stage(list: boolean, chat: boolean)
	local on = { PlayerList = list, Chat = chat }
	local keeper = CoreUi.keeper(function(name)
		return on[name]
	end, function(name, value)
		on[name] = value
	end)
	return on, keeper
end

return {
	["an open window takes the player list and the chat away, closing brings them back"] = function()
		local on, keeper = stage(true, true)
		keeper.hold("window")
		assert(not on.PlayerList and not on.Chat)
		-- from one window to the next
		keeper.hold("window")
		assert(not on.PlayerList and not on.Chat)
		keeper.release("window")
		assert(on.PlayerList and on.Chat)
	end,
	["what was off before stays off"] = function()
		local on, keeper = stage(false, true)
		keeper.hold("window")
		keeper.hold("window")
		keeper.release("window")
		assert(not on.PlayerList and on.Chat)
	end,
	["they wait for the last one who holds the screen"] = function()
		local on, keeper = stage(true, true)
		keeper.hold("window")
		keeper.hold("ferry")
		keeper.release("window")
		assert(not on.PlayerList and not on.Chat)
		keeper.release("ferry")
		assert(on.PlayerList and on.Chat)
	end,
	["letting go without holding changes nothing"] = function()
		local on, keeper = stage(true, false)
		keeper.release("window")
		assert(on.PlayerList and not on.Chat)
		keeper.hold("ferry")
		keeper.release("window")
		assert(not on.PlayerList)
	end,
	["what never shows is not brought back by a window"] = function()
		for _, name in CoreUi.NEVER do
			assert(not table.find(CoreUi.COVERING, name), name)
		end
	end,
}
