-- what a body does outside a fight: when it may play, what ends it, and that the clips keep what the client leans on
local ActToolMeshes = require("../src/shared/Data/ActToolMeshes")
local Drinks = require("../src/shared/Data/Drinks") :: any
local Act = require("../src/shared/Rules/Act")
local BodyOwner = require("../src/shared/Rules/BodyOwner")
local Clip = require("../src/shared/Rules/Clip")
local Clips = require("../src/shared/Data/Clips/life") :: any
local Map = require("../src/shared/Data/MapLayout")

local function now(with: any?): any
	local out = { alive = true, grounded = true, moving = false, busy = false }
	for key, value in with or {} do
		out[key] = value
	end
	return out
end

return {
	["every act has a clip that gives control back"] = function()
		for name, spec in Act.SPECS do
			local raw = assert(Clips[spec.clip or name], name)
			local clip = Clip.decode(raw)
			assert(clip.length > 0.3 and raw.marks.open < raw.length, name)
			assert(spec.part == "arm" or spec.part == "body", name)
			assert(spec.length ~= nil or (raw.loop == true) == Act.loops(name), name)
		end
	end,
	["every gathering place has its own work, done when the prompt is"] = function()
		for _, spot in Map.nodes do
			local raw = Clips[assert(Act.GATHER[spot.item], spot.item)]
			assert(math.abs(raw.marks.done - 2) < 0.01, spot.item)
		end
	end,
	["a fight ends everything and nothing starts in one"] = function()
		for name in Act.SPECS do
			assert(not Act.may(name, now({ busy = true })), name)
			assert(Act.over(name, 0.1, 2, 1, now({ busy = true })), name)
			assert(Act.over(name, 0.1, 2, 1, now({ alive = false })), name)
		end
		assert(Act.held(now({ busy = true, window = true })) == nil)
		assert(Act.held(now({ alive = false, seated = true })) == nil)
	end,
	["he can drink on the way, but who walks off stops digging"] = function()
		local walking = now({ moving = true })
		assert(Act.may("drink", walking) and not Act.over("drink", 0.1, 2, 1, walking))
		assert(not Act.may("level_up", walking) and Act.over("mine", 0.1, 2, 1, walking))
		assert(Act.over("drink", 0.1, 2, 1, now({ grounded = false })))
	end,
	["getting up is not cut short before he stands"] = function()
		local walking = now({ moving = true })
		assert(not Act.over("rise_up", 0.5, 2, 1, walking) and Act.over("rise_up", 1.1, 2, 1, walking))
	end,
	["a seat, the water and the ferry are not a fall"] = function()
		local air = { grounded = false }
		assert(Act.held(now(air)) == nil)
		for key, name in { seated = "sit", aboard = "aboard", climbing = "climb", swimming = "tread" } do
			local at = now({ grounded = false, [key] = true })
			assert(Act.held(at) == name and Act.SPECS[name].carried, name)
		end
		assert(Act.held(now({ grounded = false, swimming = true, moving = true })) == "swim")
		assert(Act.held(now({ grounded = false, swimming = true, moving = true, under = true })) == "dive")
		assert(Act.held(now({ climbing = true, over = "climb_top" })) == "climb_top" and not Act.loops("climb_top"))
		assert(
			BodyOwner.pick({ act = true, air = true }) == "act"
				and BodyOwner.pick({ act = true, hurt = true }) == "hurt"
		)
		assert(BodyOwner.allows({ act = true }, "roll"))
	end,
	["an attack is seen through to its end, only a roll gets out of its recovery"] = function()
		local swing = { attack = BodyOwner.fight(true, 0.3) == "attack" }
		local after = { recover = BodyOwner.fight(true, nil) == "recover" }
		assert(BodyOwner.committed(swing) and BodyOwner.committed(after))
		assert(not BodyOwner.allows(swing, "roll") and BodyOwner.allows(after, "roll"))
		assert(BodyOwner.fight(false, nil) == nil and not BodyOwner.committed({ roll = true, air = true }))
	end,
	["who sits can drink but not dig"] = function()
		local seated = now({ grounded = false, seated = true })
		assert(Act.may("drink", seated) and not Act.over("drink", 0.1, 2, 1, seated))
		assert(not Act.may("mine", seated) and not Act.may("drink", now({ grounded = false, swimming = true })))
	end,
	["a window is looked into, somebody else is talked to"] = function()
		assert(
			Act.held(now({ window = true })) == "look" and Act.held(now({ window = true, talking = true })) == "talk"
		)
		assert(Act.held(now({ window = true, moving = true })) == nil and Act.held(now()) == nil)
	end,
	["a place without shops still moves its bodies"] = function()
		-- Net.event waits for the remote: Movement.client starts the acts before it starts to pose anybody
		local source = require("@lune/fs").readFile("src/client/Acts.luau")
		assert(not string.find(source, "Net.event", 1, true))
	end,
	["tea and soup come in a bowl, wine in a cup, ale in a mug, bread in the hand"] = function()
		local want = {
			ember_tea = "drink_tea",
			hot_broth = "drink_tea",
			forest_stew = "drink_tea",
			plum_wine = "drink_wine",
			moon_sake = "drink_wine",
			healing_draught = "drink_wine",
			ember_ale = "drink",
			coal_stout = "drink",
			ironbread = "eat",
			honeycake = "eat",
		}
		for id, row in Drinks do
			local act = Act.meal(row.name, row.kind)
			assert(Act.SPECS[act] and act == Act.meal(id, row.kind), id)
			assert(want[id] == nil or want[id] == act, `{id}: {act}`)
		end
	end,
	["every tool has a mesh of the kit with a place in the hand, and parts until it is loaded"] = function()
		local source = require("@lune/fs").readFile("src/client/ActProps.luau")
		local tools = assert(string.match(source, "local TOOLS.-\n}\n"))
		local seen = {}
		for mesh in string.gmatch(tools, 'mesh = "([%w_]+)"') do
			seen[mesh] = true
			assert(ActToolMeshes.size[mesh] and ActToolMeshes.at[mesh], mesh)
		end
		for mesh, size in ActToolMeshes.size do
			assert(seen[mesh], `nobody holds {mesh}`)
			assert(#size == 3 and math.min(size[1], size[2], size[3]) > 0, mesh)
		end
		for name, spec in Act.SPECS do
			assert(not spec.prop or string.find(tools, `{spec.prop} = `, 1, true), name)
		end
		assert((ActToolMeshes.MODEL == 0) == (ActToolMeshes.TEXTURE == 0), "meshes without their colours are white")
	end,
}
