-- thrown to the ground by the heaviest blows: rarely, never over an edge, and nothing touches him until he stands
local roblox = require("@lune/roblox")

local Clips = require("../src/shared/Data/Clips/life") :: any
local Engine = require("./fake/engine")
local Knock = require("../src/shared/Rules/Knock")
local Mobs = require("../src/shared/Data/Mobs") :: any
local NewMobs = require("../src/shared/Data/NewMobs")

local V = roblox.Vector3
local THROWS = {
	oni = "slam",
	cloister_oni = "slam",
	bramble_witch = "vault",
	bramble_witch_new = "vault",
	thorn_golem = "heart",
	thorn_golem_new = "heart",
}
NewMobs.dress(THROWS)

-- dry: how far the ground goes on, floor: its height, nothing for none
local function open(how: { dry: number?, floor: number?, wet: boolean? }): (any, any, any)
	local granted = {}
	local server = Engine.server(Engine.world(), {
		stubs = {
			MoveGuard = setmetatable({
				grant = function(_, studs)
					table.insert(granted, studs)
				end,
			}, {
				__index = function()
					return function() end
				end,
			}),
			Walls = {
				floor = function()
					return how.floor
				end,
				wet = function()
					return how.wet == true
				end,
				room = function(_, _, distance)
					return distance
				end,
				dry = function(_, _, distance)
					return math.min(distance, how.dry or math.huge)
				end,
			},
		},
		services = { CollectionService = {} },
	})
	server.service("DodgeService").start()
	local service = server.service("KnockService")
	service.start()
	local player = server.join(1)
	local char = player.Character
	char.Humanoid.HipHeight = 2
	char.HumanoidRootPart.Size = V.new(2, 2, 1)
	char.HumanoidRootPart.Position = V.new(0, 3, 0)
	return server, service, player
end
local FROM = V.new(0, 3, 5)
local function safe(server, player): boolean
	return server.service("PlayerGuard").protected(player, server.workspace:GetServerTimeNow())
end

return {
	["only the slam of the oni and the heaviest blow of each boss throw anybody"] = function()
		local count = 0
		for kind, mob in Mobs do
			-- the fights that are rows say in their timing tables what throws
			if (mob :: any).fight then
				continue
			end
			for name, attack in mob.attacks or {} do
				if attack.knock then
					count += 1
					assert(THROWS[kind] == name and attack.blow == "heavy", `{kind} {name}`)
				end
			end
		end
		assert(count == 7)
		for _, boss in { "bramble_witch", "thorn_golem" } do
			for name, attack in Mobs[boss].attacks do
				assert(attack.knock or attack.damage < Mobs[boss].attacks[THROWS[boss]].damage, name)
			end
		end
	end,
	["he is carried away from the blow, and everybody near hears where to"] = function()
		local server, service, player = open({ floor = 0 })
		server.join(2)
		assert(service.throw(player, FROM) and service.down(player) and safe(server, player))
		local sent = server.remotes.Knocked.sent
		assert(#sent == 2)
		assert((sent[1][2] - V.new(0, 3, -Knock.FAR)).Magnitude < 0.01 and sent[1][3].Z > 0.99)
	end,
	["not again within eight seconds"] = function()
		local server, service, player = open({ floor = 0 })
		assert(service.throw(player, FROM))
		Engine.wait(Knock.EVERY - 0.5)
		assert(not service.throw(player, FROM) and not service.down(player) and not safe(server, player))
		Engine.wait(0.6)
		assert(service.throw(player, FROM))
	end,
	["nothing touches him until he stands, and no longer"] = function()
		local server, service, player = open({ floor = 0 })
		service.throw(player, FROM)
		Engine.wait(Knock.STANDS - 0.05)
		assert(safe(server, player) and service.down(player))
		Engine.wait(0.05 + Knock.LATE + 0.05)
		assert(not safe(server, player) and not service.down(player))
	end,
	["a body that walks off instead of lying there is not safe"] = function()
		local server, service, player = open({ floor = 0 })
		service.throw(player, FROM)
		player.Character.HumanoidRootPart.Position = V.new(30, 3, 0)
		assert(not safe(server, player))
	end,
	["a roll gets him up at once"] = function()
		local server, service, player = open({ floor = 0 })
		service.throw(player, FROM)
		Engine.wait(Knock.AIR)
		server.send(player, "Traverse", "roll_b")
		assert(not service.down(player))
		-- from here on it is the roll that protects him, for as long as a roll does
		Engine.wait(0.5)
		assert(not safe(server, player))
	end,
	["never over an edge: he falls where the ground ends"] = function()
		local server, service, player = open({ floor = 0, dry = 4 })
		assert(service.throw(player, FROM))
		assert(math.abs(server.remotes.Knocked.sent[1][2].Z + (4 - Knock.MARGIN)) < 0.01)
		server, service, player = open({ floor = 0, dry = 0 })
		assert(service.throw(player, FROM) and math.abs(server.remotes.Knocked.sent[1][2].Z) < 0.01)
	end,
	["in the air, in water, on a seat or beaten nobody is thrown"] = function()
		for _, how in { { floor = -9 }, {}, { floor = 0, wet = true } } :: { any } do
			local _, service, player = open(how)
			assert(not service.throw(player, FROM))
		end
		local _, service, player = open({ floor = 0 })
		player.Character.Humanoid.Sit = true
		assert(not service.throw(player, FROM))
		player.Character.Humanoid.Sit = false
		player.Character.Humanoid.Health = 0
		assert(not service.throw(player, FROM))
	end,
	["one lane without ground is enough to stop him"] = function()
		assert(Knock.far({ 20, 20, 20 }, 20) == Knock.FAR and Knock.far({ 20, 3, 20 }, 20) == 3 - Knock.MARGIN)
		assert(Knock.far({ 20, 20, 20 }, 2) == 2 and Knock.far({ 0, 20, 20 }, 20) == 0)
	end,
	["he arrives in time, and lies as he gets up"] = function()
		local left, t = Knock.FAR, 0
		while t < Knock.AIR do
			left -= Knock.pace(left, t, 1 / 60) / 60
			t += 1 / 60
		end
		assert(math.abs(left) < 0.05, left)
		assert(math.abs(Clips.knocked.length - Knock.LIES) < 1e-3)
		assert(math.abs(Clips.knocked.marks.ground - Knock.AIR) < 1e-3)
		assert(math.abs(Knock.LIES + Clips.rise_up.marks.open - Knock.STANDS) < 1e-3)
	end,
	["who lies on the ground starts no blow, no shot and no finisher"] = function()
		local fs = require("@lune/fs")
		for name, count in { CombatService = 2, FinisherService = 1 } do
			local _, found =
				string.gsub(fs.readFile(`src/server/Services/{name}.luau`), "KnockService%.down%(player%)", "")
			assert(found == count, name)
		end
	end,
}
