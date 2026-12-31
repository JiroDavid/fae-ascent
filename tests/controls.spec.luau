local fs = require("@lune/fs")
local Controls = require("../src/shared/Data/Controls")
local PadTurns = require("../src/shared/Rules/PadTurns")

type Row = Controls.Row

-- Roblox answers these itself, whatever a script binds
local KEPT = {
	"Escape",
	"Tab",
	"Slash",
	"BackSlash",
	"Backquote",
	"Period",
	"Backspace",
	"Return",
	"I",
	"O",
	"Left",
	"Right",
	"Up",
	"Down",
	"PageUp",
	"PageDown",
	"Home",
	"End",
	"F9",
	"F11",
	"F12",
	"Print",
	"ButtonStart",
	"ButtonSelect",
}
-- these it answers as well, which is fine only for a reason (shares)
local SHARED = {
	"Space",
	"ButtonA",
	"LeftShift",
	"RightShift",
	"MouseRightButton",
	"ButtonR3",
	"One",
	"Two",
	"Three",
	"Four",
	"Five",
	"Six",
	"Seven",
	"Eight",
	"Nine",
	"Zero",
}
-- keys that are read but are no action of their own
local OTHER: { [string]: { string } } = {
	-- which way a flight goes, the same as walking
	["src/client/DevFly.client.luau"] = { "W", "A", "S", "D" },
	["src/client/FirstSteps.client.luau"] = { "Thumbstick1", "Value" },
	-- the chairs of the saved place, SeatService gives them their key when combat is on
	["src/server/Map/ElderVibeBuild.luau"] = { "E" },
	["src/server/Map/HomelandInteriors.luau"] = { "E" },
	["src/server/Map/MoonBuildings.luau"] = { "E" },
}

local function sources(folder: string, out: { [string]: string })
	for _, name in fs.readDir(folder) do
		local path = `{folder}/{name}`
		if fs.isDir(path) then
			sources(path, out)
		elseif string.find(name, "%.luau$") then
			out[path] = fs.readFile(path)
		end
	end
	return out
end

-- can both be meant by one press
local function together(a: Row, b: Row, pad: boolean): boolean
	-- a flight swallows its keys, see DevFly
	if a.when == "fly" or b.when == "fly" then
		return a.when == b.when
	end
	if (a.only == "lab" and b.only == "studio") or (a.only == "studio" and b.only == "lab") then
		return true
	end
	if pad then
		for _, pair in { { a, b }, { b, a } } do
			local one, other = pair[1], pair[2]
			-- PadKeys: the fight has the button or the prompt, never both, and nothing quiet acts behind a window
			if one.quiet and (other.ask or other.when == "window") then
				return false
			end
			if one.ask and other.when == "window" then
				return false
			end
		end
	end
	return true
end

local function clashes(rows: { Row }): { string }
	local out = {}
	for i, a in rows do
		for j = i + 1, #rows do
			local b = rows[j]
			for _, pad in { false, true } do
				if not together(a, b, pad) then
					continue
				end
				-- by the owner's rule E is the finisher while its prompt shows, and the skill otherwise (2026-12-31)
				if (a.name == "Finish" and b.name == "Four skills") or (b.name == "Finish" and a.name == "Four skills") then
					continue
				end
				for _, key in if pad then a.pad else a.keys do
					if table.find(if pad then b.pad else b.keys, key) then
						table.insert(out, `{a.name} and {b.name} share {key}`)
					end
				end
			end
		end
	end
	return out
end

local function kept(row: Row): string?
	for _, list in { row.keys, row.pad } do
		for _, key in list do
			if table.find(KEPT, key) then
				return `{row.name} uses {key}, which Roblox keeps`
			end
			if table.find(SHARED, key) and not row.shares then
				return `{row.name} uses {key}, which Roblox uses too, and does not say why that is fine`
			end
			if string.find(key, "^DPad") and not (row.quiet or row.ask) then
				return `{row.name} uses {key}, which moves the selection in an open window`
			end
		end
	end
	return nil
end

local function row(over: { [string]: any }): any
	local out: any = { name = "new", keys = {}, pad = {}, when = "always", files = {} }
	for key, value in over do
		out[key] = value
	end
	return out
end

