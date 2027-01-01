--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Features = require(ReplicatedStorage.Shared.Features)
local ItemModel = require(ReplicatedStorage.Shared.ItemModel)
local Items = require(ReplicatedStorage.Shared.Data.Items)
local Races = require(ReplicatedStorage.Shared.Data.Races)
local WeaponTypes = require(ReplicatedStorage.Shared.Data.WeaponTypes)
local Imbue = require(ReplicatedStorage.Shared.Rules.Imbue)
local Look = require(ReplicatedStorage.Shared.Rules.Look)
local Progression = require(ReplicatedStorage.Shared.Rules.Progression)
local Relic = require(ReplicatedStorage.Shared.Rules.Relic)
local Relics = require(ReplicatedStorage.Shared.Data.Relics)
local RateLimit = require(ReplicatedStorage.Shared.Rules.RateLimit)
local SkillTree = require(ReplicatedStorage.Shared.Rules.SkillTree)
local Stats = require(ReplicatedStorage.Shared.Rules.Stats)
local Weapon = require(ReplicatedStorage.Shared.Rules.Weapon)
local Net = require(ReplicatedStorage.Shared.Net)
local ArmourAssets = require(script.Parent.ArmourAssets)
local PlayerData = require(script.Parent.PlayerDataService)
local NpcRigService = require(script.Parent.NpcRigService)
local SixBody = require(script.Parent.SixBody)
local Wardrobe = require(script.Parent.Wardrobe) :: any

local VIOLET, STEEL = Color3.fromRGB(150, 70, 255), Color3.fromRGB(226, 230, 232)

local function disarm(char: Model)
	for _, child in char:GetChildren() do
		if child.Name == "Weapon" or child.Name == "Blade" then
			child:Destroy()
		end
	end
end

-- an unseen strip along the edge that carries the swing trail
local function edge(from: number, to: number, energy: Color3, linger: number): BasePart
	local length = to - from
	local blade = Instance.new("Part")
	blade.Name = "Blade"
	blade.Size = Vector3.new(0.1, 0.3, length)
	blade.Transparency = 1
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a1.Position = Vector3.new(0, 0, -length / 2 - 0.1)
	a0.Parent, a1.Parent = blade, blade
	local trail = Instance.new("Trail")
	trail.Name = "BladeTrail"
	trail.Attachment0, trail.Attachment1 = a0, a1
	trail.Lifetime = linger
	trail.LightEmission = 0.6
	trail.Color = ColorSequence.new(energy:Lerp(Color3.new(1, 1, 1), 0.7), energy)
	trail.Transparency = NumberSequence.new(0.45, 1)
	-- fine light streaks along the trail (art/fx_textures_v2.py, white so Color tints it)
	trail.Texture = "rbxassetid://92195346912049"
	trail.TextureMode = Enum.TextureMode.Stretch
	trail.Enabled = false
	trail.Parent = blade
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = energy, 7, 0.5
	light.Parent = blade
	return blade
end

-- the work of the smith shows: every upgrade adds a glint along the edge, small enough to stay off a dark street
local function glint(blade: BasePart, energy: Color3, upgrade: number)
	if upgrade <= 0 then
		return
	end
	local sparks = Instance.new("ParticleEmitter")
	sparks.Name = "Glint"
	sparks.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	sparks.Color = ColorSequence.new(energy:Lerp(Color3.new(1, 1, 1), 0.6))
	sparks.LightEmission = 0.6
	sparks.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.5, 0.12 + 0.03 * upgrade),
		NumberSequenceKeypoint.new(1, 0),
	})
	sparks.Lifetime = NumberRange.new(0.3, 0.6)
	sparks.Rate = 1.2 * upgrade
	sparks.Speed = NumberRange.new(0)
	sparks.LockedToPart = true
	sparks.Shape = Enum.ParticleEmitterShape.Box
	sparks.Parent = blade
end

-- finish: what the smith did to it, the light he put in and the upgrades
type Finish = { hue: Color3?, upgrade: number, relic: string? }

