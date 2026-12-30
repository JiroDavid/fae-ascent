local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local Features = require("../src/shared/Features")
local CombatMeshes = require("../src/shared/Data/CombatMeshes")
local HeldWeapons = require("../src/shared/Data/HeldWeapons")

local function storage(flag: boolean?): any
	local folder = roblox.Instance.new("Folder")
	if flag ~= nil then
		local lab = roblox.Instance.new("BoolValue")
		lab.Name = "LabMode"
		lab.Value = flag
		lab.Parent = folder
	end
	return folder
end

-- the first lines of a script, where an entry guard has to be
local function head(path: string, lines: number): string
	local all = string.split(fs.readFile(path), "\n")
	return table.concat(all, "\n", 1, math.min(lines, #all))
end

local GUARD = 'if not require%(Shared:WaitForChild%("Features"%)%)%.Combat then\n\treturn\nend'

return {
	["combat is off without LabMode"] = function()
		assert(Features.read(nil).Combat == false)
		assert(Features.read(storage(nil)).Combat == false)
		assert(Features.read(storage(nil)).Lab == false)
	end,
	["combat is on in the lab"] = function()
		local lab = Features.read(storage(true))
		assert(lab.Combat == true and lab.Lab == true)
	end,
	["a LabMode set to false keeps combat off"] = function()
		assert(Features.read(storage(false)).Combat == false)
	end,
	["outside a place (tests) combat is off"] = function()
		assert(Features.Combat == false and Features.Lab == false)
	end,
	["combat client scripts return early before loading anything else"] = function()
		for _, name in { "Combat", "SkillTree", "StatusFx", "XpOrbs" } do
			local top = head(`src/client/{name}.client.luau`, 16)
			assert(string.find(top, GUARD), `{name}.client has no Features.Combat guard at the top`)
		end
		local explore = head("src/client/Explore.client.luau", 14)
		assert(
			string.find(explore, 'if require%(Shared:WaitForChild%("Features"%)%)%.Combat then\n\treturn\nend'),
			"Explore.client must stand aside when combat is on"
		)
	end,
	["the server starts mobs, combat and their meshes only with combat on"] = function()
		local init = fs.readFile("src/server/init.server.luau")
		local block = string.match(init, "if Features%.Combat then\n(.-)\nend")
		assert(block, "init.server has no Features.Combat block")
		for _, service in { "CombatAssets", "MobService", "CombatService" } do
			assert(string.find(block, `Services.{service}`, 1, true), `{service} is not inside the combat block`)
			local outside = string.gsub(init, "if Features%.Combat then\n.-\nend", "")
			assert(
				not string.find(outside, `Services.{service}`, 1, true),
				`{service} is also required outside the block`
			)
		end
		local skills = fs.readFile("src/server/Services/SkillService.luau")
		local gate = string.find(skills, "if not Features.Combat then", 1, true)
		local unlock = string.find(skills, '"UnlockSkill"', 1, true)
		local choose = string.find(skills, '"ChooseRace"', 1, true)
		assert(
			gate and unlock and choose and choose < gate and gate < unlock,
			"SkillService must keep ChooseRace and gate the rest"
		)
	end,
	["no other server service requires the combat services"] = function()
		for _, file in fs.readDir("src/server/Services") do
			-- the relics only come with the Tally, which needs combat
			if file == "CombatService.luau" or file == "MobService.luau" or file == "RelicService.luau" then
				continue
			end
			local source = fs.readFile(`src/server/Services/{file}`)
			for _, service in { "CombatService", "MobService", "StatusService" } do
				assert(
					not string.find(source, `script.Parent.{service}`, 1, true),
					`{file} requires {service}, which does not start without combat`
				)
			end
		end
	end,
	["quests are off by default, in the lab too"] = function()
		assert(Features.Quests == false)
		assert(Features.read(nil).Quests == false)
		assert(Features.read(storage(nil)).Quests == false)
		assert(Features.read(storage(true)).Quests == false)
	end,
	["a QuestsMode BoolValue set to true turns quests on"] = function()
		local folder = storage(nil)
		local flag = roblox.Instance.new("BoolValue")
		flag.Name = "QuestsMode"
		flag.Value = true
		flag.Parent = folder
		assert(Features.read(folder).Quests == true and Features.read(folder).Combat == false)
		flag.Value = false
		assert(Features.read(folder).Quests == false)
	end,
	["the main place has every switch, all of them off, and never the lab's"] = function()
		local project = require("@lune/serde").decode("json", fs.readFile("default.project.json"))
		local shared = project.tree.ReplicatedStorage
		for _, name in { "CombatMode", "QuestsMode", "RoutesMode", "ArenasMode" } do
			local flag = shared[name]
			assert(flag and flag["$className"] == "BoolValue", `{name} is missing`)
			assert(flag["$properties"].Value == false, `{name} is on`)
		end
		assert(shared.LabMode == nil, "LabMode belongs to the lab")
	end,
	["CombatMode turns combat on without the lab, RoutesMode only the routes"] = function()
		local function with(name)
			local folder = storage(nil)
			local flag = roblox.Instance.new("BoolValue")
			flag.Name, flag.Value = name, true
			flag.Parent = folder
			return folder
		end
		local combat = Features.read(with("CombatMode"))
		assert(combat.Combat and not combat.Lab and not combat.Quests and not combat.Routes)
		local routes = Features.read(with("RoutesMode"))
		assert(routes.Routes and not routes.Combat and not routes.Lab)
		assert(Features.Routes == false)
		local arenas = Features.read(with("ArenasMode"))
		assert(arenas.Arenas and not arenas.Combat and not arenas.Routes and Features.Arenas == false)
	end,
	["a chair leaves the skill keys alone in a fight"] = function()
		local seats = fs.readFile("src/server/Services/SeatService.luau")
		local key = string.match(seats, "prompt.KeyboardKeyCode = Enum.KeyCode.(%w+)") :: string
		assert(key)
		for _, file in fs.readDir("src/client") do
			if string.find(file, "%.luau$") then
				local source = fs.readFile(`src/client/{file}`)
				assert(not string.find(source, `KeyCode%.{key}%f[%W]`), `{file} uses {key} as well`)
			end
		end
	end,
	["the quest client and server entry points guard on Features.Quests"] = function()
		local top = head("src/client/Quests.client.luau", 12)
		assert(
			string.find(top, 'if not require%(Shared:WaitForChild%("Features"%)%)%.Quests then\n\treturn\nend'),
			"Quests.client has no Features.Quests guard at the top"
		)
		local init = fs.readFile("src/server/init.server.luau")
		local block = string.match(init, "if Features%.Quests then\n(.-)\nend")
		assert(
			block and string.find(block, "Services.NpcService", 1, true),
			"NpcService must start only with quests on"
		)
		local outside = string.gsub(init, "if Features%.Quests then\n.-\nend", "")
		assert(not string.find(outside, "Services.NpcService", 1, true), "NpcService is also started outside the block")
		local gather = fs.readFile("src/server/Services/GatherService.luau")
		assert(
			string.find(gather, "if Features.Quests then\n\t\t\t\tQuest.record", 1, true),
			"GatherService must record quest progress only with quests on"
		)
		local hud = fs.readFile("src/client/Hud.client.luau")
		assert(
			string.find(hud, "if Features.Quests then Guide.target(", 1, true),
			"the HUD guide trail must follow quests only with quests on"
		)
		for _, file in fs.readDir("src/server/Services") do
			if file ~= "NpcService.luau" then
				local source = fs.readFile(`src/server/Services/{file}`)
				for _, remote in { '"AcceptQuest"', '"TurnInQuest"' } do
					assert(not string.find(source, remote, 1, true), `{file} serves {remote} outside NpcService`)
				end
			end
		end
	end,
	["every quest NPC has lines to say with quests off"] = function()
		-- NpcCast needs the engine, so its quest roles are the ids in Npcs.luau
		local Npcs = require("../src/shared/Data/Npcs")
		local NpcLines = require("../src/shared/Data/NpcLines")
		for id in Npcs do
			local lines = NpcLines.named[id] or NpcLines.quest[id]
			assert(lines and #lines > 0, `{id} has nothing to say without quests`)
		end
	end,
	["every held weapon mesh can be rebuilt in the lab"] = function()
		local known: { [string]: boolean } = {}
		for _, entry in CombatMeshes.list do
			known[(entry.folder or "") .. "/" .. entry.name] = true
		end
		for kind, tiers in HeldWeapons.types do
			for tier, meshes in tiers do
				for _, mesh in meshes do
					assert(
						known["HeldWeapons/" .. mesh.mesh],
						`{kind} {tier}: {mesh.mesh} has no asset id in CombatMeshes`
					)
				end
			end
		end
		assert(known["/Oni"] and known["/Katana"], "Oni and Katana must be listed")
	end,
}
