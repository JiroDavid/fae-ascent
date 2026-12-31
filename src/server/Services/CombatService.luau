--!strict
local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Features = require(ReplicatedStorage.Shared.Features)
local Items = require(ReplicatedStorage.Shared.Data.Items)
local Attacks = require(ReplicatedStorage.Shared.Data.Attacks)
local KitIndex = require(ReplicatedStorage.Shared.Data.KitIndex)
local Moves = require(ReplicatedStorage.Shared.Data.Moves)
local Recipes = require(ReplicatedStorage.Shared.Data.Recipes)
local Burn = require(ReplicatedStorage.Shared.Rules.Burn)
local Combat = require(ReplicatedStorage.Shared.Rules.Combat)
local Guard = require(ReplicatedStorage.Shared.Rules.Guard)
local Imbue = require(ReplicatedStorage.Shared.Rules.Imbue)
local Limits = require(ReplicatedStorage.Shared.Rules.Limits)
local Progression = require(ReplicatedStorage.Shared.Rules.Progression)
local Loadout = require(ReplicatedStorage.Shared.Rules.Loadout)
local SkillTree = require(ReplicatedStorage.Shared.Rules.SkillTree)
local Rank = require(ReplicatedStorage.Shared.Rules.Rank)
local Stamina = require(ReplicatedStorage.Shared.Rules.Stamina)
local Stats = require(ReplicatedStorage.Shared.Rules.Stats)
local Status = require(ReplicatedStorage.Shared.Rules.Status)
local Races = require(ReplicatedStorage.Shared.Data.Races)
local Weapon = require(ReplicatedStorage.Shared.Rules.Weapon)
local Net = require(ReplicatedStorage.Shared.Net)
local MoveGuard = require(script.Parent.MoveGuard)
local PlayerData = require(script.Parent.PlayerDataService)
local MobService = require(script.Parent.MobService)
local SixBody = require(script.Parent.SixBody)
local DodgeService = require(script.Parent.DodgeService)
local FinisherService = require(script.Parent.FinisherService)
local KnockService = require(script.Parent.KnockService)
local Aim = require(ReplicatedStorage.Shared.Rules.Aim)
local Lunge = require(ReplicatedStorage.Shared.Rules.Lunge)
local RateLimit = require(ReplicatedStorage.Shared.Rules.RateLimit)
local AimService = require(script.Parent.AimService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local StatusService = require(script.Parent.StatusService)
local Walls = require(script.Parent.Walls)

local Map = require(game:GetService("ReplicatedStorage").Shared.Data.MapLayout)
local CombatService = {}

-- seconds a request may arrive early because of an uneven connection
local JITTER = 0.1

-- players this far from a hit still see it
local HIT_SEEN = 200

-- tells the players close to something, and the one who did it wherever he is
local function tell(remote: RemoteEvent, at: Vector3, by: Player, ...: any)
	for _, player in Players:GetPlayers() do
		local char = player.Character
		if player == by or (char and (char:GetPivot().Position - at).Magnitude < HIT_SEEN) then
			remote:FireClient(player, ...)
		end
	end
end

-- where somebody who can be hit is now
local function placeOf(foe: StatusService.Foe): Vector3
	return MobService.position(foe.model)
		or (foe.model:FindFirstChild("HumanoidRootPart") and foe.model:GetPivot().Position)
		or foe.at
end

type Fires = { list: { Burn.Fire }, element: string? }
local burning: { [Model]: { [Player]: Fires } } = {}

-- a new burn from the same player feeds the one that runs, a move with stack lets that many run at once
local function ignite(model: Model, player: Player, ticks: { number }, element: string?, stack: number?)
	if #ticks == 0 then
		return
	end
	local burns = burning[model] or {}
	burning[model] = burns
	local mine = burns[player] or { list = {}, element = element }
	burns[player] = mine
	mine.element = element
	Burn.add(mine.list, ticks, os.clock(), stack)
	-- every client draws flames on tagged models
	if element == "fire" then
		CollectionService:AddTag(model, "Burning")
	end
end

-- one loop for every fire there is
local function burn(hitFx: RemoteEvent)
	for model, burns in burning do
		local hum = model:FindFirstChildOfClass("Humanoid")
		if not model.Parent or not hum or hum.Health <= 0 then
			burning[model] = nil
			CollectionService:RemoveTag(model, "Burning")
			continue
		end
		local lit = false
		for player, fires in burns do
			if not player.Parent then
				burns[player] = nil
				continue
			end
			for _, tick in Burn.step(fires.list, os.clock()) do
				if MobService.deflects(model, player) then
					continue
				end
				local damage = math.floor(tick * (1 + StatusService.get(model, "expose")))
				local at = MobService.position(model) or model:GetPivot().Position
				local kind = if fires.element == "fire" then "burn" else `tick_{fires.element}`
				tell(hitFx, at, player, at, damage, player.UserId, kind, model)
				MobService.hit(model, player, damage)
			end
			if #fires.list == 0 then
				burns[player] = nil
			elseif fires.element == "fire" then
				lit = true
			end
		end
		if not lit then
			CollectionService:RemoveTag(model, "Burning")
		end
		if next(burns) == nil then
			burning[model] = nil
		end
	end
end

type Chain = { step: number, til: number }
type Swing = {
	id: string,
	landed: boolean,
	dropped: boolean,
	ranked: boolean,
	began: number,
	pace: number,
	-- the blows that have been dealt, and what deals one
	struck: { [number]: boolean },
	land: (number) -> (),
	-- no shield before this moment (os.clock)
	holds: number,
	-- the combo as it was before
	before: Chain?,
	-- the last beat whose dash he told of
	dashed: number,
}

-- how far away a move is still drawn, a little more than OtherPlayers poses bodies
local SEEN = 150
-- dashes a second he may tell of
local LUNGES = 10

-- where the dash of a move ends: from here on the clip and the body of somebody else go the same way
local function carry(player: Player, swing: Swing, index: unknown, to: unknown)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if
		swing.dropped
		or typeof(to) ~= "Vector3"
		or not hum
		or hum.Health <= 0
		or not root
		or not root:IsA("BasePart")
	then
		return
	end
	local here, rule = root.Position, Moves[swing.id]
	local over = Lunge.check({
		timeline = rule.timeline,
		index = index,
		last = swing.dashed,
		to = { to.X, to.Y, to.Z },
		from = { here.X, here.Y, here.Z },
		time = (os.clock() - swing.began) * swing.pace,
		length = rule.duration,
	})
	if not over or not Walls.clear(here, to) then
		return
	end
	swing.dashed = index :: number
	local lunge, now = Net.event("Lunge"), workspace:GetServerTimeNow()
	for _, other in Players:GetPlayers() do
		local eye = other.Character
		if other ~= player and eye and (eye:GetPivot().Position - here).Magnitude < SEEN then
			lunge:FireClient(other, char, swing.id, index, to, now)
		end
	end
end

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

function CombatService.start(_mobs: Folder)
	local useMove = Net.event("UseMove")
	local hitFx = Net.event("HitFx")
	local lastUsed: { [Player]: { [string]: number } } = {}
	-- the last swing of everybody, and since when they have been holding the button
	local swinging: { [Player]: Swing } = {}
	local charging: { [Player]: number } = {}
	-- how far everybody is in their combo
	local chains: { [Player]: Chain } = {}
	-- whose shield goes up as soon as the swing lets it
	local raising: { [Player]: {} } = {}
	local books: { [Player]: Limits.Book } = {}
	local function allow(player: Player, name: string): boolean
		local book = books[player] or {}
		books[player] = book
		return Limits.allow(book, name, os.clock())
	end
	local dummies = Instance.new("Folder")
	dummies.Name = "Dummies"
	dummies.Parent = workspace

	-- everybody a blow can land on
	local function foes(from: Vector3?): { StatusService.Foe }
		local out = MobService.foes(from)
		for _, model in dummies:GetChildren() do
			local root = model:FindFirstChild("HumanoidRootPart")
			local hum = model:FindFirstChildOfClass("Humanoid")
			if model:IsA("Model") and root and root:IsA("BasePart") and hum and hum.Health > 0 then
				table.insert(out, { model = model, hum = hum, at = root.Position })
			end
		end
		return out
	end

	-- at: when it was let go, on the server's clock
	local function lower(player: Player, at: number?)
		raising[player] = nil
		if player:GetAttribute("BlockFrom") and not player:GetAttribute("BlockTill") then
			player:SetAttribute("BlockTill", at or workspace:GetServerTimeNow())
		end
	end

	-- a roll or a finisher takes over: what the swing has not dealt yet is lost
	local function interrupt(player: Player, grace: number)
		lower(player)
		AimService.stop(player)
		local swing = swinging[player]
		if not swing or swing.dropped then
			return
		end
		swing.holds = 0
		local t = (os.clock() - swing.began) * swing.pace
		local drop, due = Combat.interrupt(swing.id, t, swing.struck, grace * swing.pace)
		for _, index in due do
			swing.struck[index] = true
			task.spawn(swing.land, index)
		end
		if drop then
			swing.dropped = true
			chains[player] = swing.before
		end
	end
	DodgeService.onRoll(function(player)
		interrupt(player, JITTER)
	end)
	KnockService.onDown(function(player)
		interrupt(player, 0)
	end)
	-- no late blow here, it could take the enemy from the finisher
	FinisherService.onStart(function(player)
		interrupt(player, 0)
		-- to his mark, and over the enemy or past it
		MoveGuard.grant(player, 24, 2.5, "finisher")
	end)

	AimService.start({
		foes = function()
			return foes()
		end,
		place = placeOf,
		boost = StatusService.get,
		hit = function(model: Model, player: Player, damage: number, react: string, from: Vector3, kind: string?)
			local at = MobService.position(model)
			local landed = MobService.hit(model, player, damage, react, from)
			-- AimService does not say yet which of the two it was. A strike never lands from further than this
			local shot = kind == "shot" or (kind == nil and at ~= nil and (at - from).Magnitude > Aim.ARRIVED)
			-- one that glanced off brings nobody to his knee
			if landed and shot and at then
				MobService.pierce(model)
			end
		end,
		ledger = DodgeService.ledger,
		busy = function(player: Player): boolean
			local times = lastUsed[player]
			return FinisherService.busy(player)
				or KnockService.down(player)
				or (times ~= nil and (times.busyUntil or 0) - JITTER > os.clock())
		end,
		began = function(player: Player)
			DodgeService.cancel(player)
			-- a strike jumps to its victim
			MoveGuard.grant(player, Aim.WAYS.strike.range + 6, 1.5, "strike")
		end,
	})

	task.spawn(function()
		while true do
			task.wait(0.1)
			burn(hitFx)
		end
	end)
	-- made now, so clients find it at start
	Net.event("Cast")
	local told: { [Player]: { number } } = {}
	Net.event("Lunge").OnServerEvent:Connect(function(player: Player, index: unknown, to: unknown)
		local swing, times = swinging[player], told[player] or {}
		told[player] = times
		if swing and RateLimit.allow(times, os.clock(), LUNGES, 1) and not FinisherService.busy(player) then
			carry(player, swing, index, to)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		lastUsed[player], swinging[player], charging[player] = nil, nil, nil
		chains[player], books[player], raising[player], told[player] = nil, nil, nil, nil
	end)
	-- a new body starts with nothing in its hands
	local function watch(player: Player)
		player.CharacterAdded:Connect(function()
			lower(player)
			-- the new body has pressed nothing yet
			player:SetAttribute("BlockFrom", nil)
			swinging[player], charging[player], chains[player] = nil, nil, nil
		end)
	end
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		watch(player)
	end

	task.spawn(function()
		while true do
			local elapsed = task.wait(0.25)
			for _, player in Players:GetPlayers() do
				local character = PlayerData.get(player)
				local more = if character then SkillTree.bonus(character.skills, "maxMana") else 0
				local extra = if character then Stats.of(character).mana else 0
				local max = math.round((95 + 5 * (player:GetAttribute("Level") or 1) + extra) * (1 + more))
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
		-- letting go always counts, only pressing has a limit
		charging[player] = nil
		if down ~= true or not allow(player, "Charge") then
			return
		end
		local character = PlayerData.get(player)
		if not character or character.weapon.id == "" then
			return
		end
		-- the kits of the races have no charged swing
		if Loadout.kit(character.race, character.weapon.id) then
			return
		end
		local now = os.clock()
		local times = lastUsed[player] or {}
		lastUsed[player] = times
		-- a swing that has not landed yet turns into the wind up
		local swing = swinging[player]
		if swing and not swing.landed and not Combat.isSkill(swing.id) and not Moves[swing.id].charge then
			swing.dropped = true
			chains[player] = swing.before
			times[swing.id], times.busyUntil, times.skillFrom = nil, nil, nil
		end
		lower(player)
		charging[player] = math.max(now, times.busyUntil or 0)
	end)

	useMove.OnServerEvent:Connect(function(player: Player, id: unknown)
		if not allow(player, "UseMove") or type(id) ~= "string" or not Moves[id] then
			return
		end
		if FinisherService.busy(player) or KnockService.down(player) then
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
		if not Loadout.canUse(character.race, held, skills, id, character.level) then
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
		lower(player)
		local isSkill = Combat.isSkill(id)
		local charged = id == Weapon.charge(held)
		local since = charging[player]
		charging[player] = nil
		local stage = if charged and since then Combat.chargeStage(id, os.clock() - since + JITTER) else 0
		if charged and stage == 0 then
			return
		end
		local gain, further = Combat.chargeGain(id, stage)
		-- the lab's fair fight: any weapon for the look, the damage of the tier the enemy is made for
		local fair = if Features.Lab then player:GetAttribute("LabAttack") :: number? else nil
		local scale = if fair then 1 else Weapon.mastery(character.race, held)
		local attack = fair or weaponAttack(character)
		local times = lastUsed[player] or {}
		lastUsed[player] = times
		local origin = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local cost = (Moves[id].mana or 0) * (1 + SkillTree.bonus(skills, "manaCost", id))
		local cooldown = if isSkill then SkillTree.bonus(skills, "cooldown", id) else 0
		local rule = KitIndex.tint(Moves[id], character.race, Attacks.elements[character.race])
		-- only the lab server can set these two
		local free = Features.Lab and player:GetAttribute("LabFree") == true
		local speed = if Features.Lab then (workspace:GetAttribute("LabSpeed") :: number?) or 1 else 1
		if free then
			cost, times[id] = 0, nil
		end
		if (player:GetAttribute("Mana") or 0) < cost then
			return
		end
		-- the same bar the roll spends from
		local ledger = DodgeService.ledger(player)
		local effort = if free then 0 else (rule.stamina or 0) * Stamina.effort(SkillTree.bonus(skills, "stamina"))
		if not Stamina.can(ledger, effort, os.clock()) then
			return
		end
		local haste = StatusService.get(player.Character, "haste")
		local key = Loadout.key(character.race, held, skills, id)
		if free and key then
			times["key " .. key] = nil
		end
		if not origin or not Combat.begin(times, id, os.clock(), cooldown, JITTER, haste, speed, key) then
			return
		end
		player:SetAttribute("Mana", (player:GetAttribute("Mana") or 0) - cost)
		Stamina.spend(ledger, effort, os.clock())
		-- nobody strikes while nothing can touch him
		DodgeService.cancel(player)
		AimService.stop(player)
		local pace = Combat.pace(id, haste, speed)
		local before = chains[player]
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
		local swing: Swing = {
			id = id,
			landed = false,
			dropped = false,
			ranked = false,
			began = began,
			pace = pace,
			struck = {},
			land = function() end,
			holds = began + Combat.cancel(id) / pace,
			before = before,
			dashed = 0,
		}
		swinging[player] = swing
		-- its dash, lunge or leap is moved by the player's own machine and is further than running
		MoveGuard.grant(player, if isSkill then 40 else 16, rule.duration / pace + 0.5, id)
		local combo = not isSkill and Loadout.finishes(character.race, held, id)
		local function land(index: number)
			local ender = combo and index == #Combat.strikes(id)
			local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if not root or hum.Health <= 0 or swing.dropped then
				return
			end
			swing.landed = true
			local reach = SkillTree.bonus(skills, "reach", id) + (if isSkill then 0 else Weapon.reach(held)) + further
			local power = Stats.of(character).power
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
						local place_ = friend:GetPivot().Position
						tell(hitFx, place_, player, place_, 0, player.UserId, "mend", friend)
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
			local targets = foes(root.Position)
			-- one blow on one enemy, the same for swings, fields and summons. from is where it came from
			local function wound(foe: StatusService.Foe, toward: Vector3, source: Vector3, pull: number?, stun: number?)
				-- he fell while it was on its way, and what it drains must not wake him
				if hum.Health <= 0 then
					return
				end
				local model, targetHum = foe.model, foe.hum
				-- the strength of Rules/Mercy counts only against what the quest hunts
				local against = Stats.of(character, model:GetAttribute("Kind") :: string?).power
				local react = if lingering then "light" else rule.react
				if MobService.deflect(model, player, source, if isSkill then nil else react) then
					return
				end
				AnalyticsLog.step(player, "first hit")
				local left = targetHum.Health / targetHum.MaxHealth
				local crit = Combat.critical(critChance, critDamage, math.random())
				local bonus = Combat.hitBonus(has, isSkill, combo, left)
				-- a cursed foe takes more from everyone
				local exposed = 1 + StatusService.get(model, "expose")
				local damage =
					math.floor(Combat.damage(id, against, attack, bonus, scale * crit * gain, index) * exposed)
				if lifesteal > 0 then
					local drained = math.min(damage, targetHum.Health) * lifesteal
					hum.Health = math.min(hum.MaxHealth, hum.Health + drained)
				end
				local hitAt = placeOf(foe)
				-- a weapon without magic hits without the colour of the race
				local body = player.Character
				local plain = Imbue.plain(body and body:GetAttribute("Make"), rule)
				local kind = if plain then nil else rule.element
				tell(hitFx, hitAt, player, hitAt, damage, player.UserId, kind, model, crit > 1, react, plain)
				MobService.hit(model, player, damage, react, source, ender)
				if Features.Book and not fair and not isSkill and not lingering then
					require(script.Parent.RelicService).blow(
						player,
						character,
						model,
						damage,
						left,
						ender,
						charged,
						source
					)
				end
				-- a skill that reached a real enemy counts once towards the rank of the race, dummies do not
				if isSkill and not swing.ranked and MobService.position(model) then
					swing.ranked = true
					Rank.use(character, id)
				end
				ignite(model, player, ticks, rule.element, rule.stack)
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
						local spot = if s.still then s.model:GetPivot().Position else root.Position
						local seen = {}
						for _, foe in targets do
							if
								(foe.at - spot).Magnitude <= linger.radius
								and Walls.clear(spot, foe.at, if s.still then 2 else 0)
							then
								table.insert(seen, foe)
							end
						end
						local near = StatusService.nearest(seen, spot, linger.radius)
						StatusService.strike(s, near and near.at)
						if near then
							task.delay(if s.still then 0 else 0.18, function()
								if near.hum.Health > 0 and s.model.Parent then
									wound(near, spot, s.model:GetPivot().Position)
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
					for _, foe in targets do
						local flat = (foe.at - centre.Position) * Vector3.new(1, 0, 1)
						if
							foe.hum.Health > 0
							and flat.Magnitude <= linger.radius
							and math.abs(foe.at.Y - centre.Position.Y) < 12
							and Walls.clear(centre.Position, foe.at, 1)
						then
							wound(foe, centre.Position, centre.Position, linger.pull, linger.stun)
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
				-- it flies at the nearest one it can see
				local seen, offsets = {}, {}
				for _, foe in targets do
					local offset = at:PointToObjectSpace(foe.at)
					if offset.Magnitude < bolt.reach * (1 + reach) + 10 and Walls.clear(at.Position, foe.at) then
						table.insert(seen, foe)
						table.insert(offsets, offset)
					end
				end
				local hit = Combat.aim(bolt, offsets, reach)
				if not hit then
					return
				end
				task.wait((seen[hit].at - at.Position).Magnitude / bolt.speed)
				burst = placeOf(seen[hit])
			end
			-- a dash has moved on by now, what it passed on the way is seen from either end
			local here = root.Position
			for _, foe in targets do
				if foe.hum.Health > 0 then
					local place = if bolt then placeOf(foe) else foe.at
					local rel = at:PointToObjectSpace(place)
					local inside = if bolt and burst
						then (place - burst).Magnitude <= bolt.splash * (1 + further)
						else Combat.hits(id, rel.X, rel.Y, rel.Z, reach)
					if not inside then
						continue
					end
					local source = burst or at.Position
					if not Walls.clear(source, place) and (burst or not rule.dash or not Walls.clear(here, place)) then
						continue
					end
					wound(
						foe,
						(at * CFrame.new(0, 0, -((rule.shape :: any).ahead or 0))).Position,
						at.Position,
						if not rule.pullOn or rule.pullOn == index then rule.pull else nil,
						rule.stun
					)
				end
			end
		end
		swing.land = land
		for index, moment in Combat.hitTimes(id) do
			task.wait(began + moment / pace - os.clock())
			if not swing.struck[index] then
				swing.struck[index] = true
				-- a bolt is still flying while the next swing is already on its way
				task.spawn(land, index)
			end
		end
	end)

	-- what a guard stops is up to MobService, it reads these attributes through Rules/Guard. said: when the key was
	-- pressed as the client has it
	local function raise(player: Player, said: unknown)
		raising[player] = nil
		local character = PlayerData.get(player)
		local weapon = character and Items[character.weapon.id]
		if not weapon or not Guard.of(weapon.weaponType) then
			player:SetAttribute("BlockFrom", nil)
			return
		end
		-- both hands are needed for the bow, or a shot would come from behind the guard
		AimService.stop(player)
		local state: Guard.State = {
			from = player:GetAttribute("BlockFrom") :: number?,
			since = player:GetAttribute("BlockSince") :: number?,
			till = player:GetAttribute("BlockTill") :: number?,
			dull = player:GetAttribute("BlockDull") == true,
			tried = player:GetAttribute("BlockTried") :: number?,
		}
		Guard.raise(state, Guard.stamp(said, workspace:GetServerTimeNow()))
		player:SetAttribute("BlockFrom", state.from)
		player:SetAttribute("BlockSince", state.since)
		player:SetAttribute("BlockTill", state.till)
		player:SetAttribute("BlockDull", state.dull)
		player:SetAttribute("BlockTried", state.tried)
	end
	Net.event("Block").OnServerEvent:Connect(function(player: Player, up: unknown, said: unknown)
		if up ~= true then
			lower(player, Guard.stamp(said, workspace:GetServerTimeNow()))
			return
		end
		if not allow(player, "Block") then
			return
		end
		-- the client asks once and holds the key, so a guard that comes too early waits instead of staying down
		local swing = swinging[player]
		local left = if swing and not swing.dropped then swing.holds - os.clock() else 0
		if left <= JITTER then
			raise(player, said)
			return
		end
		local mine = {}
		raising[player] = mine
		task.delay(left, function()
			if raising[player] == mine then
				raise(player, nil)
			end
		end)
	end)

	local function spawnDummy(at: CFrame)
		local model = SixBody.make(Instance.new("HumanoidDescription"))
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