-- the empty scabbard at the hip, where the blade goes when it is put away (client/Body6 draws that)
local function scabbard(
	char: Model,
	sheath: { at: { number }, points: { number }, edge: { number }, long: number },
	meshes: { ItemModel.Built }
)
	local torso = (char:FindFirstChild("Torso") or char:FindFirstChild("UpperTorso")) :: BasePart?
	if not torso then
		return
	end
	local z = -Vector3.new(unpack(sheath.points)).Unit
	local x = Vector3.new(unpack(sheath.edge)):Cross(z).Unit
	local place = CFrame.fromMatrix(Vector3.new(unpack(sheath.at)), x, z:Cross(x), z)
	local function wear(part: BasePart, offset: CFrame)
		-- disarm takes it away with the weapon
		part.Name = "Weapon"
		part.Anchored = false
		part.CanCollide, part.CanQuery, part.CanTouch, part.Massless = false, false, false, true
		part.CFrame = torso.CFrame * offset
		local weld = Instance.new("Weld")
		weld.Part0, weld.Part1, weld.C0 = torso, part, offset
		weld.Parent = part
		part.Parent = char
	end
	-- the drawn one shares the space of its katana, so it sits where the blade is put away
	for _, piece in meshes do
		wear(piece.part, place * piece.offset)
	end
	if #meshes > 0 then
		return
	end
	for _, row in
		{
			{ Vector3.new(0.26, 0.42, sheath.long), 0.6 + sheath.long / 2, Color3.fromRGB(34, 30, 36) },
			{ Vector3.new(0.32, 0.5, 0.18), 0.65, Color3.fromRGB(176, 140, 86) },
		}
	do
		local part = Instance.new("Part")
		part.Size, part.Color = row[1] :: Vector3, row[3] :: Color3
		part.Material = Enum.Material.SmoothPlastic
		wear(part, place * CFrame.new(0, 0, -(row[2] :: number)))
	end
end

local function arm(char: Model, raceId: string, id: string, tier: string?, finish: Finish?)
	local hue = finish and finish.hue
	-- the screens draw a plain blow by it, and an element only where there is one
	local make = Imbue.make(tier or Items[id].tier, hue ~= nil, Items[id].weaponType)
	char:SetAttribute("Make", make)
	local right, left = char:WaitForChild("RightHand") :: BasePart, char:WaitForChild("LeftHand") :: BasePart
	-- a six block body has its weapons on joints of their own. Its fist is a whole block, so the big sword is held
	-- nearer to the pommel or the guard stands in the arm
	local kind = WeaponTypes[Items[id].weaponType or ""]
	-- only what one sees grows. How far it reaches is in Data/WeaponTypes and the moves
	local further, bigger = CFrame.identity, kind and kind.scale or 1
	local pieces = ItemModel.build(id, tier, finish and finish.relic)
	-- a mesh made at full size is neither grown nor slid along the fist
	local full = pieces[1] ~= nil and pieces[1].full == true
	if full then
		bigger = 1
	end
	if char:GetAttribute("Body6") then
		if full then
			further = CFrame.identity
		elseif Items[id].weaponType == "greatsword" then
			further = CFrame.new(0, 0, -0.35)
		elseif Items[id].weaponType == "light_greatsword" then
			further = CFrame.new(0, 0, -0.25)
		end
		right = (char:FindFirstChild("RightGrip") or right) :: BasePart
		left = (char:FindFirstChild("LeftGrip") or left) :: BasePart
	end
	local function attach(p: BasePart, offset: CFrame, hand: BasePart)
		p.Anchored = false
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.Massless = true
		offset = further * offset
		p.CFrame = hand.CFrame * offset
		local weld = Instance.new("Weld")
		weld.Part0 = hand
		weld.Part1 = p
		weld.C0 = offset
		weld.Parent = p
		p.Parent = char
	end
	for _, piece in pieces do
		piece.part.Name = "Weapon"
		if hue and piece.part.Material == Enum.Material.Neon then
			piece.part.Color = hue
		end
		if bigger ~= 1 then
			piece.part.Size *= bigger
			piece.offset = piece.offset.Rotation + piece.offset.Position * bigger
		end
		attach(piece.part, piece.offset, if piece.left then left else right)
	end
	local race = Races[raceId]
	local glow = race and race.glow
	local energy = hue or (if glow then Color3.fromRGB(glow[1], glow[2], glow[3]) else VIOLET)
	if make ~= "element" then
		energy = STEEL
	end
	local look = ItemModel.look(id)
	local from, to = 0.7, 4.1
	local run = ItemModel.edge(id, pieces)
	if run then
		from, to = run[1], run[2]
	end
	local linger = if Weapon.feel(id).pace < 1.2 then 0.17 else 0.09
	for _, hand in if look and look.both then { right, left } elseif look and look.lefty then { left } else { right } do
		local blade = edge(from * bigger, to * bigger, energy, linger)
		-- the ribbon is drawn on every client, which reads its colour here
		blade:SetAttribute("Hue", hue)
		if make ~= "element" then
			(blade:FindFirstChildOfClass("PointLight") :: PointLight).Enabled = false
		end
		glint(blade, energy, if finish then finish.upgrade else 0)
		attach(blade, CFrame.new(0, -0.05, -(from + to) / 2 * bigger), hand)
	end
	if kind and kind.sheath then
		scabbard(char, kind.sheath, ItemModel.sheath(id, tier))
	end
