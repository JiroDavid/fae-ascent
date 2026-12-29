--!strict
-- what the player reads: one word for one thing (docs/UI_STYLE.md), and every quest says what to do
local Attacks = require("../src/shared/Data/Attacks") :: any
local Boons = require("../src/shared/Data/Boons") :: any
local Bounties = require("../src/shared/Data/Bounties") :: any
local Controls = require("../src/shared/Data/Controls")
local Items = require("../src/shared/Data/Items") :: any
local Quests = require("../src/shared/Data/Quests") :: any
local Skills = require("../src/shared/Data/Skills") :: any

local WRONG = {
	"\u{2014}",
	"\u{2013}",
	"%f[%a][Ff]oes?%f[%A]",
	"%f[%a][Pp]rey%f[%A]",
	"harder%f[%A]",
	"softer%f[%A]",
	"[Tt]rains ",
}
local function check(where: string, text: string)
	for _, wrong in WRONG do
		assert(not string.find(text, wrong), `{where}: "{text}" has {wrong}`)
	end
end

return {
	["skills, items and boons use the words of the list"] = function()
		for name, list in { Attacks = Attacks, Skills = Skills, Items = Items, Boons = Boons } :: { [string]: any } do
			local seen = 0
			local function walk(at: any, path: string)
				for key, value in at do
					if type(value) == "table" then
						walk(value, `{path}.{key}`)
					elseif type(value) == "string" and (key == "description" or key == "words" or key == 2) then
						check(path, value)
						seen += 1
					end
				end
			end
			walk(list, name)
			assert(seen > 0, `{name}: no text found`)
		end
	end,
	["every quest and every bounty says what to do"] = function()
		local seen = 0
		local function walk(at: any, path: string)
			for key, value in at do
				if type(value) == "table" then
					if value.title and value.count then
						assert(type(value.task) == "string" and #value.task > 0, `{path}.{key} has no task`)
						assert(#value.task <= 70, `{path}.{key}: too long for a phone`)
						check(`{path}.{key}`, value.task)
						seen += 1
					end
					walk(value, `{path}.{key}`)
				end
			end
		end
		walk(Quests, "Quests")
		walk(Bounties, "Bounties")
		assert(seen > 10, "no quests found")
	end,
	["the name of a button follows the pad"] = function()
		assert(Controls.skillCode("Q") == "ButtonX" and Controls.skillCode("C") == "ButtonR1")
		assert(Controls.skillCode("X") == "DPadUp" and Controls.skillCode("H") == nil)
		assert(Controls.padName("ButtonR1", "ButtonRB") == "RB" and Controls.padName("ButtonR1", "ButtonR1") == "R1")
		assert(Controls.padName("ButtonX", "ButtonSquare") == "Square")
		assert(Controls.padName("ButtonR1", "") == "RB" and Controls.padName("ButtonX", "") == "X")
		assert(Controls.padName("DPadUp", "") == "D-pad up")
		assert(table.concat(Controls.padCodes("L3 and L1"), " ") == "ButtonL3 ButtonL1")
		for _, row in Controls.rows do
			local pad = row.shown and row.shown.pad
			if pad and pad ~= "" then
				assert(#Controls.padCodes(pad) > 0, `{row.name}: no picture for "{pad}"`)
			end
		end
	end,
}
