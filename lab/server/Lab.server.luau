--!strict
-- lab only (lab/default.project.json): the test panel's server side. Hold any weapon in any tier, put any skill on a
-- key, bring the named NPCs into the yard and set the clock. Never part of the main game.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Items = require(Shared.Data.Items)
local Skills = require(Shared.Data.Skills)
local Net = require(Shared.Net)
local Progression = require(Shared.Rules.Progression)
local SkillTree = require(Shared.Rules.SkillTree)
local Services = ServerScriptService:WaitForChild("Server"):WaitForChild("Services")
local PlayerData = require(Services:WaitForChild("PlayerDataService")) :: any
local CharacterService = require(Services:WaitForChild("CharacterService")) :: any

local TIERS = { wood = true, iron = true, fae = true }
-- where the named NPCs stand, in rows of seven behind the spawn, facing the middle of the lab
local YARD = Vector3.new(-36, 0, 90)
local YARD_STEP = 12
local YARD_ROW = 7

local function hold(p: Progression.Profile, id: string)
	if p.weapon.id == id then
		return
	end
	-- the lab ignores the race's weapon group so every weapon can be tried by every race
	if p.weapon.id ~= "" then
		p.weapons[p.weapon.id] = p.weapon.upgrade
	end
	local upgrade = p.weapons[id] or 0
	p.weapons[id] = nil
	p.weapon = { id = id, upgrade = upgrade }
end

local function weaponOfType(weaponType: string): string?
	for id, item in Items do
		if item.kind == "weapon" and item.weaponType == weaponType then
			return id
		end
	end
	return nil
end

Net.event("LabWeapon").OnServerEvent:Connect(function(player: Player, id: unknown, tier: unknown)
	local p = PlayerData.get(player) :: Progression.Profile?
	if type(id) ~= "string" or type(tier) ~= "string" or not p then
		return
	end
	local item = Items[id]
	if not item or item.kind ~= "weapon" or not TIERS[tier] then
		return
	end
	hold(p, id)
	CharacterService.previewTier(player, if tier == item.tier then nil else tier)
	PlayerData.changed(player)
end)

Net.event("LabSkill").OnServerEvent:Connect(function(player: Player, slot: unknown, id: unknown)
	local p = PlayerData.get(player) :: Progression.Profile?
	if type(slot) ~= "string" or type(id) ~= "string" or not p then
		return
	end
	local skill = Skills[id]
	if not skill or skill.race ~= p.race then
		return
	end
	if not p.skills.unlocked[id] then
		-- the whole tree costs more points than a lower level has
		p.level, p.xp = Progression.MAX_LEVEL, 0
		SkillTree.max(p.skills, p.race)
	end
	-- a skill made for one weapon type only fires with that weapon in hand
	local needs = skill.weapon
	local heldItem = Items[p.weapon.id]
	if needs and not (heldItem and heldItem.weaponType == needs) then
		local weapon = weaponOfType(needs)
		if weapon then
			hold(p, weapon)
		end
	end
	local ok, why = SkillTree.equip(p.skills, slot, id)
	if not ok then
		warn(`Lab: {id} on {slot}: {why}`)
	end
	CharacterService.refresh(player, true)
	PlayerData.changed(player)
end)

local function bringNpcs()
	local folder = workspace:FindFirstChild("Npcs")
	if not folder then
		return 0
	end
	local models = folder:GetChildren()
	table.sort(models, function(a, b)
		return a.Name < b.Name
	end)
	local placed = 0
	for _, m in models do
		if m:IsA("Model") then
			local lift = m:GetAttribute("Lift")
			local column, line = placed % YARD_ROW, placed // YARD_ROW
			local at = YARD
				+ Vector3.new(column * YARD_STEP, if type(lift) == "number" then lift else 3, line * YARD_STEP)
			m:PivotTo(CFrame.lookAt(at, Vector3.new(0, at.Y, 0)))
			local look = (Vector3.new(0, at.Y, 0) - at).Unit
			m:SetAttribute("Yaw", math.atan2(-look.X, -look.Z))
			-- NpcMotion.client reads the home facing when a model arrives, so hand it over again
			m.Parent = nil
			m.Parent = folder
			placed += 1
		end
	end
	return placed
end

Net.event("LabNpcs").OnServerEvent:Connect(function()
	bringNpcs()
end)

Net.event("LabClock").OnServerEvent:Connect(function(_, hour: unknown)
	workspace:SetAttribute("ClockOverride", if type(hour) == "number" then math.clamp(hour, 0, 24) else nil)
end)

-- NpcRigService builds the named NPCs at their map posts, far off in the empty lab; walk them in once they stand
task.spawn(function()
	local folder = workspace:WaitForChild("Npcs", 60)
	if not folder then
		return
	end
	local last, still = -1, 0
	while still < 3 do
		task.wait(1)
		local count = #folder:GetChildren()
		still = if count == last and count > 0 then still + 1 else 0
		last = count
	end
	print(`Lab: {bringNpcs()} named NPCs brought to the yard`)
end)

Players.PlayerAdded:Connect(function(player)
	player:SetAttribute("Lab", true)
end)
