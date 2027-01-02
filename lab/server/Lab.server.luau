--!strict
-- lab only (lab/default.project.json): the test panel's server side. Hold any weapon in any tier, put any skill on a
-- key, bring the named NPCs into the yard and set the clock. Never part of the main game.
-- For the animation work: switch race with its weapon and kit in hand, slow motion, free casting, and a performer that
-- shows any kit move from the outside through the same remote other players are drawn with.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Gear = require(Shared.Data.Gear)
local Items = require(Shared.Data.Items)
local KitIndex = require(Shared.Data.KitIndex)
local Races = require(Shared.Data.Races)
local Relics = require(Shared.Data.Relics)
local Skills = require(Shared.Data.Skills)
local Net = require(Shared.Net)
local Progression = require(Shared.Rules.Progression)
local Race = require(Shared.Rules.Race)
local Relic = require(Shared.Rules.Relic)
local Weapon = require(Shared.Rules.Weapon)
local FairFight = require(Shared.Rules.FairFight)
local Loadout = require(Shared.Rules.Loadout)
local SkillTree = require(Shared.Rules.SkillTree)
local Services = ServerScriptService:WaitForChild("Server"):WaitForChild("Services")
local PlayerData = require(Services:WaitForChild("PlayerDataService")) :: any
local CharacterService = require(Services:WaitForChild("CharacterService")) :: any
local CombatService = require(Services:WaitForChild("CombatService")) :: any
local SixBody = require(Services:WaitForChild("SixBody")) :: any
local MobService = require(Services:WaitForChild("MobService")) :: any
local NpcRigService = require(Services:WaitForChild("NpcRigService")) :: any

-- every key at every level, the fair fight puts him far below the top
Loadout.everything = true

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

-- highest level and every move learned: at level 1 the enemies here end a test in a few blows
local function top(p: Progression.Profile)
	p.level, p.xp = Progression.MAX_LEVEL, 0
	SkillTree.max(p.skills, p.race)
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
	local kind = Weapon.typeOf(id)
	-- a weapon belongs to a race, so the race comes along
	if kind and not Weapon.canUse(p.race, id) then
		Race.choose(p, kind.race, true)
		top(p)
		CharacterService.refresh(player, true)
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
	if player:GetAttribute("LabAttack") then
		-- in a fair fight he keeps his level
		p.skills.unlocked[id] = true
	elseif not p.skills.unlocked[id] then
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


-- whoever joins has it all: level, moves, weapons, armour, outfits, relics, and health for long tests
local HEALTH = 20

-- Fair fight (on until he turns it off): at a boss or monster his health, defence and damage are those of the player
-- the fight is made for. LabFoe is where he last travelled, LabTries counts the goes at it, LabAttack says it is in
-- force and what his weapon is worth
local kept: { [Player]: FairFight.Kept } = {}

-- full health and mana once CharacterService has put the new numbers on him
local function whole(player: Player)
	CharacterService.refresh(player)
	PlayerData.changed(player)
	local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if hum and hum.Health > 0 then
		hum.Health = hum.MaxHealth
	end
	task.delay(0.4, function()
		player:SetAttribute("Mana", player:GetAttribute("MaxMana") or 100)
	end)
end

local function enter(player: Player, p: Progression.Profile, kind: string)
	if not kept[player] then
		kept[player] = FairFight.keep(p)
		player:SetAttribute("LabFree", nil)
	end
	FairFight.apply(p, kind)
	player:SetAttribute("LabHealth", 1)
	player:SetAttribute("LabAttack", FairFight.attack(kind))
	whole(player)
end

local function leave(player: Player)
	local was = kept[player]
	local p = PlayerData.get(player) :: Progression.Profile?
	if not was or not p then
		return
	end
	kept[player] = nil
	FairFight.restore(p, was)
	top(p)
	player:SetAttribute("LabHealth", HEALTH)
	player:SetAttribute("LabAttack", nil)
	whole(player)
end

-- a new go at where he last went: his numbers, the enemy whole again, and there he stands
local function attempt(player: Player)
	local p = PlayerData.get(player) :: Progression.Profile?
	local kind = player:GetAttribute("LabFoe") :: string?
	if not p or p.race == "" or not kind or player:GetAttribute("LabFair") ~= true then
		return
	end
	enter(player, p, kind)
	MobService.labReset(kind)
	workspace:SetAttribute("LabGoTo", kind)
end

Net.event("LabFair").OnServerEvent:Connect(function(player: Player, on: unknown)
	player:SetAttribute("LabFair", on == true)
	if on == true then
		player:SetAttribute("LabTries", if player:GetAttribute("LabFoe") then 1 else nil)
		attempt(player)
	else
		player:SetAttribute("LabTries", nil)
		leave(player)
	end
end)

