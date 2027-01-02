-- one thing that goes wrong stays one thing: a load that fails, a place that is none, somebody who leaves in the middle
local fs = require("@lune/fs")
local Aim = require("../src/shared/Rules/Aim")
local Engine = require("./fake/engine")
local Stamina = require("../src/shared/Rules/Stamina")

local NAN = 0 / 0
local RAYS = {
	new = function()
		return {}
	end,
}

-- a model on the servers of Roblox that fails so many times first
local function uploads(fails: number, names: { string }?): any
	local store = { asked = 0 }
	function store.LoadAsset()
		store.asked += 1
		assert(store.asked > fails, "HTTP 500")
		return {
			GetDescendants = function()
				local out = {}
				for _, name in names or {} do
					table.insert(out, Engine.instance("MeshPart", name))
				end
				return out
			end,
		}
	end
	return store
end

local function people(store: any, publish: (any) -> ()): any
	return Engine.server(Engine.world(), {
		services = { InsertService = store },
		globals = { RaycastParams = RAYS },
		stubs = {
			NpcRigService = false,
			SixBody = {},
			NpcCast = {},
			NpcLooks = {},
			NpcKitData = {},
			NpcTownsfolk = {},
			Weapons = {},
			KitDress = { publish = publish, quiet = function() end, weld = function() end, restRatio = function() end },
		},
	}).service("NpcRigService")
end

local function count(t: any): number
	local n = 0
	for _ in t do
		n += 1
	end
	return n
end

