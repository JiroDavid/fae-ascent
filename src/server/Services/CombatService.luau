--!strict
local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Features = require(ReplicatedStorage.Shared.Features)
local Items = require(ReplicatedStorage.Shared.Data.Items)
local Moves = require(ReplicatedStorage.Shared.Data.Moves)
local Recipes = require(ReplicatedStorage.Shared.Data.Recipes)
local Combat = require(ReplicatedStorage.Shared.Rules.Combat)
local Progression = require(ReplicatedStorage.Shared.Rules.Progression)
local Loadout = require(ReplicatedStorage.Shared.Rules.Loadout)
local SkillTree = require(ReplicatedStorage.Shared.Rules.SkillTree)
local Stamina = require(ReplicatedStorage.Shared.Rules.Stamina)
local Status = require(ReplicatedStorage.Shared.Rules.Status)
local Races = require(ReplicatedStorage.Shared.Data.Races)
local Weapon = require(ReplicatedStorage.Shared.Rules.Weapon)
local Net = require(ReplicatedStorage.Shared.Net)
local PlayerData = require(script.Parent.PlayerDataService)
local MobService = require(script.Parent.MobService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local StatusService = require(script.Parent.StatusService)

local Map = require(game:GetService("ReplicatedStorage").Shared.Data.MapLayout)
local CombatService = {}

-- seconds a request may arrive early because of an uneven connection
local JITTER = 0.1

local burning: { [Model]: { [Player]: { {} } } } = setmetatable({}, { __mode = "k" }) :: any

-- a new burn from the same player replaces their oldest one, a move with stack lets that many run at once
local function ignite(
	model: Model,
	player: Player,
	ticks: { number },
	element: string?,
	hitFx: RemoteEvent,
	stack: number?
)
	if #ticks == 0 then
		return
	end
	local token = {}
	local burns = burning[model] or {}
	burning[model] = burns
	local mine = burns[player] or {}
	burns[player] = mine
	table.insert(mine, token)
	while #mine > math.max(1, stack or 1) do
		table.remove(mine, 1)
	end
	-- every client draws flames on tagged models
	local fire = element == "fire"
	if fire then
		CollectionService:AddTag(model, "Burning")
	end
	task.spawn(function()
		for _, tick in ticks do
			task.wait(1)
			local damage = math.floor(tick * (1 + StatusService.get(model, "expose")))
			local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
			local hum = model:FindFirstChildOfClass("Humanoid")
			if not table.find(mine, token) or not player.Parent or not root or not hum or hum.Health <= 0 then
				break
			end
			hitFx:FireAllClients(root.Position, damage, player.UserId, if fire then "burn" else `tick_{element}`, model)
			MobService.hit(model, player, damage)
		end
		local at = table.find(mine, token)
		if at then
			table.remove(mine, at)
		end
		if #mine == 0 and burns[player] == mine then
			burns[player] = nil
			if next(burns) == nil then
				CollectionService:RemoveTag(model, "Burning")
			end
		end
	end)
end

-- how far away a move is still drawn, a little more than OtherPlayers poses bodies
local SEEN = 150

-- tells every player in sight that a body began a move, except the one who did it. Also the lab's performer
function CombatService.show(char: Model, id: string, pace: number, except: Player?)
	local cast = Net.event("Cast")
	local at, now = char:GetPivot().Position, workspace:GetServerTimeNow()
	for _, other in Players:GetPlayers() do
		local eye = other.Character
		if other ~= except and eye and (eye:GetPivot().Position - at).Magnitude < SEEN then
			cast:FireClient(other, char, id, pace, now)
		end
	end
end

local function weaponAttack(character: Progression.Profile): number
	local item = Items[character.weapon.id]
	local attack = item and item.attack or 0
	return attack + character.weapon.upgrade * Recipes.sword_upgrade_1.attackPerUpgrade
end

function CombatService.start(mobs: Folder)
	local useMove = Net.event("UseMove")
	local hitFx = Net.event("HitFx")
	local lastUsed: { [Player]: { [string]: number } } = {}
	-- the last swing of everybody, and since when they have been holding the button
	local swinging: { [Player]: { id: string, landed: boolean, dropped: boolean } } = {}
	local charging: { [Player]: number } = {}
	-- the stamina moves cost, and how far everybody is in their combo
	local ledgers: { [Player]: Stamina.Ledger } = {}
	local chains: { [Player]: { step: number, til: number } } = {}
	-- made now, so clients find it at start
	Net.event("Cast")
	Players.PlayerRemoving:Connect(function(player)
		lastUsed[player], swinging[player], charging[player] = nil, nil, nil
		ledgers[player], chains[player] = nil, nil
	end)

	task.spawn(function()
		while true do
			local elapsed = task.wait(0.25)
			for _, player in Players:GetPlayers() do
				local character = PlayerData.get(player)
				local more = if character then SkillTree.bonus(character.skills, "maxMana") else 0
				local max = math.round((95 + 5 * (player:GetAttribute("Level") or 1)) * (1 + more))
				player:SetAttribute("MaxMana", max)
				local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
				if character and hum and hum.Health > 0 and hum.Health < hum.MaxHealth then
					local mend = SkillTree.bonus(character.skills, "healthRegen")
					hum.Health = math.min(hum.MaxHealth, hum.Health + hum.MaxHealth * mend * elapsed)
				end
				local bonus = if character then SkillTree.bonus(character.skills, "manaRegen") else 0
				player:SetAttribute("Mana", Combat.regen(player:GetAttribute("Mana") or max, elapsed, max, bonus))
			end
		end
	end)

	-- the charge is timed here, the client only says when it begins
	Net.event("Charge").OnServerEvent:Connect(function(player: Player, down: unknown)
		charging[player] = nil
		local character = PlayerData.get(player)
		if down ~= true or not character or character.weapon.id == "" then
			return
		end
		local now = os.clock()
		local times = lastUsed[player] or {}
		lastUsed[player] = times
		-- a swing that has not landed yet turns into the wind up
		local swing = swinging[player]
		if swing and not swing.landed and not Combat.isSkill(swing.id) and not Moves[swing.id].charge then
			swing.dropped = true
			times[swing.id], times.busyUntil, times.skillFrom = nil, nil, nil
		end
		player:SetAttribute("BlockSince", nil)
		charging[player] = math.max(now, times.busyUntil or 0)
	end)

	useMove.OnServerEvent:Connect(function(player: Player, id: unknown)
		if type(id) ~= "string" or not Moves[id] then
			return
		end
		local character = PlayerData.get(player)
		local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if not character or character.weapon.id == "" or not hum or hum.Health <= 0 then
			return
		end
		local skills = character.skills
		local held = character.weapon.id
		-- the kit of the race, or the combo of the weapon and what the skill tree has on the keys
		if not Loadout.canUse(character.race, held, skills, id) then
			return
		end
		local chain = chains[player]
		local lastStep = if chain and os.clock() < chain.til then chain.step else nil
		local kit = Loadout.kit(character.race, held)
		local follows, comboStep = true, nil :: number?
		if kit then
			follows, comboStep = Loadout.follows(kit.combo, lastStep, id)
		end
		if not follows then
			return
		end
		player:SetAttribute("BlockSince", nil)
		local isSkill = Combat.isSkill(id)
		local charged = id == Weapon.charge(held)
		local since = charging[player]
		charging[player] = nil
		local stage = if charged and since then Combat.chargeStage(id, os.clock() - since + JITTER) else 0
		if charged and stage == 0 then
			return
		end
		local gain, further = Combat.chargeGain(id, stage)
		local scale = Weapon.mastery(character.race, held)
		local attack = weaponAttack(character)
		local times = lastUsed[player] or {}
		lastUsed[player] = times
		local origin = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local cost = (Moves[id].mana or 0) * (1 + SkillTree.bonus(skills, "manaCost", id))
		local cooldown = if isSkill then SkillTree.bonus(skills, "cooldown", id) else 0
		local rule = Moves[id]
		-- only the lab server can set these two
		local free = Features.Lab and player:GetAttribute("LabFree") == true
		local speed = if Features.Lab then (workspace:GetAttribute("LabSpeed") :: number?) or 1 else 1
		if free then
			cost, times[id] = 0, nil
		end
		if (player:GetAttribute("Mana") or 0) < cost then
			return
		end
		local ledger = ledgers[player] or Stamina.new()
		ledgers[player] = ledger
		local effort = if free then 0 else (rule.stamina or 0) * Stamina.effort(SkillTree.bonus(skills, "stamina"))
		if not Stamina.can(ledger, effort, os.clock()) then
			return
		end
		local haste = StatusService.get(player.Character, "haste")
		if not origin or not Combat.begin(times, id, os.clock(), cooldown, JITTER, haste, speed) then
			return
		end
		player:SetAttribute("Mana", (player:GetAttribute("Mana") or 0) - cost)
		Stamina.spend(ledger, effort, os.clock())
		local pace = Combat.pace(id, haste, speed)
		if comboStep then
			chains[player] = { step = comboStep, til = os.clock() + (rule.duration + 0.9) / pace + 0.3 }
		end
		-- everybody close enough to see it draws the move themselves
		CombatService.show(player.Character :: Model, id, pace, player)
		local race = Races[character.race]
		local glow = race and race.glow
		local colour = if glow then Color3.fromRGB(glow[1], glow[2], glow[3]) else Color3.fromRGB(160, 130, 255)
		-- what a field or the summons of this cast keep between their ticks
		local cast: { field: BasePart?, centre: CFrame?, summons: { StatusService.Summon } } = { summons = {} }
		-- the dash moves the client before the hit lands, so void step is measured from where it began
		local from = origin.CFrame
		local began = os.clock()
		local frame = from
		local swing = { id = id, landed = false, dropped = false }
		swinging[player] = swing
		local combo = not isSkill and Loadout.finishes(character.race, held, id)
		local function land(index: number)
			local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if not root or hum.Health <= 0 or swing.dropped then
				return
			end
			swing.landed = true
			local reach = SkillTree.bonus(skills, "reach", id) + (if isSkill then 0 else Weapon.reach(held)) + further
			local power = Progression.stats(character.level).power
			local has = {}
			for _, stat in { "damage", "skillDamage", "comboDamage", "finisher", "execute" } do
				has[stat] = SkillTree.bonus(skills, stat :: any, id)
			end
			local critChance = SkillTree.bonus(skills, "critChance")
			local critDamage = SkillTree.bonus(skills, "critDamage")
			local lifesteal = SkillTree.bonus(skills, "lifesteal")
			local ticks = Combat.burn(
				id,
				power,
				attack,
				Combat.hitBonus(has, isSkill, false, 1) + SkillTree.bonus(skills, "burnDamage", id),
				SkillTree.bonus(skills, "burnDuration", id)
			)
			has.damage += StatusService.get(player.Character, "damage")
			local lingering = Combat.isLinger(id, index)
			-- rain keeps falling where it started
			if not (rule.waves and index > 1) and not lingering then
				frame = if rule.dash then from else root.CFrame
			end
			local at = frame
			local effect = 1 + SkillTree.bonus(skills, "effect", id)
			local linger = rule.linger
			if index == (rule.grantsOn or 1) then
				local friends = if rule.team
					then StatusService.allies(root.Position, Status.TEAM_RANGE)
					else { player.Character :: Model }
				for _, friend in friends do
					local friendHum = friend:FindFirstChildOfClass("Humanoid")
					if not friendHum then
						continue
					end
					if rule.heal then
						friendHum.Health =
							math.min(friendHum.MaxHealth, friendHum.Health + friendHum.MaxHealth * rule.heal * effect)
						hitFx:FireAllClients(friend:GetPivot().Position, 0, player.UserId, "mend", friend)
					end
					if rule.shield then
						StatusService.shield(friend, hum.MaxHealth * rule.shield * effect, rule.element)
					end
					for _, buff in rule.buffs or {} do
						StatusService.apply(friend, buff.stat, buff.amount, buff.time * effect)
					end
				end
				if rule.guard then
					player:SetAttribute("GuardUntil", workspace:GetServerTimeNow() + rule.guard * effect)
				end
				if linger then
					local centre = at * CFrame.new(0, 0, -((rule.shape :: any).ahead or 0))
					cast.centre = centre
					if linger.summons then
						for slot = 1, linger.summons do
							local made =
								StatusService.summon(linger.kind, player.Character :: Model, colour, slot, linger.time)
							table.insert(cast.summons, made)
						end
					else
						cast.field = StatusService.field(linger.kind, rule.element, centre, linger.radius, linger.time)
					end
				end
			end
			lifesteal += (rule.drain or 0) * effect
			local roots: { BasePart } = {}
			for _, folder in { mobs, workspace:FindFirstChild("Dummies") } :: { any } do
				for _, model in folder:GetChildren() do
					local target = model:FindFirstChild("HumanoidRootPart")
					local targetHum = model:FindFirstChildOfClass("Humanoid")
					if target and targetHum and targetHum.Health > 0 then
						table.insert(roots, target)
					end
				end
			end
			-- one blow on one enemy, the same for swings, fields and summons
			local function wound(model: Model, targetHum: Humanoid, toward: Vector3, pull: number?, stun: number?)
				AnalyticsLog.step(player, "first hit")
				local left = targetHum.Health / targetHum.MaxHealth
				local crit = Combat.critical(critChance, critDamage, math.random())
				local bonus = Combat.hitBonus(has, isSkill, combo, left)
				-- a cursed foe takes more from everyone
				local exposed = 1 + StatusService.get(model, "expose")
				local damage = math.floor(Combat.damage(id, power, attack, bonus, scale * crit * gain, index) * exposed)
				if lifesteal > 0 then
					local drained = math.min(damage, targetHum.Health) * lifesteal
					hum.Health = math.min(hum.MaxHealth, hum.Health + drained)
				end
				local target = model:FindFirstChild("HumanoidRootPart") :: BasePart
				hitFx:FireAllClients(
					target.Position,
					damage,
					player.UserId,
					rule.element,
					model,
					crit > 1,
					if lingering then "light" else rule.react
				)
				MobService.hit(model, player, damage)
				ignite(model, player, ticks, rule.element, hitFx, rule.stack)
				local curses = if lingering and linger then linger.curses else rule.curses
				for _, curse in curses or {} do
					StatusService.apply(model, curse.stat, curse.amount, curse.time * effect)
				end
				if pull or stun then
					MobService.shove(model, toward, (pull or 0) * effect, (stun or 0) * effect)
				end
			end

			if lingering and linger then
				if linger.summons then
					for _, s in cast.summons do
						if not s.model.Parent then
							continue
						end
						local near = StatusService.nearest(roots, root.Position, linger.radius)
						local spot = if s.still then s.model:GetPivot().Position else root.Position
						if s.still then
							near = StatusService.nearest(roots, spot, linger.radius)
						end
						StatusService.strike(s, near)
						local model = near and near.Parent :: Model
						local targetHum = model and model:FindFirstChildOfClass("Humanoid")
						if model and targetHum and targetHum.Health > 0 then
							task.delay(if s.still then 0 else 0.18, function()
								if targetHum.Health > 0 and s.model.Parent then
									wound(model, targetHum, spot)
								end
							end)
						end
					end
				elseif cast.centre then
					local centre = cast.centre * CFrame.new(0, 0, -(linger.drift or 0))
					cast.centre = centre
					if cast.field then
						cast.field.CFrame = centre
					end
					for _, friend in StatusService.allies(centre.Position, linger.radius) do
						local friendHum = friend:FindFirstChildOfClass("Humanoid")
						if friendHum and linger.heal then
							friendHum.Health = math.min(
								friendHum.MaxHealth,
								friendHum.Health + friendHum.MaxHealth * linger.heal * effect
							)
						end
						for _, buff in linger.buffs or {} do
							StatusService.apply(friend, buff.stat, buff.amount, buff.time)
						end
					end
					for _, target in roots do
						local model = target.Parent :: Model
						local targetHum = model:FindFirstChildOfClass("Humanoid")
						local flat = (target.Position - centre.Position) * Vector3.new(1, 0, 1)
						if
							targetHum
							and targetHum.Health > 0
							and flat.Magnitude <= linger.radius
							and math.abs(target.Position.Y - centre.Position.Y) < 12
						then
							wound(model, targetHum, centre.Position, linger.pull, linger.stun)
						end
					end
				end
				if index == #Combat.hitTimes(id) then
					for _, s in cast.summons do
						s.model:Destroy()
					end
					if cast.field then
						cast.field:Destroy()
					end
				end
				return
			end

			local bolt, burst = rule.bolt, nil :: Vector3?
			if bolt then
				local offsets = {}
				for i, target in roots do
					offsets[i] = at:PointToObjectSpace(target.Position)
				end
				local hit = Combat.aim(bolt, offsets, reach)
				if not hit then
					return
				end
				task.wait((roots[hit].Position - at.Position).Magnitude / bolt.speed)
				burst = roots[hit].Position
			end
			for _, target in roots do
				local model = target.Parent
				local targetHum = model and model:FindFirstChildOfClass("Humanoid")
				if model and targetHum and targetHum.Health > 0 then
					local rel = at:PointToObjectSpace(target.Position)
					local inside = if bolt and burst
						then (target.Position - burst).Magnitude <= bolt.splash * (1 + further)
						else Combat.hits(id, rel.X, rel.Y, rel.Z, reach)
					if not inside then
						continue
					end
					wound(
						model :: Model,
						targetHum,
						(at * CFrame.new(0, 0, -((rule.shape :: any).ahead or 0))).Position,
						if not rule.pullOn or rule.pullOn == index then rule.pull else nil,
						rule.stun
					)
				end
			end
		end
		for index, moment in Combat.hitTimes(id) do
			task.wait(began + moment / pace - os.clock())
			-- a bolt is still flying while the next swing is already on its way
			task.spawn(land, index)
		end
	end)

	-- only a hand on a shield can raise it, what it stops is up to MobService
	Net.event("Block").OnServerEvent:Connect(function(player: Player, up: unknown)
		local character = PlayerData.get(player)
		local weapon = character and Items[character.weapon.id]
		local since = player:GetAttribute("BlockSince")
		if up ~= true or not weapon or weapon.weaponType ~= "sword_shield" then
			player:SetAttribute("BlockSince", nil)
			return
		end
		local now = workspace:GetServerTimeNow()
		-- tapping the button very fast must not count as a perfect block every time
		local rested = now - ((player:GetAttribute("BlockTried") or 0) :: number) > 0.8
		if not since then
			player:SetAttribute("BlockSince", if rested then now else now - 1)
			player:SetAttribute("BlockTried", now)
		end
	end)

	local dummies = Instance.new("Folder")
	dummies.Name = "Dummies"
	dummies.Parent = workspace
	local function spawnDummy(at: CFrame)
		local model = Players:CreateHumanoidModelFromDescriptionAsync(
			Instance.new("HumanoidDescription"),
			Enum.HumanoidRigType.R15
		)
		model.Name = "Training Dummy"
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") then
				d.Color = Color3.fromRGB(80, 78, 90)
				-- only the root is nailed down, so HitReact.luau can move the limbs
				d.Anchored = d.Name == "HumanoidRootPart"
			end
		end
		model:PivotTo(at)
		model.Parent = dummies
		local hum = model:FindFirstChildOfClass("Humanoid") :: Humanoid
		-- tough enough to practise whole combos on
		hum.MaxHealth, hum.Health = 20000, 20000
		hum.BreakJointsOnDeath = false
		hum.Died:Once(function()
			task.wait(2)
			model:Destroy()
			spawnDummy(at)
		end)
	end
	-- a place with its own marker parts (the lab) stands its dummies there, the main map uses the yard spots
	local marks = workspace:FindFirstChild("DummySpots")
	if marks then
		for _, mark in marks:GetChildren() do
			if mark:IsA("BasePart") then
				task.spawn(spawnDummy, mark.CFrame)
			end
		end
	else
		for _, spot in Map.dummies do
			local position = Vector3.new(spot[1], Map.height(spot[1], spot[2]) + 3, spot[2])
			task.spawn(spawnDummy, CFrame.lookAt(position, Vector3.new(Map.spawn[1], position.Y, Map.spawn[2])))
		end
	end
end

return CombatService
