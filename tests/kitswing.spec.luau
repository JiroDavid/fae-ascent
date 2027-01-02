local fs = require("@lune/fs")
local Combat = require("../src/shared/Rules/Combat")
local KitIndex = require("../src/shared/Data/KitIndex")
local KitTimings = require("../src/shared/Data/KitTimings")
local Loadout = require("../src/shared/Rules/Loadout")
local Moves = require("../src/shared/Data/Moves")

local NAMES = {
	light_greatsword = "lightGreatsword",
	sword_shield = "swordShield",
	dual_blades = "dualBlades",
}

return {
	["the game and the kit name the same frames"] = function()
		local source = fs.readFile("src/client/AnimKit/M1.lua")
		for weapon, steps in KitTimings.combos do
			local from = assert(string.find(source, `M1.{NAMES[weapon] or weapon} = {"{"} weight`, 1, true), weapon)
			local till = string.find(source, "M1%.%w+ = { weight", from + 5) or #source
			local i = 0
			for row in string.gmatch(string.sub(source, from, till), "{ (cancel = %d+, step = [^\n]+)") do
				i += 1
				local step = assert(steps[i], `{weapon} has more steps in the kit`)
				assert(tonumber(string.match(row, "cancel = (%d+)")) == step.cancel, `{weapon} {i} cancel`)
				assert((tonumber(string.match(row, "recover = (%d+)")) or 16) == step.recover, `{weapon} {i} recover`)
				assert(string.match(row, "hits = { ([%d, ]+) }") == table.concat(step.hits, ", "), `{weapon} {i} hits`)
			end
			assert(i == #steps, `{weapon}: {i} steps in the kit, {#steps} in the game`)
		end
	end,
	["a click of the game is a step of the kit"] = function()
		for weapon, steps in KitTimings.combos do
			for i, step in steps do
				local times = Combat.strikes(step.id)
				assert(#times == #step.hits and Moves[step.id].drawn, step.id)
				for n, f in step.hits do
					assert(math.abs(times[n] - f / 60) < 1e-6, `{step.id} {n}`)
				end
				assert(math.abs(Combat.open(step.id) - step.cancel / 60) < 1e-6, step.id)
			end
			if weapon == "blade" then
				local combo = Loadout.combo("cindren", "starter_sword")
				for i, step in steps do
					assert(combo[i] == step.id, step.id)
				end
				assert(#combo == #steps)
			end
		end
	end,
	["the spear keeps its own"] = function()
		for _, id in KitIndex.extra.spear.combo do
			assert(not Moves[id].drawn, id)
		end
	end,
}