return {
	["a load that fails is tried three times, then it is nothing"] = function()
		for fails = 0, 4 do
			local server = Engine.server(Engine.world())
			local retry, tries, got, over = server.service("Retry"), 0, nil, false
			coroutine.wrap(function()
				got = retry("a model", function()
					tries += 1
					assert(tries > fails, "HTTP 500")
					return "here"
				end)
				over = true
			end)()
			Engine.wait(20)
			assert(over and tries == math.min(fails + 1, 3) and got == (if fails < 3 then "here" else nil), `{fails}`)
		end
	end,
	["the clothes come after two failed loads, for everybody who waits"] = function()
		local store = uploads(2, { "Coat__Cloth", "Hat__Felt" })
		local service, got = people(store, function() end), {}
		for i = 1, 5 do
			coroutine.wrap(function()
				got[i] = service.kit()
			end)()
		end
		Engine.wait(20)
		assert(#got == 5 and store.asked == 3, `{#got} got it, {store.asked} loads`)
		for _, kit in got do
			assert(count(kit) == 2)
		end
	end,
	["clothes that did not come are asked for again later, not never and not at once"] = function()
		local store = uploads(3, { "Coat__Cloth" })
		local service, kits = people(store, function() end), {}
		local function ask()
			coroutine.wrap(function()
				table.insert(kits, service.kit())
			end)()
		end
		ask()
		Engine.wait(20)
		ask()
		assert(#kits == 2 and count(kits[1]) == 0 and count(kits[2]) == 0 and store.asked == 3)
		Engine.wait(70)
		ask()
		Engine.wait(5)
		assert(#kits == 3 and count(kits[3]) == 1)
	end,
	["nobody waits for ever when the kit cannot be shown to the clients"] = function()
		local store = uploads(0, { "Coat__Cloth" })
		local service = people(store, function()
			error("no room")
		end)
		for _ = 1, 2 do
			local kit = nil
			coroutine.wrap(function()
				kit = service.kit()
			end)()
			Engine.wait(5)
			assert(kit and count(kit) == 1)
		end
		assert(store.asked == 1)
	end,
	["nothing the running server loads is tried only once"] = function()
		local running = {}
		for _, name in fs.readDir("src/server/Services") do
			table.insert(running, `src/server/Services/{name}`)
		end
		-- the rest of Map is run by hand in Studio
		for _, name in { "ArenaBuild", "FerryBuild", "Weapons", "SpawnMarks", "PerchRoutes" } do
			table.insert(running, `src/server/Map/{name}.luau`)
		end
		local loads = 0
		for _, path in running do
			local before = ""
			for line in string.gmatch(fs.readFile(path), "[^\n]+") do
				if string.find(line, ":LoadAsset(", 1, true) or string.find(line, ":CreateMeshPartAsync(", 1, true) then
					loads += 1
					assert(string.find(before, "retry(", 1, true), `{path}: {line}`)
				end
				assert(not string.find(line, "InsertService.LoadAsset", 1, true), `{path}: {line}`)
				before = line
			end
		end
		assert(loads >= 6, `{loads} loads found`)
	end,

	["a place that is no number or out of the world is not in water, and reads nothing"] = function()
		local read = 0
		local none = { new = function() end }
		local server = Engine.server(Engine.world(), {
			globals = {
				RaycastParams = RAYS,
				Region3 = none,
			},
		})
		server.workspace.Terrain = {
			ReadVoxels = function()
				read += 1
				return { { { "water" } } }, { { { 1 } } }
			end,
		}
		local walls = server.service("Walls")
		for _, at in
			{ { NAN, 0, 0 }, { 0, NAN, 0 }, { 0, 0, NAN }, { 1e6, 0, 0 }, { 0, -math.huge, 0 }, { 3e38, 3e38, 0 } }
		do
			assert(walls.sunk(Engine.Vector3.new(at[1], at[2], at[3])) == false)
		end
		assert(read == 0)
		walls.sunk(Engine.Vector3.new(4000, -20, 4000))
		assert(read == 1, "a place in the world is looked at")
	end,
	["somebody whose check goes wrong does not switch it off for the others"] = function()
		local looked = {}
		local beat: any = nil
		local server = Engine.server(Engine.world(), {
			services = {
				CollectionService = {
					GetTagged = function()
						return {}
					end,
				},
				RunService = {
					IsStudio = function()
						return false
					end,
					Heartbeat = {
						Connect = function(_, fn)
							beat = fn
						end,
					},
				},
			},
			stubs = {
				Walls = {
					hit = function(at)
						local who = if at.X > 50 then "bad" else "good"
						looked[who] = (looked[who] or 0) + 1
						assert(who == "good", "ReadVoxels: region out of bounds")
						return true
					end,
				},
			},
		})
		server.service("MoveGuard").start()
		for id, x in { 100, 0 } do
			local player = server.join(id)
			rawset(player, "GetNetworkPing", function()
				return 0.05
			end)
			player.Character.HumanoidRootPart.Position = Engine.Vector3.new(x, 3, 0)
		end
		rawset(server.workspace, "FindFirstChildWhichIsA", function() end)
		beat()
		-- a new body is judged after four seconds
		for _ = 1, 120 do
			Engine.wait(0.1)
			beat()
		end
		assert((looked.bad or 0) > 20 and (looked.good or 0) > 20, `{looked.bad} and {looked.good}`)
		assert(#server.errors == 1, `{#server.errors} lines about the same trouble`)
	end,

	["leaving in the middle of a strike leaves nothing behind"] = function()
		local ledgers: { [any]: any }, hits = {}, 0
		local server = Engine.server(Engine.world(), {
			stubs = {
				Walls = {
					clear = function()
						return true
					end,
				},
				PlayerDataService = {
					get = function()
						return {
							weapon = { id = "training_greatsword", upgrade = 0 },
							race = "terran",
							skills = {},
							level = 1,
						}
					end,
				},
			},
		})
		local model = Engine.instance("Model")
		local hum = Engine.instance("Humanoid")
		hum.Health = 100
		local foe = { model = model, hum = hum, at = Engine.Vector3.new(0, 0, -15) }
		server.service("AimService").start({
			foes = function()
				return { foe }
			end,
			place = function()
				return foe.at
			end,
			boost = function()
				return 0
			end,
			hit = function()
				hits += 1
			end,
			ledger = function(player)
				ledgers[player] = ledgers[player] or Stamina.new()
				return ledgers[player]
			end,
			busy = function()
				return false
			end,
		})
		local player = server.join(1)
		rawset(player, "GetNetworkPing", function()
			return 0.05
		end)
		player.Character.HumanoidRootPart.CFrame = Engine.CFrame.new(0, 0, 0)
		server.send(player, "Aim", "begin")
		Engine.wait(0.5)
		server.send(player, "Aim", "strike", model)
		assert(#server.remotes.AimSeen.sent == 0 and ledgers[player], "he does not aim")
		local spent = ledgers[player]
		Engine.wait(Aim.WAYS.strike.delay / 2)
		server.leave(player)
		player.Character = nil
		-- what DodgeService does when somebody leaves
		ledgers[player] = nil
		Engine.wait(3)
		assert(spent and ledgers[player] == nil, "his stamina was made again")
		assert(hits == 0)
	end,
	["a shot that glances off brings nobody to his knee"] = function()
		local combat = fs.readFile("src/server/Services/CombatService.luau")
		local landed = string.find(combat, "local landed = MobService.hit(model, player, damage, react, from)", 1, true)
		local pierce = string.find(combat, "if landed and shot and at then%s+MobService.pierce%(model%)")
		assert(landed and pierce and landed < pierce)
		local _, pierces = string.gsub(combat, "MobService.pierce%(", "")
		assert(pierces == 1, "another way to the knee")
		local hit = string.match(
			fs.readFile("src/server/Services/MobService.luau"),
			"function MobService.hit%(.-\nend\n"
		) :: string
		assert(
			string.find(hit, "): boolean", 1, true) and not string.find(hit, "return\n", 1, true),
			"a way out says nothing"
		)
		assert(string.find(hit, "MobService.deflect%(model, player, from%)%s+end%s+return false"))
		assert(string.find(hit, "return damage > 0\nend", 1, true))
	end,
	["what comes late does not write down somebody who has left"] = function()
		for name, part in
			{
				CampService = "hum.Died:Once(function()\n\t\t\tif not player.Parent then",
				CharacterService = "function dress(player: Player, char: Model)\n\tif not player.Parent then",
				FerryService = "if now < health and player.Parent then\n\t\t\thurtAt[player]",
				Wardrobe = "if player.Parent then\n\t\t\toriginals[player] = original",
			}
		do
			assert(string.find(fs.readFile(`src/server/Services/{name}.luau`), part, 1, true), name)
		end
	end,
}