local function watch(player: Player)
	player:SetAttribute("LabFair", true)
	local fell = false
	local function came(char: Model)
		local hum = char:WaitForChild("Humanoid", 10) :: Humanoid?
		if not hum then
			return
		end
		hum.Died:Once(function()
			if player:GetAttribute("LabAttack") and player:GetAttribute("LabFoe") then
				fell = true
				player:SetAttribute("LabTries", ((player:GetAttribute("LabTries") :: number?) or 1) + 1)
			end
		end)
		if fell then
			fell = false
			-- the engine sets the new body on the spawn and the game dresses it first
			task.wait(1)
			if player.Character == char then
				attempt(player)
			end
		end
	end
	player.CharacterAdded:Connect(came)
	if player.Character then
		task.spawn(came, player.Character)
	end
end
Players.PlayerAdded:Connect(watch)
for _, player in Players:GetPlayers() do
	task.spawn(watch, player)
end
Players.PlayerRemoving:Connect(function(player)
	kept[player] = nil
end)

local function everything(player: Player)
	player:SetAttribute("LabHealth", HEALTH)
	while player.Parent and not PlayerData.get(player) do
		task.wait(0.2)
	end
	local p = PlayerData.get(player) :: Progression.Profile?
	if not p then
		return
	end
	for id, item in Items do
		if item.kind == "weapon" then
			if p.weapon.id ~= id then
				p.weapons[id] = p.weapons[id] or 0
			end
		else
			p.inventory[id] = math.max(p.inventory[id] or 0, 99)
		end
	end
	for kind in Relics do
		p.book.relics[kind] = Relic.RANKS
	end
	p.coins = math.max(p.coins, 1000000)
	if p.race ~= "" and not kept[player] then
		top(p)
	end
	CharacterService.refresh(player)
	PlayerData.changed(player)
end
Players.PlayerAdded:Connect(everything)
for _, player in Players:GetPlayers() do
	task.spawn(everything, player)
end

-- a race with everything it fights with: its own weapon in hand, so its kit is on the keys at once
Net.event("LabRace").OnServerEvent:Connect(function(player: Player, id: unknown)
	local p = PlayerData.get(player) :: Progression.Profile?
	local race = if type(id) == "string" then Races[id] else nil
	if not race or not p then
		return
	end
	if p.race ~= id then
		Race.choose(p, id :: string, true)
	end
	local foe = player:GetAttribute("LabFoe") :: string?
	if kept[player] and foe then
		FairFight.apply(p, foe)
	else
		top(p)
	end
	hold(p, race.training)
	CharacterService.refresh(player, true)
	player:SetAttribute("Mana", player:GetAttribute("MaxMana") or 100)
	PlayerData.changed(player)
end)

-- the same light every time, or two screenshots cannot be compared
workspace:SetAttribute("WeatherOverride", "sunny")
workspace:SetAttribute("ClockOverride", 13)

-- slow motion for looking at animation: moves, falling and dummies slow down together, on every machine
local GRAVITY = workspace.Gravity
Net.event("LabTravel").OnServerEvent:Connect(function(player: Player, place: unknown)
	if type(place) ~= "string" or #place >= 40 then
		return
	end
	if FairFight.knows(place) then
		player:SetAttribute("LabFoe", place)
		player:SetAttribute("LabTries", if player:GetAttribute("LabFair") == true then 1 else nil)
		if player:GetAttribute("LabFair") == true then
			attempt(player)
			return
		end
	else
		player:SetAttribute("LabFoe", nil)
		player:SetAttribute("LabTries", nil)
		leave(player)
	end
	workspace:SetAttribute("LabGoTo", place)
end)

Net.event("LabSpeed").OnServerEvent:Connect(function(_, speed: unknown)
	if type(speed) ~= "number" or speed ~= speed then
		return
	end
	speed = math.clamp(speed, 0.05, 1)
	workspace:SetAttribute("LabSpeed", speed)
	workspace.Gravity = GRAVITY * (speed :: number) ^ 2
end)

Net.event("LabFree").OnServerEvent:Connect(function(player: Player, on: unknown)
	player:SetAttribute("LabFree", if on == true then true else nil)
end)