return {
	["no two actions of the same moment share a key"] = function()
		local found = clashes(Controls.rows)
		assert(#found == 0, table.concat(found, "; "))
	end,
	["nothing uses a key that Roblox keeps"] = function()
		for _, one in Controls.rows do
			local problem = kept(one)
			assert(not problem, problem)
		end
	end,
	["the test sees a clash and a kept key"] = function()
		local drink = row({ name = "drink", keys = { "G" }, pad = { "DPadRight" }, ask = true })
		local menu = row({ name = "menu", keys = { "G" }, pad = { "DPadRight" } })
		assert(#clashes({ drink, menu }) == 2)
		menu.quiet = true
		assert(#clashes({ drink, menu }) == 1, "on a keyboard nothing is borrowed")
		assert(kept(row({ keys = { "O" } })) and kept(row({ pad = { "ButtonStart" } })))
		assert(kept(row({ pad = { "DPadLeft" } })) and kept(row({ keys = { "Five" } })))
		assert(not kept(row({ keys = { "K" }, pad = { "ButtonX" } })))
	end,
	["the list and the scripts name the same keys"] = function()
		local want: { [string]: { [string]: boolean } } = {}
		for _, one in Controls.rows do
			for _, file in one.files do
				want[file] = want[file] or {}
				for _, list in { one.keys, one.pad } do
					for _, key in list do
						want[file][key] = true
					end
				end
			end
		end
		local all = sources("lab/client", sources("src/server", sources("src/client", {})))
		for file in want do
			assert(all[file], `{file} is gone`)
		end
		for file, source in all do
			local listed, found = want[file] or {}, {}
			for key in string.gmatch(source, "KeyCode%.(%w+)") do
				found[key] = true
				if not (OTHER[file] and table.find(OTHER[file], key)) then
					assert(listed[key], `{file} uses {key}, Controls does not know it`)
				end
			end
			for key in listed do
				assert(found[key], `{file} does not use {key}, Controls says so`)
			end
		end
	end,
	["a chair without combat keeps E, which nothing else has then"] = function()
		for _, one in Controls.rows do
			if one.when ~= "fight" and one.when ~= "fly" then
				assert(not table.find(one.keys, "E"), one.name)
			end
		end
	end,
	["there are no tools, so their keys are free"] = function()
		for file, source in sources("src", {}) do
			assert(not string.find(source, 'Instance.new("Tool")', 1, true), file)
		end
	end,
	["what the list says about quiet buttons is true"] = function()
		for _, one in Controls.rows do
			if one.quiet and #one.pad > 0 then
				for _, file in one.files do
					local source = fs.readFile(file)
					-- a window is opened by Screens.toggle, which does nothing for a pad while one is open
					local silent = string.find(source, "PadKeys.taken(", 1, true)
						or string.find(source, "Screens.toggle(", 1, true)
					assert(silent, `{one.name}: {file}`)
				end
			end
		end
		local screens = fs.readFile("src/client/Screens.luau")
		local toggle = string.match(screens, "function Screens%.toggle(.-)\nend") :: string
		assert(string.find(toggle, "PreferredInput.Gamepad then\n\t\treturn", 1, true), "Screens.toggle")
		assert(string.find(fs.readFile("src/client/Movement.client.luau"), "PadKeys.start()", 1, true))
		local fly = fs.readFile("src/client/DevFly.client.luau")
		assert(string.find(fly, 'steering.Sink, steering.Enabled = "Steering", 5000, true, false', 1, true))
	end,
	["the keys tab shows the list"] = function()
		assert(string.find(fs.readFile("src/client/Menu.client.luau"), "Controls.list(", 1, true))
		local calm, fight = Controls.list(false, false, false), Controls.list(true, true, true)
		local function key(list, name)
			for _, one in list do
				if one.name == name then
					return one.key
				end
			end
			return nil
		end
		assert(key(calm, "Sit") == "E" and key(calm, "Drink") == "5" and key(calm, "Menu") == "G")
		assert(not key(calm, "Attack") and not key(calm, "Quests") and not key(calm, "Whole skill tree"))
		assert(key(fight, "Sit") == "X" and key(fight, "Ultimate") == "D-pad up" and not key(fight, "Quests"))
		assert(key(Controls.list(false, true, true), "Quests") == "Y")
	end,
	["docs/CONTROLS.md has every row"] = function()
		local doc = fs.readFile("docs/CONTROLS.md")
		for _, one in Controls.rows do
			local function words(list: { string }): string
				return if #list > 0 then table.concat(list, ", ") else "-"
			end
			local line = `| {one.name} | {words(one.keys)} | {words(one.pad)} |`
			assert(string.find(doc, line, 1, true), line)
		end
	end,
	["a pad gives its buttons to the fight while there is one"] = function()
		local function foe(far: number, hunting: boolean?)
			return { { far = far, hunting = hunting == true } }
		end
		assert(not PadTurns.fight(false, {}, math.huge))
		assert(PadTurns.fight(false, {}, 1) and not PadTurns.fight(true, {}, PadTurns.CALM))
		assert(PadTurns.fight(false, foe(PadTurns.NEAR), math.huge))
		assert(not PadTurns.fight(false, foe(PadTurns.NEAR + 2), math.huge))
		assert(PadTurns.fight(true, foe(PadTurns.NEAR + 2), math.huge), "no blinking at the edge")
		assert(PadTurns.fight(false, foe(PadTurns.NEAR + 20, true), math.huge), "it is after somebody")
		assert(PadTurns.prompts(true, false, false))
		assert(not PadTurns.prompts(true, true, false) and not PadTurns.prompts(true, false, true))
		assert(PadTurns.prompts(false, true, true), "a keyboard has a key for each")
	end,
}