end

local CharacterService = {}

-- for bodies that are not players, like the lab's performer
CharacterService.armModel = arm

local busy: { [Player]: boolean } = {}
-- a tier shown instead of the item's own, so the lab can hold every tier of a weapon
local previewTier: { [Player]: string } = {}
-- ChangeLook requests accepted in the last second; the menu sends one per click
local lookTimes: { [Player]: { number } } = {}
Players.PlayerRemoving:Connect(function(player)
	previewTier[player] = nil
	busy[player] = nil
	lookTimes[player] = nil
end)

-- skills only count while combat is on; in the main game they wait in the save for the lab work to come back
local function bonus(character: Progression.Profile, stat: any): number
	return if Features.Combat then SkillTree.bonus(character.skills, stat) else 0
end

-- armour is worn for fights, so it is not seen where there are none
local function armourOf(character: Progression.Profile): string
	return if Features.Combat then Look.armour(character) or "" else ""
end

local dress: (Player, Model) -> ()

-- puts the weapon and level health on the current character
-- keepWounds stops skill changes from working as a free heal
function CharacterService.refresh(player: Player, keepWounds: boolean?)
	local char = player.Character
	local character = PlayerData.get(player)
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (char and character and hum) or hum.Health <= 0 then
		return
	end
	-- armour and attributes wait for combat like the skills do
	local base = if Features.Combat then Stats.of(character).maxHealth else Progression.stats(character.level).maxHealth
	local maxHealth = math.round(base * (1 + bonus(character, "maxHealth")))
	if Features.Lab then
		maxHealth *= player:GetAttribute("LabHealth") or 1
	end
	if hum.MaxHealth ~= maxHealth then
		local share = if keepWounds then hum.Health / hum.MaxHealth else 1
		hum.MaxHealth = maxHealth
		hum.Health = maxHealth * share
	end
	-- walking and stamina run on the player's own machine
	player:SetAttribute("Swift", bonus(character, "moveSpeed"))
	player:SetAttribute("Tireless", bonus(character, "stamina"))
	-- no weapon in hand while combat is out of the main game
	local id = if Features.Combat then character.weapon.id else ""
	local tier = previewTier[player]
	local hue = Look.hue(character)
	-- a relic sets its own metal and light over the smith's
	local relic = if Features.Book then Relic.worn(character) else ""
	local worn = Relics[relic]
	if worn then
		tier, hue = tier or worn.side, worn.glow
	end
	local upgrade = character.weapon.upgrade
	local held = `{character.race}:{id}:{tier or ""}:{if hue then character.look.temper else ""}:{upgrade}:{relic}`
	if char:GetAttribute("Held") ~= held then
		char:SetAttribute("Held", held)
		disarm(char)
		if id ~= "" then
			arm(char, character.race, id, tier, {
				hue = if hue then Color3.fromRGB(hue[1], hue[2], hue[3]) else nil,
				upgrade = upgrade,
				relic = relic,
			})
		end
	end
	-- a body that is being dressed comes back here when it is done
	local seen = char:GetAttribute("Armour")
	if not busy[player] and seen and seen ~= armourOf(character) then
		task.spawn(dress, player, char)
	end
