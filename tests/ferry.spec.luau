local fs = require("@lune/fs")
local Ferry = require("../src/shared/Rules/Ferry")
local FerryData = require("../src/server/Map/FerryData") :: any
local Map = require("../src/shared/Data/MapLayout")
local Route = require("../src/shared/Rules/Route")
local WorldMap = require("../src/shared/Data/WorldMap")

local function gap(ax, az, bx, bz)
	return math.sqrt((ax - bx) ^ 2 + (az - bz) ^ 2)
end

return {
	["every dock can sail to every other, whatever the level"] = function()
		for _, from in Map.docks do
			for _, to in Map.docks do
				local problem = Ferry.refusal(from.post[1], from.post[2], to.id, false, math.huge)
				assert((problem == nil) == (from ~= to), `{from.id} to {to.id}: {problem}`)
			end
		end
	end,
	["the server turns down bad requests"] = function()
		local aster = Map.docks[1]
		local x, z = aster.post[1], aster.post[2]
		for _, bad in { "nowhere", 7, {}, false } do
			assert(Ferry.refusal(x, z, bad, false, math.huge), "went to an unknown dock")
		end
		assert(Ferry.refusal(x, z, nil, false, math.huge))
		assert(Ferry.refusal(x, z, "forge", true, math.huge), "boarded twice")
		assert(Ferry.refusal(Map.spawn[1], Map.spawn[2], "forge", false, math.huge), "boarded from the plaza")
		assert(Ferry.refusal(x, z, "forge", false, 3), "fled from a fight")
	end,
	["a place that is no number is not at the post"] = function()
		local nan = 0 / 0
		for _, at in { { nan, nan }, { nan, 0 }, { 0, nan }, { math.huge, 0 } } do
			assert(Ferry.refusal(at[1], at[2], "forge", false, math.huge), "boarded from nowhere")
		end
	end,
	["nobody is stranded: every field, person and hall has a road from the dock that serves it"] = function()
		local places = {}
		for id, area in Map.areas do
			if id ~= "town" then
				places[id] = { area.x, area.z }
			end
		end
		for id, spot in Map.npcs do
			places[id] = spot
		end
		for id, spot in places do
			local dock = Ferry.nearest(spot[1], spot[2])
			assert(WorldMap.island(spot[1], spot[2]) == dock.island, `{id} is served from {dock.name}`)
			local path = Route.find(spot[1], spot[2], dock.x, dock.z)
			assert(path[#path][1] == dock.x and path[#path][2] == dock.z, id)
			assert(#path > 2 or gap(spot[1], spot[2], dock.x, dock.z) < 260, `no road from {id} to {dock.name}`)
		end
	end,
	["advice names the levels of the fields around the dock"] = function()
		local words, warning = Ferry.advice(Ferry.dock("elderwood"), 1)
		assert(warning and string.find(words, "3-10", 1, true), words)
		assert(not select(2, Ferry.advice(Ferry.dock("elderwood"), 3)))
		assert(string.find(Ferry.advice(Ferry.dock("aster"), 1), "1-3", 1, true))
		assert(Ferry.levels(Ferry.dock("forge")) == nil)
	end,
	["the ferry leaves the berth smoothly, stays on the water and arrives back in it"] = function()
		for _, dock in Map.docks do
			for _, sea in { "depart", "arrive" } do
				local rest = if sea == "depart" then 0 else 1
				local x, z, dx, dz = Ferry.lane(dock, sea, rest)
				assert(gap(x, z, dock.berth[1], dock.berth[2]) < 0.01, dock.id)
				assert(gap(dx, dz, dock.heading[1], dock.heading[2]) < 0.01, `{dock.id} {sea} heading`)
				local lastX, lastZ = Ferry.lane(dock, sea, 0)
				for i = 1, 60 do
					local px, pz, ax, az = Ferry.lane(dock, sea, i / 60)
					assert(gap(px, pz, lastX, lastZ) < 6, "a jump")
					if gap(px, pz, lastX, lastZ) > 0.1 then
						assert((px - lastX) * ax + (pz - lastZ) * az > 0, `{dock.id} {sea} sails backwards`)
					end
					if gap(px, pz, dock.berth[1], dock.berth[2]) > 30 then
						assert(WorldMap.kind(px, pz) == "sea", `{dock.id} runs aground at {px}, {pz}`)
					end
					lastX, lastZ = px, pz
				end
			end
		end
	end,
	["docks are in reach of their post, and the post of the prompt"] = function()
		for _, dock in Map.docks do
			assert(gap(dock.x, dock.z, dock.post[1], dock.post[2]) < Ferry.REACH, dock.id)
			assert(gap(dock.post[1], dock.post[2], dock.berth[1], dock.berth[2]) < 40, dock.id)
			assert(Ferry.nearest(dock.x, dock.z) == dock)
			assert(math.abs(gap(0, 0, dock.out[1], dock.out[2]) - 1) < 0.001, dock.id)
			assert(math.abs(dock.out[1] * dock.heading[1] + dock.out[2] * dock.heading[2]) < 0.01, dock.id)
		end
	end,
	["the ferry kit has every piece the docks and the boat ask for, in every colour"] = function()
		local function dressed(name, look)
			local piece = FerryData.pieces[name]
			assert(piece and #piece.meshes > 0, `no piece {name}`)
			for _, mesh in piece.meshes do
				assert(FerryData.looks[look][mesh[1]], `{name}: {look} has no {mesh[1]}`)
			end
		end
		for look, home in { aster = "Aster", elder = "Elder", forge = "Forge", moon = "Moon" } do
			for _, kind in { "Post", "Sign", "Bell" } do
				dressed(kind .. home, look)
			end
			for _, name in { "FerryDesk", "FerryLedger", "FerryCrook", "FerryLantern" } do
				dressed(name, look)
			end
			assert(FerryData.hangs["Bell" .. home] and FerryData.boards["Sign" .. home], home)
		end
		for _, name in { "PierDeck", "PierMoonNew", "PierMoonHalf", "PierMoonFull" } do
			dressed(name, "moon")
		end
		for _, name in FerryData.boat do
			dressed(name, "boat")
		end
		for _, thing in FerryData.aboard do
			dressed(thing[1], "boat")
		end
	end,
	["passengers stand on the deck and inside nothing"] = function()
		for _, seat in Ferry.SEATS do
			local floor = false
			for _, name in FerryData.boat do
				for _, s in FerryData.pieces[name].solids do
					if not s[8] and s[1] == "box" then
						local over = math.abs(seat[1] - s[5]) < s[2] / 2 and math.abs(seat[2] - s[7]) < s[4] / 2
						local top, bottom = s[6] + s[3] / 2, s[6] - s[3] / 2
						floor = floor or (over and math.abs(top - Ferry.DECK) < 0.1)
						assert(not over or top < Ferry.DECK + 0.1 or bottom > Ferry.DECK + 5, `{name} is on a seat`)
					end
				end
			end
			assert(floor, `no deck under {seat[1]}, {seat[2]}`)
		end
	end,
	["every dock has its own ferryman beside the desk"] = function()
		local men = { aster = "corin", elderwood = "wenna", forge = "dorrik", moonmere = "shiori", lake = "nerin" }
		local NpcLines = require("../src/shared/Data/NpcLines")
		for _, dock in Map.docks do
			local id = men[dock.id]
			local x, z = Ferry.ferryman(dock)
			assert(gap(x, z, Map.npcs[id][1], Map.npcs[id][2]) < 0.2, `{id} is not at {x}, {z}`)
			assert(gap(x, z, dock.post[1], dock.post[2]) > 6, `{id} stands in the way of the ferry prompt`)
			for _, line in NpcLines.named[id] do
				assert(#line <= 110, `{id} talks too long: {line}`)
			end
		end
	end,
	["only the nearer of post and ferryman asks, and it does not flicker"] = function()
		assert(Ferry.asked(2, 8, nil) == "post" and Ferry.asked(8, 2, nil) == "man")
		assert(Ferry.asked(2, 8, "man") == "post" and Ferry.asked(8, 2, "post") == "man")
		assert(Ferry.asked(4.2, 4, "post") == "post" and Ferry.asked(4, 4.2, "man") == "man")
		assert(Ferry.asked(4, 4, nil) == "post")
		-- the post reaches further than the ferryman, so on the way to both of them it asks
		assert(Ferry.asked(14, Ferry.TALK + 1, "man") == "post" and Ferry.asked(9, Ferry.TALK - 1, "man") == "man")
		local talk = string.match(fs.readFile("src/server/Services/NpcRigService.luau"), "TALK = (%d+)")
		assert(Ferry.TALK < tonumber(talk) and Ferry.ASK < Ferry.REACH)
		for _, dock in Map.docks do
			local x, z = Ferry.ferryman(dock)
			-- whoever stands in front of one of them gets that one, whatever was on before
			local apart = gap(x, z, dock.post[1], dock.post[2])
			assert(Ferry.asked(3, apart - 3, "man") == "post" and Ferry.asked(apart - 3, 3, "post") == "man", dock.id)
		end
	end,
	["the mist waits for the far shore, on both sides and not for ever"] = function()
		assert(Ferry.dock(Ferry.ASHORE) == nil, "a dock has the name of the answer")
		local server = fs.readFile("src/server/Services/FerryService.luau")
		local client = fs.readFile("src/client/Ferry.client.luau")
		assert(
			string.find(server, "os.clock() + Ferry.HOLD", 1, true) and string.find(client, "t < Ferry.HOLD", 1, true)
		)
		assert(string.find(client, "remote:FireServer(Ferry.ASHORE)", 1, true))
		local ended = string.match(client, "\nlocal function finish%(%)(.-)\nend") :: string
		assert(string.find(ended, "clear(false)", 1, true), "the screen never comes back")
	end,
	["the ferry service is started, and the stale sample check runs in Studio only"] = function()
		local source = fs.readFile("src/server/init.server.luau")
		assert(string.find(source, "require(Services.FerryService).start()", 1, true))
		assert(string.find(source, "IsStudio()", 1, true))
	end,
	["the sampler packs cells the way WorldMap reads them"] = function()
		local source = fs.readFile("src/server/Map/WorldSample.luau")
		for _, box in { "Aster", "Elderwood", "Forge", "Moonmere" } do
			local grid = require(`../src/shared/Data/WorldGrid/{box}`)
			local a, b, c, d = string.match(source, `{box} = %\{ (%-?%d+), (%-?%d+), (%-?%d+), (%-?%d+) }`)
			assert(tonumber(a) + 8 == grid.x and tonumber(c) + 8 == grid.z, `{box} box moved, renew its grid`)
			assert((b - a) // 16 + 1 == grid.width, `{box} width`)
			assert((d - c) // 16 + 1 == #grid.rows, `{box} rows`)
		end
	end,
}
