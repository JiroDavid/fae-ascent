local Act = require("../src/shared/Rules/Act")
local Engine = require("./fake/engine")
local MoveSet = require("../src/shared/Data/MoveSet")
local MoveWire = require("../src/shared/Rules/MoveWire")

local HERE = { 0, 3, 0 }

return {
	["moves that make sense are passed on"] = function()
		assert(MoveWire.check("roll_f", nil, HERE, 1) and MoveWire.check("roll_b", nil, HERE, nil))
		assert(MoveWire.check("stop", nil, HERE, nil))
		assert(MoveWire.check("hop", { 20, 8, 10 }, HERE, 0.5) and MoveWire.check("mantle", { 1, 8, 0 }, HERE, nil))
		assert(MoveWire.check("wall", nil, HERE, -1) and MoveWire.check("dash", nil, HERE, 0))
	end,
	["nonsense is not"] = function()
		local nan = 0 / 0
		for i, bad in
			{
				{ nil, nil, nil },
				{ 5, nil, nil },
				{ "fly", nil, nil },
				{ "roll_f", { 0, 0, 0 }, 0 },
				{ "roll_f", nil, 2 },
				{ "roll_b", nil, 1 },
				{ "hop", nil, 0.5 },
				{ "hop", { 20, 8, 10 }, nil },
				{ "hop", { 20, 8, 10 }, 3 },
				{ "hop", { 200, 8, 10 }, 0.5 },
				{ "hop", { nan, 8, 10 }, 0.5 },
				{ "hop", { math.huge, 8, 10 }, 0.5 },
				{ "hop", { "20", 8, 10 }, 0.5 },
				{ "mantle", { 0, 60, 0 }, nil },
				{ "wall", nil, nan },
				{ "dash", nil, "left" },
			}
		do
			assert(not MoveWire.check(bad[1], bad[2], HERE, bad[3]), i)
		end
	end,
	["an act is a name and nothing else"] = function()
		for name in Act.SPECS do
			assert(MoveWire.check("act_" .. name, nil, HERE, nil), name)
			assert(not MoveWire.check("act_" .. name, { 0, 3, 0 }, HERE, nil), name)
			assert(not MoveWire.check("act_" .. name, nil, HERE, 1), name)
		end
		assert(MoveWire.check("act_stop", nil, HERE, nil) and not MoveWire.check("act_dance", nil, HERE, nil))
		assert(MoveWire.ACTS < MoveWire.LIMIT)
	end,
	["every move with a clip of its own has one"] = function()
		for id, kind in MoveWire.MOVES do
			if kind.act then
				continue
			end
			local posed = id == "stop" or id == "dash" or id == "flip" or id == "wall" or id == "glide"
			-- client/Low draws these
			posed = posed or id == "crouch" or id == "crawl"
			assert(posed or MoveSet.moves[if id == "hang" then "hang_idle" else id], id)
		end
	end,
	["the server passes on the name of an act, not too often, and it costs nobody a move"] = function()
		local judged = {}
		local noted = {
			move = function(_, name)
				table.insert(judged, name)
			end,
		}
		local server = Engine.server(Engine.world(), {
			stubs = {
				MoveGuard = setmetatable(noted, {
					__index = function()
						return function() end
					end,
				}),
			},
			services = { CollectionService = {} },
		})
		server.service("DodgeService").start()
		local one = server.join(1)
		server.join(2)
		local sent = server.remotes.Traverse.sent
		for _ = 1, 40 do
			server.send(one, "Traverse", "act_drink")
		end
		assert(#sent == MoveWire.ACTS and #judged == 0, #sent)
		-- his moves are not used up by it
		server.send(one, "Traverse", "dash", nil, 0)
		assert(#sent == MoveWire.ACTS + 1 and judged[1] == "dash")
		-- nothing made up, nothing with it
		Engine.wait(2)
		server.send(one, "Traverse", "act_beaten")
		server.send(one, "Traverse", "act_drink", nil, 5)
		server.send(one, "Traverse", { "act_drink" })
		assert(#sent == MoveWire.ACTS + 1 and #server.errors == 0)
	end,
}