-- the performer stands east of the dummies and does the moves you ask for
local STAGE = CFrame.new(0, 3, 14) * CFrame.Angles(0, math.rad(180), 0)
local building = false
local function performer(race: string, kind: string?): Model?
	local old = workspace:FindFirstChild("Performer")
	if old and old:GetAttribute("Race") == race and old:GetAttribute("Body6") == kind then
		return old :: Model
	end
	if building then
		return nil
	end
	building = true
	if old then
		old:Destroy()
	end
	-- the proportions Wardrobe.luau gives every player, the ones the clips are drawn on
	local desc = Instance.new("HumanoidDescription")
	desc.BodyTypeScale, desc.ProportionScale = 0, 0
	local model = Players:CreateHumanoidModelFromDescriptionAsync(desc, Enum.HumanoidRigType.R6)
	building = false
	model.Name = "Performer"
	model:SetAttribute("Race", race)
	model:SetAttribute("WeaponType", KitIndex.kits[race].weapon)
	local tint = Races[race].colour
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Color = if string.find(d.Name, "Left")
				then Color3.fromRGB(96, 104, 122)
				else Color3.fromRGB(tint[1], tint[2], tint[3]):Lerp(Color3.fromRGB(150, 150, 156), 0.45)
			d.Anchored = d.Name == "HumanoidRootPart"
		end
	end
	model.PrimaryPart = model:FindFirstChild("HumanoidRootPart") :: BasePart
	model:PivotTo(STAGE)
	SixBody.fit(model, kind)
	model.Parent = workspace
	CharacterService.armModel(model, race, Races[race].training)
	return model
end

Net.event("LabPerform").OnServerEvent:Connect(function(player: Player, id: unknown)
	for race, kit in KitIndex.kits do
		if type(id) == "string" and kit.moves[id] then
			local fresh = workspace:FindFirstChild("Performer")
			local model = performer(race, SixBody.wanted(player))
			if model then
				if model ~= fresh then
					-- the clients have to see the body before they can pose it
					task.wait(1)
				end
				CombatService.show(model, id, workspace:GetAttribute("LabSpeed") or 1)
			end
			return
		end
	end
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
			NpcRigService.moved(m.Name, at)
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

-- a new lab save has no race, and the race screen would cover every recording. Set LabRaceStart on Workspace to change it
local function begin(player: Player)
	player:SetAttribute("Lab", true)
	local p: Progression.Profile? = nil
	while not p and player.Parent do
		task.wait(0.2)
		p = PlayerData.get(player) :: Progression.Profile?
	end
	if not p then
		return
	end
	if p.race == "" then
		local wanted = workspace:GetAttribute("LabRaceStart")
		local id = if type(wanted) == "string" and Races[wanted] then wanted else "cindren"
		Race.choose(p, id, true)
		hold(p, Races[id].training)
	end
	top(p)
	CharacterService.refresh(player, true)
	PlayerData.changed(player)
end

Players.PlayerAdded:Connect(begin)
for _, player in Players:GetPlayers() do
	task.spawn(begin, player)
end

-- workspace attribute LabItems = n: n of everything in the first player's bag, every weapon and enough coins
workspace:GetAttributeChangedSignal("LabItems"):Connect(function()
	local n = workspace:GetAttribute("LabItems")
	local player = Players:GetPlayers()[1]
	local p = player and PlayerData.get(player) :: Progression.Profile?
	if type(n) ~= "number" or not p then
		return
	end
	p.coins += 5000
	for id, item in Items do
		if item.kind ~= "weapon" then
			p.inventory[id] = n
		elseif p.weapon.id ~= id then
			p.weapons[id] = p.weapons[id] or 0
		end
	end
	PlayerData.changed(player)
	workspace:SetAttribute("LabItems", nil)
end)

-- workspace attribute LabGear = a set of Data/Gear ("warden"): the first player gets the weapon of his race from it in
-- the hand, and what it takes to make another
workspace:GetAttributeChangedSignal("LabGear"):Connect(function()
	local set = Gear.byId[tostring(workspace:GetAttribute("LabGear"))]
	local player = Players:GetPlayers()[1]
	local p = player and PlayerData.get(player) :: Progression.Profile?
	if not set or not player or not p then
		return
	end
	workspace:SetAttribute("LabGear", nil)
	local race = Races[p.race]
	local id = race and Gear.weapon(set, Items[race.training].weaponType :: string)
	if not id or not Items[id] then
		warn("LabGear: pick a race first, and the set's material has to be in Items")
		return
	end
	p.level = math.max(p.level, set.level)
	p.coins += Gear.COST.coins
	p.inventory[set.material] = Gear.COST.material
	p.inventory[Gear.trophy(set)] = 1
	p.inventory.fae_dust, p.inventory.iron_bar = Gear.COST.fae_dust, Gear.COST.iron_bar
	Weapon.give(p, id)
	Weapon.equip(p, id)
	PlayerData.changed(player)
	CharacterService.refresh(player)
end)
