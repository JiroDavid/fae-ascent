-- nothing is lost and nothing is there twice when somebody leaves in the middle of something. The real services and
-- ProfileStore run on the small engine of tests/fake/engine; what a rule makes of an old save is in saves.spec
local Engine = require("./fake/engine")
local Items = require("../src/shared/Data/Items")
local Map = require("../src/shared/Data/MapLayout")
local Progression = require("../src/shared/Rules/Progression")
local Quests = require("../src/shared/Data/Quests")
local Recipes = require("../src/shared/Data/Recipes")
local Reward = require("../src/shared/Rules/Reward")
local Shop = require("../src/shared/Rules/Shop")

local ID = 7

-- a server with the services that write to the save
local function open(world, stubs): any
	local server = Engine.server(world, { stubs = stubs })
	server.data = server.service("PlayerDataService")
	server.data.start()
	server.service("AnalyticsLog").start()
	server.service("NpcService").start()
	server.service("GatherService").start()
	return server
end

local function enter(server, id: number?): (any, any)
	local player = server.join(id or ID)
	Engine.til("the save", function()
		return server.data.get(player)
	end, 200)
	return player, server.data.get(player)
end

-- the character as it lies in the store after everything has been written
local function saved(world, id: number?): any
	Engine.wait(3)
	local account = Engine.saved(world, id or ID)
	return account.slots[account.active]
end

local function ready(p)
	p.race, p.level, p.coins = "terran", 5, 100
	p.weapon.id = "training_sword_shield"
	p.inventory.wolf_pelt, p.inventory.boar_tusk, p.inventory.briar_seed = 9, 9, 9
end

