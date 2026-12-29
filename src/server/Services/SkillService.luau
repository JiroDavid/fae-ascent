--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Features = require(ReplicatedStorage.Shared.Features)
local Ranks = require(ReplicatedStorage.Shared.Data.Ranks)
local Net = require(ReplicatedStorage.Shared.Net)
local Progression = require(ReplicatedStorage.Shared.Rules.Progression)
local Meal = require(ReplicatedStorage.Shared.Rules.Meal)
local Race = require(ReplicatedStorage.Shared.Rules.Race)
local RateLimit = require(ReplicatedStorage.Shared.Rules.RateLimit)
local SkillTree = require(ReplicatedStorage.Shared.Rules.SkillTree)
local Stats = require(ReplicatedStorage.Shared.Rules.Stats)
local Weapon = require(ReplicatedStorage.Shared.Rules.Weapon)
local PlayerData = require(script.Parent.PlayerDataService)
local CharacterService = require(script.Parent.CharacterService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)

local SkillService = {}

function SkillService.start()
	local requests: { [Player]: { number } } = {}
	local eaten: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		requests[player], eaten[player] = nil, nil
	end)

	local function handle(remote: string, act: (Progression.Profile, unknown, unknown, Player) -> boolean)
		Net.event(remote).OnServerEvent:Connect(function(player: Player, first: unknown, second: unknown)
			local times = requests[player] or {}
			requests[player] = times
			local character = PlayerData.get(player)
			if not RateLimit.allow(times, os.clock(), 5, 1) or not character then
				return
			end
			if act(character, first, second, player) then
				CharacterService.refresh(player, true)
				PlayerData.changed(player)
			end
		end)
	end

	-- free pick until race spins exist; only Studio may change a race already chosen
	handle("ChooseRace", function(character, id, _, player)
		if type(id) ~= "string" then
			return false
		end
		local ok = Race.choose(character, id, RunService:IsStudio())
		if ok then
			AnalyticsLog.step(player, "choose race")
			AnalyticsLog.floor(player, "choose race")
			AnalyticsLog.event(player, "Race chosen")
		end
		return ok
	end)
	-- the skill tree and weapons are built in the lab until combat comes back, so their remotes do not exist here
	if not Features.Combat then
		return
	end
	handle("UnlockSkill", function(character, id, _, player)
		if type(id) ~= "string" then
			return false
		end
		local ok = SkillTree.unlock(character.skills, character.race, character.level, id)
		if ok then
			AnalyticsLog.event(player, "Skill learned", 1, { "Skill - " .. id })
		end
		return ok
	end)
	local newGod = Net.event("NewGod")
	handle("RankUp", function(character, _, _, player)
		local ok = SkillTree.rankUp(character.skills, character.race)
		if ok then
			AnalyticsLog.event(player, "Rank reached", character.skills.rank)
		end
		if ok and character.skills.rank == #Ranks then
			newGod:FireAllClients(player.DisplayName, character.race)
		end
		return ok
	end)
	-- an empty id clears the slot
	handle("EquipSkill", function(character, slot, id)
		if type(slot) ~= "string" or type(id) ~= "string" then
			return false
		end
		local ok = if id == ""
			then SkillTree.clearSlot(character.skills, slot)
			else SkillTree.equip(character.skills, slot, id)
		return ok
	end)
	handle("EquipWeapon", function(character, id)
		if type(id) ~= "string" then
			return false
		end
		local ok = Weapon.equip(character, id)
		return ok
	end)
	-- an empty id takes the armour off
	handle("WearArmour", function(character, id)
		if type(id) ~= "string" then
			return false
		end
		local ok = Stats.wear(character, id)
		return ok
	end)
	handle("SpendPoint", function(character, name, count)
		if type(name) ~= "string" or type(count) ~= "number" then
			return false
		end
		local ok = Stats.spend(character, name, count)
		return ok
	end)
	handle("ResetPoints", function(character)
		Stats.reset(character)
		return true
	end)
	handle("UseItem", function(character, id, _, player)
		local char = player.Character
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		if type(id) ~= "string" or not hum or hum.Health <= 0 then
			return false
		end
		local mana, most = player:GetAttribute("Mana") :: number?, player:GetAttribute("MaxMana") :: number?
		local full = if mana and most and most > 0 then mana / most else 1
		local now = os.clock()
		local meal = Meal.eat(character, id, now, eaten[player], hum.Health / hum.MaxHealth, full)
		if not meal then
			return false
		end
		eaten[player] = now
		hum.Health = math.min(hum.MaxHealth, hum.Health + hum.MaxHealth * meal.health)
		if mana and most then
			player:SetAttribute("Mana", math.min(most, mana + most * meal.mana))
		end
		return true
	end)
	if RunService:IsStudio() then
		handle("DevMaxTree", function(character)
			if character.race == "" then
				return false
			end
			-- the whole tree costs more points than a lower level has
			character.level, character.xp = Progression.MAX_LEVEL, 0
			SkillTree.max(character.skills, character.race)
			return true
		end)
	end
	handle("RespecSkills", function(character)
		SkillTree.respec(character.skills, character.race)
		return true
	end)
end

return SkillService
