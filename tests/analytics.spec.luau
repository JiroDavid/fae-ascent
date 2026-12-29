-- the statistics are complete and say nothing about who somebody is. The services need the engine, so they are read
local fs = require("@lune/fs")
local FloorFunnel = require("../src/shared/Data/FloorFunnel")
local Funnel = require("../src/shared/Data/Funnel")
local Quest = require("../src/shared/Rules/Quest")

local FOLDER = "src/server/Services/"
local sources: { [string]: string } = {}
for _, file in fs.readDir(FOLDER) do
	if string.sub(file, -5) == ".luau" then
		sources[file] = fs.readFile(FOLDER .. file)
	end
end

-- every call of AnalyticsLog with all of its arguments
local function calls(): { { file: string, name: string, text: string } }
	local out = {}
	for file, source in sources do
		for name, text in string.gmatch(source, "AnalyticsLog%.(%w+)(%b())") do
			table.insert(out, { file = file, name = name, text = text })
		end
	end
	return out
end

local function sent(name: string, words: string): boolean
	for _, call in calls() do
		if call.name == name and string.find(call.text, words, 1, true) then
			return true
		end
	end
	return false
end

return {
	["every first step is counted somewhere"] = function()
		for _, step in Funnel do
			assert(sent("step", `"{step}"`), step)
		end
	end,
	["the floor is counted from the race to the last quest, taken and finished"] = function()
		assert(#FloorFunnel == 1 + 2 * #Quest.ORDER and #FloorFunnel <= 100)
		assert(FloorFunnel[#FloorFunnel] == "finish the_thorn_golem")
		assert(sent("floor", '"choose race"') and sent("floor", '"take " .. id') and sent("floor", '"finish " .. id'))
	end,
	["a fall says which enemy it was and at what level"] = function()
		assert(sent("event", '"Enemy - " .. cause('), "no enemy")
		assert(sent("event", "Level - "), "no level")
	end,
	["whoever moves coins in the save reports it"] = function()
		for file, source in sources do
			local moves = string.find(source, "%.coins [-+]=")
				or string.find(source, "Reward%.kill")
				or string.find(source, "Shop%.buy")
				or string.find(source, "Crafting%.craft")
				or string.find(source, "Quest%.turnIn")
				or string.find(source, "Drink%.pay")
			-- PlayerDataService only does it for the Studio test event
			if moves and file ~= "PlayerDataService.luau" then
				assert(string.find(source, "AnalyticsLog.coins(", 1, true), file)
			end
		end
	end,
	["no event carries a name, an id or anything somebody typed"] = function()
		for _, call in calls() do
			for _, word in { "UserId", "DisplayName", "player.Name", "Text", "Locale", "Position" } do
				assert(not string.find(call.text, word, 1, true), `{call.file}: {call.text}`)
			end
		end
		local log = sources["AnalyticsLog.luau"]
		for _, word in { "UserId", "DisplayName", "player.Name" } do
			assert(not string.find(log, word, 1, true), word)
		end
	end,
	["nothing goes past AnalyticsLog"] = function()
		for file, source in sources do
			assert(file == "AnalyticsLog.luau" or not string.find(source, '"AnalyticsService"', 1, true), file)
		end
	end,
}