return {
	["leaving right after the smith's hammer keeps the armour and takes the materials once"] = function()
		local world = Engine.world()
		local server = open(world)
		local player, p = enter(server)
		ready(p)
		local recipe = Recipes.make_shadow_rogue
		server.send(player, "Craft", "make_shadow_rogue")
		server.leave(player)
		-- a click that was still on its way
		server.send(player, "Craft", "make_shadow_rogue")
		server.send(player, "Craft", "sword_upgrade_1")
		local left = saved(world)
		assert(left.inventory.shadow_rogue == 1 and left.coins == 100 - recipe.coins)
		for item, n in recipe.cost do
			assert(left.inventory[item] == 9 - n, item)
		end
		assert(left.weapon.upgrade == 0)
	end,
	["a craft that is refused takes nothing"] = function()
		local world = Engine.world()
		local server = open(world)
		local player, p = enter(server)
		ready(p)
		p.inventory.briar_seed = nil
		server.send(player, "Craft", "make_shadow_rogue")
		server.leave(player)
		local left = saved(world)
		assert(left.coins == 100 and left.inventory.wolf_pelt == 9 and not left.inventory.shadow_rogue)
	end,
	["two clicks in one moment buy one thing when there is money for one"] = function()
		local world = Engine.world()
		local server = open(world)
		local player, p = enter(server)
		ready(p)
		local price = Shop.price("mira", "belt_lantern") :: number
		p.coins = price + 5
		server.send(player, "ShopBuy", "mira", "belt_lantern", 1)
		server.send(player, "ShopBuy", "mira", "belt_lantern", 1)
		server.leave(player)
		server.send(player, "ShopBuy", "mira", "carrot", 1)
		server.send(player, "ShopSell", "mira", "wolf_pelt", 9)
		local left = saved(world)
		assert(left.inventory.belt_lantern == 1 and left.coins == 5 and not left.inventory.carrot)
		assert(left.inventory.wolf_pelt == 9)
	end,
	["a finished quest pays once, however often and fast it is handed in"] = function()
		local world = Engine.world()
		local server = open(world)
		local player, p = enter(server)
		ready(p)
		local quest = Quests.tusks_on_the_path
		p.quests.active.tusks_on_the_path = quest.count
		for _ = 1, 3 do
			server.send(player, "TurnInQuest", "tusks_on_the_path")
		end
		server.leave(player)
		server.send(player, "TurnInQuest", "tusks_on_the_path")
		local left = saved(world)
		assert(left.coins == 100 + quest.coins and left.quests.done.tusks_on_the_path)
		assert(not left.quests.active.tusks_on_the_path)
	end,
	["something picked up is in the bag of one, also when he leaves at once"] = function()
		local world = Engine.world()
		local folder: any
		local server = open(world)
		local player, p = enter(server)
		local other, q = enter(server, 8)
		folder = server.nodes()
		local carrot = folder.carrot
		local at = carrot.props.CFrame.Position
		for _, one in { player, other } do
			one.Character.HumanoidRootPart.Position = at
		end
		local prompt = carrot.children.ProximityPrompt
		prompt.Triggered:Fire(player)
		prompt.Triggered:Fire(other)
		server.leave(player)
		assert((p.inventory.carrot or 0) == 1 and not q.inventory.carrot)
		assert(saved(world).inventory.carrot == 1)
		-- the node comes back for the others although he is gone
		Engine.til("the carrot", function()
			return prompt.props.Enabled
		end, 60)
		prompt.Triggered:Fire(other)
		assert(q.inventory.carrot == 1)
		server.leave(other)
		assert(saved(world, 8).inventory.carrot == 1 and saved(world).inventory.carrot == 1)
		assert(Map.nodes[1].item == "carrot")
	end,
	["leaving in the middle of a finisher ends it, leaving after it keeps the reward"] = function()
		for _, stays in { false, true } do
			local world = Engine.world()
			local server = open(world, {
				Walls = {
					floor = function()
						return 0
					end,
					clear = function()
						return true
					end,
				},
				PlayerGuard = { provide = function() end },
			})
			local player, p = enter(server)
			ready(p)
			local folder = Engine.instance("Folder", "Mobs")
			folder.Parent = server.workspace
			local boar = Engine.instance("Model", "boar")
			boar:SetAttribute("Kind", "boar")
			boar.Parent = folder
			local hum = Engine.instance("Humanoid")
			hum.Health, hum.MaxHealth = 40, 400
			hum.Parent = boar
			local freed = 0
			local finisher = server.service("FinisherService")
			finisher.start({
				position = function()
					return Engine.Vector3.new(0, 2.2, -6)
				end,
				canFinish = function()
					return true
				end,
				reserve = function()
					return true
				end,
				release = function()
					freed += 1
				end,
				-- as MobService does it: the blow that kills pays at once
				hit = function(_, who, damage)
					if hum.Health > 0 then
						hum.Health = math.max(0, hum.Health - damage)
						local character = server.data.get(who)
						if hum.Health <= 0 and character then
							Reward.kill(character, "boar", function()
								return 0
							end)
						end
					end
				end,
			})
			player.Character.HumanoidRootPart.Position = Engine.Vector3.new(0, 3, 0)
			server.send(player, "Finisher", boar, server.now(), 0)
			assert(finisher.busy(player), "the finisher did not start")
			if stays then
				Engine.til("the last blow", function()
					return hum.Health <= 0
				end, 20)
			end
			server.leave(player)
			local left = saved(world)
			Engine.wait(12)
			assert(not finisher.busy(player))
			assert((left.inventory.boar_tusk or 0) == (if stays then 10 else 9), left.inventory.boar_tusk)
			assert(left.coins == (if stays then 109 else 100))
			assert(stays or (hum.Health > 0 and freed == 1), "the enemy is not let go")
		end
	end,
	["a server that closes writes everybody down, and nothing after that counts"] = function()
		local world = Engine.world()
		local server = open(world)
		local people = {}
		for id = 1, 6 do
			local player, p = enter(server, id)
			ready(p)
			people[id] = player
		end
		for id, player in people do
			server.send(player, "ShopBuy", "mira", "carrot", id)
		end
		server.close()
		for id, player in people do
			server.send(player, "ShopBuy", "mira", "carrot", 1)
			local left = saved(world, id)
			assert(left.inventory.carrot == id and left.coins == 100 - id * 4, `player {id}`)
		end
		local after = open(world)
		local _, p = enter(after, 3)
		assert(p.inventory.carrot == 3 and after.kicked[3] == nil)
	end,
	["on two servers at once only the newer one counts, with everything from the older one"] = function()
		local world = Engine.world()
		local first, second = open(world), open(world)
		local here, p = enter(first)
		ready(p)
		first.send(here, "ShopBuy", "mira", "carrot", 2)
		local there, q = enter(second)
		assert(q ~= p and q.inventory.carrot == 2 and q.coins == 92, "the second server has an old state")
		assert(first.kicked[ID] and first.data.get(here) == nil, "the first server still plays")
		-- what the old server still hears changes nothing, and the pelts cannot be sold on both
		first.send(here, "ShopSell", "mira", "wolf_pelt", 9)
		p.coins += 1000
		second.send(there, "ShopSell", "mira", "wolf_pelt", 9)
		second.leave(there)
		local left = saved(world)
		local worth = Items.wolf_pelt.value :: number
		assert(left.coins == 92 + 9 * worth and not left.inventory.wolf_pelt, left.coins)
	end,
	["somebody who leaves before his save has come locks nobody out"] = function()
		local world = Engine.world()
		local server = open(world)
		local player = server.join(ID)
		server.leave(player)
		Engine.wait(3)
		assert(server.data.get(player) == nil)
		local _, p = enter(open(world))
		assert(p.coins == 0)
	end,
	["while the data stores are down nobody gets an empty save in the place of his own"] = function()
		local world = Engine.world()
		local server = open(world)
		local player, p = enter(server)
		ready(p)
		server.leave(player)
		assert(saved(world).coins == 100)
		world.down = true
		local again = server.join(ID)
		Engine.wait(4)
		assert(server.data.get(again) == nil, "he plays without his save")
		world.down = false
		Engine.til("the save", function()
			return server.data.get(again)
		end, 200)
		assert(server.data.get(again).coins == 100)
	end,
	["a save from before armour, bounties and lessons opens with all of them and loses nothing"] = function()
		local world = Engine.world()
		Engine.put(world, ID, {
			slots = {
				{
					race = "undra",
					level = 6,
					xp = 50,
					coins = 321,
					weapon = { id = "iron_staff", upgrade = 2 },
					inventory = { slime_gel = 4 },
					quests = { active = {}, done = { first_blade = true } },
				},
			},
			active = 1,
			spins = 3,
		})
		local server = open(world)
		local player, p = enter(server)
		local function check(one)
			for key in Progression.newProfile() :: any do
				assert((one :: any)[key] ~= nil, `{key} is missing`)
			end
			assert(one.level == 6 and one.coins == 321 and one.weapon.id == "iron_staff" and one.weapon.upgrade == 2)
			assert(one.inventory.slime_gel == 4 and one.quests.done.first_blade)
		end
		check(p)
		server.leave(player)
		check(saved(world))
		assert(Engine.saved(world, ID).spins == 3)
	end,
	["a save that cannot be opened is left as it was and is free for the next server"] = function()
		local world = Engine.world()
		Engine.put(world, ID, { slots = "nothing", active = 1, version = 4 })
		local server = open(world)
		server.join(ID)
		Engine.til("the kick", function()
			return server.kicked[ID]
		end, 60)
		Engine.wait(3)
		local entry = world.saves.PlayerData_v1[tostring(ID)]
		assert(entry.Data.slots == "nothing" and entry.MetaData.ActiveSession == nil)
	end,
}