end

local function hang(player: Player, char: Model)
	local character = PlayerData.get(player)
	local id = if character and (character.inventory[character.look.belt] or 0) > 0 then character.look.belt else ""
	if char:GetAttribute("Belt") ~= id then
		char:SetAttribute("Belt", id)
		Wardrobe.belt(char, id)
	end
end

-- nil goes back to the item's own tier
function CharacterService.previewTier(player: Player, tier: string?)
	previewTier[player] = tier
	CharacterService.refresh(player, true)
end

function dress(player: Player, char: Model)
	if not player.Parent then
		return
	end
	busy[player] = true
	-- the save knows what to wear
	while player.Parent and char.Parent and not PlayerData.get(player) do
		task.wait(0.2)
	end
	if not player.Parent then
		-- he left while he waited, and nothing may be kept for him any more
		busy[player] = nil
		return
	end
	if SixBody.swap(player, char) then
		busy[player] = nil
		return
	end
	local character = PlayerData.get(player)
	if character then
		for _, kind in { "Outfit", "Hair" } do
			player:SetAttribute(kind, Look.index(character, kind))
		end
	end
	local armour = if character then armourOf(character) else ""
	if char:GetAttribute("Armour") ~= armour then
		char:SetAttribute("Armour", armour)
		-- the thing on the belt makes room for it
		char:SetAttribute("Belt", nil)
	end
	SixBody.fit(char, SixBody.wanted(player))
	Wardrobe.apply(player, char, if armour ~= "" then armour else nil)
	busy[player] = nil
	disarm(char)
	char:SetAttribute("Held", nil)
	if char.Parent then
		CharacterService.refresh(player)
		hang(player, char)
	end
end

function CharacterService.start()
	-- the shops show the outfits on the body of whoever looks, so the kit is needed before anybody buys one
	task.spawn(NpcRigService.kit)
	task.spawn(SixBody.start)
	task.spawn(ArmourAssets.ready)
	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(function(char)
			task.defer(dress, player, char)
		end)
		if player.Character then
			task.defer(dress, player, player.Character)
		end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end

	local change = Instance.new("RemoteEvent")
	change.Name = "ChangeLook"
	change.Parent = ReplicatedStorage
	-- the save of somebody who may change his clothes right now
	local function changing(player: Player): (Progression.Profile?, Model?)
		local character, char = PlayerData.get(player), player.Character
		if not character or busy[player] or not char then
			return nil, nil
		end
		local times = lookTimes[player]
		if not times then
			times = {}
			lookTimes[player] = times
		end
		if not RateLimit.allow(times, os.clock(), 1, 1) then
			return nil, nil
		end
		return character, char
	end
	change.OnServerEvent:Connect(function(player: Player, kind: unknown, index: unknown)
		local character, char = changing(player)
		if character and char and Look.choose(character, kind, index) then
			PlayerData.changed(player)
			dress(player, char)
		end
	end)
	-- a keepsake out of the bag, on or off
	Net.event("WearKeepsake").OnServerEvent:Connect(function(player: Player, id: unknown)
		local character, char = changing(player)
		if not character or not char then
			return
		end
		local kind = Look.wear(character, id)
		if not kind then
			return
		end
		PlayerData.changed(player)
		if kind == "outfit" then
			dress(player, char)
		elseif kind == "belt" then
			hang(player, char)
		else
			CharacterService.refresh(player, true)
		end
	end)
end

return CharacterService
