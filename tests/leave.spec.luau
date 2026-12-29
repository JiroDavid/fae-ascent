local fs = require("@lune/fs")
local Ferry = require("../src/shared/Rules/Ferry")
local Leave = require("../src/shared/Rules/Leave")

local function state(change)
	local s = { far = 6, health = 100, most = 100, air = 0 }
	for key, value in change or {} do
		s[key] = value
	end
	return s
end
local function why(before, now)
	return Leave.why(before, now, Leave.limit(before.far))
end
local function client(name: string): string
	return fs.readFile(`src/client/{name}.luau`)
end
local function has(source: string, words: string): boolean
	return string.find(source, words, 1, true) ~= nil
end

return {
	["whoever stands at the counter keeps the window"] = function()
		assert(why(state(), state()) == nil)
		assert(why(state(), state({ far = Leave.FAR })) == nil)
		assert(why(state({ health = 60 }), state({ health = 80 })) == nil, "healing")
		assert(why(state(), state({ air = 0.4 })) == nil, "a kerb")
		assert(why(state(), state({ health = 80, most = 80 })) == nil, "other armour")
	end,
	["walking off, a blow, a fall and somebody gone close it"] = function()
		assert(why(state(), state({ far = 14.1 })) == "far")
		assert(why(state(), state({ health = 97 })) == "hit")
		assert(why(state(), state({ air = Leave.AIR })) == "fall")
		assert(why(state(), state({ health = 0 })) == "gone")
		local nobody = state()
		nobody.far = nil
		assert(why(state(), nobody) == "gone")
	end,
	["a counter lets go after 14 studs, the ferry later but before its own server does"] = function()
		assert(Leave.limit(nil) == 14 and Leave.limit(0) == 14 and Leave.limit(10) == 14, "people")
		local far = Leave.limit(Ferry.ASK)
		assert(far > Ferry.ASK and far <= Ferry.REACH, "the ferry")
	end,
	["only Screens says that a window is open, and always with true or false"] = function()
		for _, file in fs.readDir("src/client") do
			if string.find(file, "%.luau$") and file ~= "Screens.luau" then
				local source = fs.readFile("src/client/" .. file)
				assert(not has(source, 'SetAttribute("UIOpen"'), `{file} sets UIOpen past Screens`)
			end
		end
		local screens = client("Screens")
		assert(has(screens, 'SetAttribute("UIOpen", true)') and has(screens, 'SetAttribute("UIOpen", false)'))
	end,
	["every window of a person or a place says whose it is"] = function()
		for name, call in
			{
				["Quests.client"] = "Screens.show(c.sheet.window, false, whereIs(npc))",
				["FerryMenu"] = "Screens.show(sheet.window, false, Vector3.new(here.post[1]",
				["NpcTalk.client"] = "Screens.show(box, false, ",
				["Drinks.client"] = "Screens.show(sheet.window, false, at)",
			}
		do
			assert(has(client(name), call), name)
		end
	end,
	["only losing health is a blow"] = function()
		local function at(health: number, most: number?): Leave.State
			return { far = nil, health = health, most = most or 100, air = 0 }
		end
		assert(Leave.hit(at(100), at(88)) and not Leave.hit(at(88), at(100)) and not Leave.hit(at(100), at(100)))
		assert(not Leave.hit(at(100), at(80, 80)), "other armour is no blow")
	end,
	["what hides the world holds the player still"] = function()
		for _, name in { "RaceSelect.client", "SkillTree.client" } do
			assert(has(client(name), "Screens.still(window)"), name)
		end
	end,
}
