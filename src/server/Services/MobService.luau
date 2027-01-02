--!strict
-- the enemies: one loop thinks for all of them (Rules/Enemy), walks them round walls, lets their blows land and tells
-- the players close by. The bodies are drawn on every client by MobView. How it fits together: docs/combat/ENEMIES.md
local PathfindingService = game:GetService("PathfindingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Arenas = require(ReplicatedStorage.Shared.Data.Arenas)
local Band = require(ReplicatedStorage.Shared.Rules.Band)
local Bosses = require(ReplicatedStorage.Shared.Data.Bosses)
local Items = require(ReplicatedStorage.Shared.Data.Items)
local Mobs = require(ReplicatedStorage.Shared.Data.Mobs)
local NewMobs = require(ReplicatedStorage.Shared.Data.NewMobs)
local GearService = require(script.Parent.GearService)
local Map = require(ReplicatedStorage.Shared.Data.MapLayout)
local Features = require(ReplicatedStorage.Shared.Features)
local Boss = require(ReplicatedStorage.Shared.Rules.Boss)
local Combat = require(ReplicatedStorage.Shared.Rules.Combat)
local Loadout = require(ReplicatedStorage.Shared.Rules.Loadout)
local BossEnd = require(ReplicatedStorage.Shared.Rules.BossEnd)
local BossFight = require(ReplicatedStorage.Shared.Rules.BossFight)
local BossKeep = require(ReplicatedStorage.Shared.Rules.BossKeep)
local BossLaw = require(ReplicatedStorage.Shared.Rules.BossLaw)
local DayCycle = require(ReplicatedStorage.Shared.Rules.DayCycle)
local Den = require(ReplicatedStorage.Shared.Rules.Den)
local Enemy = require(ReplicatedStorage.Shared.Rules.Enemy)
local Footing = require(ReplicatedStorage.Shared.Rules.Footing)
local Guard = require(ReplicatedStorage.Shared.Rules.Guard)
local Hazard = require(ReplicatedStorage.Shared.Rules.Hazard)
local Hurt = require(ReplicatedStorage.Shared.Rules.Hurt)
local Limits = require(ReplicatedStorage.Shared.Rules.Limits)
local MobWire = require(ReplicatedStorage.Shared.Rules.MobWire)
local Orbs = require(ReplicatedStorage.Shared.Rules.Orbs)
local Quest = require(ReplicatedStorage.Shared.Rules.Quest)
local Reward = require(ReplicatedStorage.Shared.Rules.Reward)
local Victory = require(ReplicatedStorage.Shared.Rules.Victory)
local Visit = require(ReplicatedStorage.Shared.Rules.Visit)
local Stand = require(ReplicatedStorage.Shared.Rules.Stand)
local SkillTree = require(ReplicatedStorage.Shared.Rules.SkillTree)
local Stats = require(ReplicatedStorage.Shared.Rules.Stats)
local Status = require(ReplicatedStorage.Shared.Rules.Status)
local Turns = require(ReplicatedStorage.Shared.Rules.Turns)
local Net = require(ReplicatedStorage.Shared.Net)
local PlayerData = require(script.Parent.PlayerDataService)
local CharacterService = require(script.Parent.CharacterService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local StatusService = require(script.Parent.StatusService)
local PlayerGuard = require(script.Parent.PlayerGuard)
local MoveGuard = require(script.Parent.MoveGuard)
local Walls = require(script.Parent.Walls)
local Opening = require(ReplicatedStorage.Shared.Rules.Opening)
local Hazards = require(script.Parent.Hazards)
local MobHands = require(script.Parent.MobHands)
local MobWear = require(script.Parent.MobWear)
local KnockService = require(script.Parent.KnockService)
local ground = require(script.Parent.Ground)
local ArenaData = require(script.Parent.Parent.Map.ArenaData)

-- how many of each live in their field (MapLayout.hunts). The rest wait for their models; a place with its own marker
-- parts (the lab) has only what its markers ask for: workspace.MobSpots.<kind>, attribute Count, also while it runs.
-- A boss is alone in the middle of its field, which is its arena. Where a home stands (Data/Arenas) as many of its kind
-- live there as have a place in Data/HomeLife, the others stay in the field
local COUNT: { [string]: number } = {
	slime = 12,
	mire_slime = 8,
	mire_slime_big = 4,
	oni = 4,
	cloister_oni = 4,
	bramble_witch = 1,
	bramble_witch_new = 1,
	thorn_golem = 1,
	thorn_golem_new = 1,
	vaelith = 1,
}

-- how much softer blows land while a guard from a skill is up
local GUARD = 0.4
-- how long a parried enemy is dazed, what a guard lets through is in Rules/Guard
local PARRY = 1.5
-- half the width of a player
local BODY = 1
-- players this close hear of an enemy, a little further away they are forgotten again
local NEAR, FAR = 170, 190
-- nobody this close: it does not need to think
local ASLEEP = 230
-- it looks this far ahead for water and edges, what is further away it sees when it gets there
local AHEAD = 24
local THINK, SEND = 0.15, 0.1
-- studs an attack may be off the way the clients know
local DRIFT = 0.25
-- a dead body stays this long, the client lets it fall and fade
local REMAINS = 1.7
-- a person falls to his knees first
local REMAINS_DUEL = 3.1
-- after the death of a boss the client needs this long to let the body fade
local FADES = 0.9
local FLAT = Vector3.new(1, 0, 1)

-- where a kind lives. used: the places somebody lives in, or is about to come back to
type Field = {
	kind: string,
	centre: Vector3,
	radius: number,
	count: number,
	used: { [number]: boolean },
	place: Den.Place?,
}
type Mob = {
	field: Field?,
	slot: number,
	-- only a boss has one
	fight: Boss.Fight?,
	-- the boss that called it. It is worth nothing and goes with him
	lord: Mob?,
	-- the one player it fights (the duel of Rules/Opening): the others see it, and can neither hurt it nor be hurt
	owner: Player?,
	-- only one that lives in a home has something to do there
	life: Den.Life?,
	-- only one of the road band (Rules/Band)
	band: Band.Member?,
	brain: Enemy.Brain,
	data: Mobs.Mob,
	model: Model,
	hum: Humanoid,
	-- height of the ground it stands on
	y: number,
	-- where its replicated root was left
	parked: Vector3,
	-- how high it steps
	up: number,
	-- an edge or water has stopped it on its way since it thought last
	refused: boolean,
	target: Player?,
	sense: Enemy.Sense,
	think: number,
	awake: boolean,
	path: Path?,
	corners: { Vector3 },
	corner: number,
	asked: number,
	busy: boolean,
	damage: { [number]: number },
	-- players this attack has already run into
	struck: { [Player]: boolean },
	-- what somebody did during the attack, for the follow-up (Rules/BossFight)
	deed: BossFight.Deed?,
	-- who broke the law of the attack that runs (Rules/BossLaw)
	law: BossLaw.State?,
	told: number,
	-- where the clients think its attack began, and when they were told
	toldX: number,
	toldZ: number,
	toldAt: number,
	sent: Vector3,
	sentAt: number,
	moving: boolean,
	-- a boss that fights with its hands
	hands: MobHands.State?,
}
type Prey = { player: Player, hum: Humanoid, at: Vector3 }
type Shot = {
	answers: string?,
	mob: Mob,
	at: Vector3,
	velocity: Vector3,
	til: number,
	radius: number,
	damage: number,
	blow: string,
	drop: number?,
}

local MobService = {}
local folder: Folder
local mobs: { [Model]: Mob } = {}
local shots: { Shot } = {}
local turns: Turns.Book = {}
local bands: Band.Book = {}
local staggers: { [Player]: Hurt.State } = {}
-- when somebody was last struck, and how long after that a death is still the work of whoever did it
local struck: { [Player]: number } = {}
local FORGET = 6
local known: { [Player]: { [number]: boolean } } = {}
local books: { [Player]: Limits.Book } = {}
local nextId = 0
local pathing = 0

local xpFx = Net.event("XpFx")
local victory = Net.event("Victory")
local blocked = Net.event("Blocked")
local pulled = Net.event("Pulled")
local collectOrb = Net.event("CollectOrb")
local mobState = Net.event("MobState")
local mobShot = Net.event("MobShot")
local hurtFx = Net.event("Hurt")
local mobHazard = Net.event("MobHazard")
local deflected = Net.event("Deflect")
local mobMove = Instance.new("UnreliableRemoteEvent")
mobMove.Name = "MobMove"
mobMove.Parent = mobState.Parent

local function now(): number
	return workspace:GetServerTimeNow()
end

local function chance(): number
	return math.random()
end

local function middle(mob: Mob): Vector3
	return Vector3.new(mob.brain.x, mob.y + mob.data.stand, mob.brain.z)
end

local function feet(mob: Mob): Vector3
	return Vector3.new(mob.brain.x, mob.y, mob.brain.z)
end

-- a prey is made new every frame, so what is found out about it holds for all who ask in that frame
local swims: { [Prey]: boolean } = setmetatable({}, { __mode = "k" }) :: any
local function wet(one: Prey): boolean
	local answer = swims[one]
	if answer == nil then
		answer = Walls.wet(one.at)
		swims[one] = answer
	end
	return answer
end

-- how high the floor is that somebody stands on, or jumps over
local stands: { [Prey]: number } = setmetatable({}, { __mode = "k" }) :: any
local function footing(one: Prey): number
	local answer = stands[one]
	if answer == nil then
		answer = Walls.floor(one.at) or one.at.Y - 3
		stands[one] = answer
	end
	return answer
end

-- it can neither strike him from where it stands nor walk on towards him
local function severed(mob: Mob, one: Prey): boolean
	local line = (one.at - middle(mob)) * FLAT
	local far = line.Magnitude
	if not Enemy.outOfReach(mob.data, far, footing(one) - mob.y) then
		return false
	end
	-- he stands over its head, or an edge is right in front of it
	local ahead = math.min(far, mob.data.radius + 4)
	return far <= Enemy.arm(mob.data) or Walls.dry(feet(mob), line.Unit, ahead, mob.up) < ahead
end

---------------------------------------------------------------- orbs and rewards

type Waiting = { drop: Orbs.Drop, position: Vector3 }
local drops: { [Player]: { [number]: Waiting } } = {}
local nextDrop = 0

-- everyone who helped gets their own orbs, kept here until that player picks them up
local function dropOrbs(player: Player, kind: string, position: Vector3, xp: number)
	local drop = Orbs.new(kind, os.clock())
	if not drop then
		return
	end
	nextDrop += 1
	local mine = drops[player] or {}
	drops[player] = mine
	for id, waiting in mine do
		if os.clock() > waiting.drop.expires then
			mine[id] = nil
		end
	end
	mine[nextDrop] = { drop = drop, position = position }
	xpFx:FireClient(player, position, xp, nextDrop, drop.health, drop.mana)
end

local function collect(player: Player, id: unknown, kind: unknown)
	local book = books[player] or {}
	books[player] = book
	if not Limits.allow(book, "CollectOrb", os.clock()) then
		return
	end
	local mine = drops[player]
	local waiting = if mine and type(id) == "number" then mine[id] else nil
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (waiting and root and hum) or hum.Health <= 0 or type(kind) ~= "string" then
		return
	end
	if not Orbs.take(waiting.drop, kind, os.clock(), (root.Position - waiting.position).Magnitude) then
		return
	end
	local character = PlayerData.get(player)
	local more = 1 + (if character then SkillTree.bonus(character.skills, "orbHeal") else 0)
	if kind == "health" then
		hum.Health = math.min(hum.MaxHealth, hum.Health + hum.MaxHealth * Orbs.health * more)
	else
		local max = (player:GetAttribute("MaxMana") or 100) :: number
		player:SetAttribute(
			"Mana",
			math.min(max, ((player:GetAttribute("Mana") or 0) :: number) + max * Orbs.mana * more)
		)
	end
end

-- what the boss brought him, for the card on his screen. Whoever is far away by now only gets it
local function tellVictory(player: Player, mob: Mob, card: Victory.Card?)
	local char, fight = player.Character, mob.fight
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not (card and fight and root) then
		return
	end
	local home = Vector3.new(mob.brain.homeX, 0, mob.brain.homeZ)
	if ((root.Position - home) * FLAT).Magnitude <= fight.arena + Victory.SLACK then
		victory:FireClient(player, card)
	end
end

local function reward(mob: Mob)
	if mob.lord then
		return
	end
	local kind, at = mob.brain.kind, middle(mob)
	local paid = Reward.credit(mob.damage, kind)
	if mob.fight then
		paid = Boss.credit(mob.fight, paid, mob.damage, now(), function(player)
			return player.UserId
		end)
	end
	local names = {}
	for _, userId in if mob.fight then paid else {} do
		local player = Players:GetPlayerByUserId(userId)
		if player then
			table.insert(names, player.DisplayName)
		end
	end
	for _, userId in paid do
		local player = Players:GetPlayerByUserId(userId)
		local character = player and PlayerData.get(player)
		if player and character then
			local coins = character.coins
			local before = Victory.mark(character)
			local levels, fallen = Reward.kill(character, kind)
			require(script.Parent.BookService).kill(
				player,
				character,
				kind,
				fallen,
				at - Vector3.yAxis * mob.data.stand
			)
			SkillTree.fell(character.skills, kind)
			GearService.fell(player, fallen, at - Vector3.yAxis * mob.data.stand)
			if NewMobs.counts[kind] then
				SkillTree.fell(character.skills, NewMobs.counts[kind])
			end
			if mob.fight then
				-- before the news of the level, so the card is there first
				tellVictory(player, mob, Victory.card(character, before, kind, fallen, names))
			end
			dropOrbs(player, kind, at, mob.data.xp)
			AnalyticsLog.coins(player, character.coins - coins, character.coins, kind)
			AnalyticsLog.step(player, "first kill")
			if levels > 0 then
				AnalyticsLog.step(player, "level 2")
				CharacterService.refresh(player)
			end
			PlayerData.changed(player)
		end
	end
end

---------------------------------------------------------------- telling the clients

local function tellState(player: Player, mob: Mob)
	local b = mob.brain
	local travels = b.attack ~= nil and b.locked
	local x, z = Enemy.origin(b)
	local at = Vector3.new(x, mob.y, z)
	mobState:FireClient(player, b.id, b.state, b.start, at, b.yaw, b.push, b.attack, b.reach, b.react, b.side, travels)
end

-- to everybody who knows of this enemy
local function tell(remote: RemoteEvent, mob: Mob, ...: any)
	for player, ids in known do
		if ids[mob.brain.id] then
			remote:FireClient(player, ...)
		end
	end
end

local function spread(mob: Mob)
	local b, t = mob.brain, now()
	local x, z = Enemy.origin(b)
	-- a wall, the edge of its arena or a player it makes room for has moved it off its way: the mark has to follow
	local off = b.attack ~= nil
		and b.locked
		and t - mob.toldAt > SEND
		and (x - mob.toldX) ^ 2 + (z - mob.toldZ) ^ 2 > DRIFT * DRIFT
	if mob.told == b.version and not off then
		return
	end
	mob.told, mob.toldX, mob.toldZ, mob.toldAt = b.version, x, z, t
	for player, ids in known do
		if ids[mob.brain.id] then
			tellState(player, mob)
		end
	end
end

local function sendPlaces(watching: { Prey }, t: number)
	for _, one in watching do
		local ids = known[one.player] or {}
		known[one.player] = ids
		local spots: { MobWire.Spot } = {}
		for _, mob in mobs do
			local b = mob.brain
			local far = ((middle(mob) - one.at) * FLAT).Magnitude
			if far > (if ids[b.id] then FAR else NEAR) then
				ids[b.id] = nil
				continue
			end
			local new = not ids[b.id]
			if new then
				ids[b.id] = true
				tellState(one.player, mob)
			end
			if (new or t - mob.sentAt < SEND * 0.5) and b.state ~= "dead" then
				table.insert(spots, { id = b.id, x = b.x, y = mob.y, z = b.z, yaw = b.yaw, speed = b.speed })
				if #spots == MobWire.MOST then
					mobMove:FireClient(one.player, MobWire.pack(t, spots))
					spots = {}
				end
			end
		end
		if #spots > 0 then
			mobMove:FireClient(one.player, MobWire.pack(t, spots))
		end
	end
end

---------------------------------------------------------------- hurting players

-- a guard only covers the front; raised at the last moment it throws the blow back. at: when the blow landed. Answers
-- what it did and the share of the damage that still gets through
local function raised(
	player: Player,
	root: BasePart,
	from: Vector3,
	at: number,
	answers: string?,
	above: boolean?
): (string?, number, boolean)
	local character = PlayerData.get(player)
	local weapon = character and Items[character.weapon.id]
	local spec = weapon and Guard.of(weapon.weaponType)
	if not spec then
		return nil, 1, false
	end
	local stopped = Guard.judge(spec, {
		from = player:GetAttribute("BlockFrom") :: number?,
		since = player:GetAttribute("BlockSince") :: number?,
		till = player:GetAttribute("BlockTill") :: number?,
		dull = player:GetAttribute("BlockDull") == true,
	}, at)
	local line = (from - root.Position) * FLAT
	-- a hand out of the air has no side
	if not stopped or (not above and line.Magnitude > 0.1 and line.Unit:Dot(root.CFrame.LookVector) < spec.front) then
		return nil, 1, false
	end
	if answers then
		local held = at - ((player:GetAttribute("BlockFrom") :: number?) or at)
		local left, through = BossFight.guarded(answers, stopped, spec.through, held, spec.perfect)
		return left, through, true
	end
	return stopped, spec.through, true
end

-- what an attack of a Mobs row leaves of a guard, in the letters of Rules/BossFight
local function guardOf(attack: Mobs.Attack): string?
	return if attack.guard == "ignore"
		then ""
		elseif attack.guard == "break" then "P"
		elseif attack.guard == "half" then "Pb"
		else nil
end

-- one blow on one player. thrown: it came through the air, so a perfect block does not reach the one who sent it.
-- knock: it can throw him to the ground
local wound
function wound(
	mob: Mob,
	victim: Prey,
	from: Vector3,
	damage: number,
	blow: string,
	thrown: boolean?,
	knock: boolean?,
	late: number?,
	answers: string?,
	above: boolean?
)
	local player, body = victim.player, victim.hum.Parent
	local root = body and body:FindFirstChild("HumanoidRootPart") :: BasePart?
	local landed = now()
	-- a roll is judged when the blow lands, never again after the wait below
	if not root or victim.hum.Health <= 0 or (not late and PlayerGuard.protected(player, landed)) then
		return
	elseif mob.owner and mob.owner ~= player then
		return
	end
	-- the press of a perfect block may still be on its way, stamped before the blow
	if not late and raised(player, root, from, landed, answers, above) ~= "perfect" then
		local wait = Guard.grace(player:GetNetworkPing())
		task.delay(wait, wound, mob, victim, from, damage, blow, thrown, knock, landed, answers, above)
		return
	end
	landed = late or landed
	local character = PlayerData.get(player)
	local guard = if character then SkillTree.bonus(character.skills, "damageTaken") else 0
	local shield = player:GetAttribute("GuardUntil") :: number?
	local shielded = shield ~= nil and shield > now()
	if shielded then
		guard -= GUARD
	end
	if character then
		guard += Stats.of(character, mob.brain.kind).guard
	end
	-- his own machine throws his body back
	MoveGuard.grant(player, 20, 1.5, "blow")
	local stopped, through, held = raised(player, root, from, landed, answers, above)
	-- against a boss the guard holds better, or blocking would be as deadly as standing there
	if stopped == "blocked" and mob.brain.data.boss then
		through *= BossFight.CHIP
	end
	if held and not stopped and answers == "P" then
		-- the guard is beaten down
		player:SetAttribute("BlockTill", landed)
	end
	if stopped then
		blocked:FireClient(player, from, stopped == "perfect")
	end
	if stopped == "perfect" then
		mob.deed = "parried"
		local character = Features.Quests and PlayerData.get(player)
		if character then
			local field = Visit.field(victim.at.X, victim.at.Z)
			if #Quest.record(character, { kind = "parry", target = mob.brain.kind, field = field }) > 0 then
				PlayerData.changed(player)
			end
		end
		-- three in a row bring a boss down, its hands the same
		if mob.brain.data.boss then
			local count = Enemy.parried(mob.brain, player, now())
			-- the prompt is only shown to who may (client/Finishers)
			if mob.brain.took[player] then
				mob.model:SetAttribute("Part" .. player.UserId, true)
			end
			if count == Enemy.PARRIES then
				mob.model:SetAttribute("FinishFirst", player.UserId)
				mob.model:SetAttribute("FinishFirstTill", now() + Enemy.FIRST)
				mob.model:SetAttribute("FinishAnyone", nil)
				for _, one in Players:GetPlayers() do
					mob.model:SetAttribute("Parry" .. one.UserId, nil)
				end
				Turns.done(turns, mob)
				if mob.hands then
					MobHands.fell(mob.hands, now())
				end
				spread(mob)
			elseif count > 0 then
				mob.model:SetAttribute("Parry" .. player.UserId, count)
			end
		end
		if not thrown then
			Enemy.daze(mob.brain, PARRY, now())
			Enemy.pull(mob.brain, victim.at.X, victim.at.Z, -6)
			require(script.Parent.RelicService).parried(player, mob.model, victim.at)
		end
		return
	end
	local armor = StatusService.get(body, "armor")
	local weak = StatusService.get(mob.model, "weaken")
	local incoming = Status.incoming(damage, armor, weak, guard) * through
	local rest = StatusService.absorb(body, incoming)
	if mob.owner then
		local spared, met = Opening.spare(victim.hum.Health, victim.hum.MaxHealth, rest)
		rest = spared
		if met then
			player:SetAttribute("SecondWind", ((player:GetAttribute("SecondWind") or 0) :: number) + 1)
		end
	end
	-- hit is hit, whoever threw it and whatever a shield soaked up. A block and a roll are not
	if not stopped and incoming > 0 then
		for _, other in mobs do
			if Enemy.unstreak(other.brain, player) then
				other.model:SetAttribute("Parry" .. player.UserId, nil)
			end
		end
	end
	if rest > 0 then
		mob.deed = mob.deed or "hit"
		-- CampService writes down who struck last
		player:SetAttribute("HurtBy", mob.brain.kind)
		local at = os.clock()
		struck[player] = at
		task.delay(FORGET, function()
			if struck[player] == at then
				struck[player] = nil
				player:SetAttribute("HurtBy", nil)
			end
		end)
		if rest >= victim.hum.Health then
			-- so everybody sees him fall the way he was struck (client/Ragdoll6)
			body:SetAttribute("BeatenFrom", from)
			body:SetAttribute("BeatenBlow", blow)
		end
		victim.hum:TakeDamage(math.min(rest, victim.hum.Health))
	end
	if not stopped then
		if knock and rest > 0 and not shielded and victim.hum.Health > 0 and KnockService.throw(player, from) then
			hurtFx:FireClient(player, from, rest, blow, 0)
			return
		end
		local state = staggers[player] or Hurt.new()
		staggers[player] = state
		hurtFx:FireClient(player, from, rest, blow, Hurt.take(state, blow, now()))
	end
end

local function reaches(mob: Mob, victim: Prey): boolean
	local at = middle(mob)
	return math.abs(victim.at.Y - at.Y) < mob.data.height / 2 + 4 and Walls.clear(at, victim.at)
end

local function drag(mob: Mob, victim: Prey, short: number)
	local line = (middle(mob) - victim.at) * FLAT
	local far = line.Magnitude - short
	if far <= 1 then
		return
	end
	local body = victim.hum.Parent
	local root = body and body:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local feetAt = root.Position - Vector3.new(0, Stand.of(victim.hum, root), 0)
	far = math.min(far, Walls.dry(feetAt, line.Unit, far, mob.up))
	MoveGuard.grant(victim.player, far + 4, 1, "pull")
	pulled:FireClient(victim.player, root.Position + line.Unit * far)
end

local function strike(mob: Mob, attack: Mobs.Attack, prey: { Prey }, event: Enemy.Event)
	local b, index = mob.brain, event.index
	-- where it was at the very moment of the blow, which is where the mark lay
	local x, z, yaw = b.x + (event.dx or 0), b.z + (event.dz or 0), event.yaw or b.yaw
	-- a row says what every blow of an attack is by itself
	local one: any = (attack :: any).strikes and (attack :: any).strikes[index]
	local shape: any = Enemy.blows(attack)[index].shape
	local damage = mob.data.damage * (one and one.damage or attack.damage)
	local turn = Enemy.turnOf(shape, index)
	-- a blow of a hand lands where its mark was laid, not where the boss stands
	local aimed = one and one.aim
	if aimed then
		local spot = mob.hands and mob.hands.spots[index]
		if not spot then
			return
		end
		x, z, yaw = spot.x, spot.z, spot.yaw
	end
	for _, victim in prey do
		local dx, dz = victim.at.X - x, victim.at.Z - z
		if one and one.law then
			if mob.law and mob.law.broke[victim.player] then
				local share = victim.hum.MaxHealth * BossLaw.SHARE
				wound(mob, victim, middle(mob), share, one.blow or attack.blow, nil, one.knock, nil, one.answers)
			end
			continue
		elseif
			not Enemy.inShape(shape, yaw + turn, dx, dz, BODY)
			-- from above no wall is in the way
			or if aimed then math.abs(victim.at.Y - mob.y) > 30 else not reaches(mob, victim)
		then
			continue
		elseif (attack.jump or (one and string.find(one.answers, "J"))) and Hazards.lifted(victim.at) then
			continue
		end
		local blow = one and one.blow or attack.blow
		local knock = if one and one.knock then true else attack.knock
		-- a roll that saves from the blow saves from the thread
		local dragged = one and one.pull and not PlayerGuard.protected(victim.player, now())
		local answers = one and one.answers or guardOf(attack)
		wound(mob, victim, middle(mob), damage, blow, nil, knock, nil, answers, aimed ~= nil)
		if dragged and victim.hum.Health > 0 then
			drag(mob, victim, one.pull)
		end
	end
end

-- the body runs into people, each of them once
local function sweep(mob: Mob, attack: Mobs.Attack, prey: { Prey })
	local b = mob.brain
	local reach = (attack.sweep :: any).radius + BODY
	for _, victim in prey do
		local dx, dz = victim.at.X - b.x, victim.at.Z - b.z
		if not mob.struck[victim.player] and dx * dx + dz * dz <= reach * reach and reaches(mob, victim) then
			mob.struck[victim.player] = true
			local answers = (attack.sweep :: any).answers or guardOf(attack)
			local from = middle(mob)
			wound(mob, victim, from, mob.data.damage * attack.damage, attack.blow, nil, attack.knock, nil, answers)
		end
	end
end

-- high into the air and down on the spot the target stands on: the ground there is marked, and no guard helps
local function lob(mob: Mob, attack: Mobs.Attack, prey: { Prey }, from: Vector3, t: number)
	local shot = attack.shot :: any
	for _, one in prey do
		if one.player == mob.target then
			local floor = Walls.floor(one.at) or one.at.Y - 3
			local spot = Vector3.new(one.at.X, floor, one.at.Z)
			local velocity = (spot - from) / shot.lob + Vector3.new(0, shot.drop * shot.lob / 2, 0)
			local blow = { damage = mob.data.damage * attack.damage, blow = attack.blow :: string, answers = "" }
			Hazards.patch(mob, spot, shot.burst, t + shot.lob, 0, blow)
			tell(mobHazard, mob, "patch", mob.brain.id, { spot }, shot.burst, t, t + shot.lob, 0, "arrow")
			tell(mobShot, mob, mob.brain.id, mob.brain.kind, mob.brain.attack, from, velocity, t)
		end
	end
end

local function shoot(mob: Mob, attack: Mobs.Attack, prey: { Prey }, t: number, index: number)
	local shot = attack.shot :: any
	local fanned = attack.fanned
	local fx, fz = Enemy.look(mob.brain.yaw + math.rad(fanned and fanned[index] or 0))
	local look = Vector3.new(fx, 0, fz)
	local from = middle(mob) + Vector3.new(0, shot.lift or mob.data.height * 0.3, 0) + look * mob.data.radius
	if shot.lob then
		lob(mob, attack, prey, from, t)
		return
	end
	local way, velocity = look, look * shot.speed
	for _, one in prey do
		if one.player == mob.target then
			-- it aims where it looks, only the height follows the target, so stepping aside works
			local far = math.max(((one.at - from) * FLAT).Magnitude, 1)
			way = (look * far + Vector3.new(0, math.clamp(one.at.Y - from.Y, -far, far), 0)).Unit
			velocity = way * shot.speed
			if shot.drop then
				-- aimed over him by as much as it falls on the way
				local time = far / shot.speed
				velocity = look * shot.speed
					+ Vector3.new(0, math.clamp(one.at.Y - from.Y, -far, far) / time + shot.drop * time / 2, 0)
			end
		end
	end
	table.insert(shots, {
		mob = mob,
		at = from,
		velocity = velocity,
		til = t + shot.life,
		radius = shot.radius,
		damage = mob.data.damage * attack.damage,
		blow = attack.blow,
		answers = guardOf(attack),
		drop = shot.drop,
	})
	tell(mobShot, mob, mob.brain.id, mob.brain.kind, mob.brain.attack, from, velocity, t)
end

local function fly(prey: { Prey }, t: number, dt: number)
	for i = #shots, 1, -1 do
		local shot = shots[i]
		local to = shot.at + shot.velocity * dt
		if shot.drop then
			shot.velocity -= Vector3.new(0, shot.drop * dt, 0)
		end
		local wall = Walls.hit(shot.at, to)
		if wall then
			to = wall.Position
		end
		local over = wall ~= nil or t > shot.til
		for _, one in prey do
			local a, b, p = shot.at, to, one.at
			if Enemy.passes({ a.X, a.Y, a.Z }, { b.X, b.Y, b.Z }, { p.X, p.Y, p.Z }, shot.radius + BODY + 0.6) then
				wound(
					shot.mob,
					one,
					shot.at - shot.velocity.Unit * 4,
					shot.damage,
					shot.blow,
					true,
					nil,
					nil,
					shot.answers
				)
				over = true
				break
			end
		end
		shot.at = to
		if over then
			table.remove(shots, i)
		end
	end
end

---------------------------------------------------------------- bosses

local spawnMob: (kind: string, home: Vector3, field: Field?, slot: number, lord: Mob?) -> Mob

local function crowdOf(mob: Mob, fight: Boss.Fight, all: { Prey }): { [any]: Boss.One }
	local out: { [any]: Boss.One } = {}
	local b = mob.brain
	for _, one in all do
		local x, z = one.at.X, one.at.Z
		local far = math.sqrt((x - b.homeX) ^ 2 + (z - b.homeZ) ^ 2)
		if Boss.within(fight, far, one.at.Y - mob.y) then
			out[one.player] = {
				far = far,
				near = math.sqrt((x - b.x) ^ 2 + (z - b.z) ^ 2),
				alive = one.hum.Health > 0,
			}
		end
	end
	return out
end

-- a stronger or a weaker boss keeps the share of health it had
local function strengthen(mob: Mob, count: number)
	local row = (mob.data :: any).fight
	-- in the lab the owner fights a party boss alone: LabBossScale is how many it is built for, 1 when not set
	if row and row.solo and Features.Lab then
		local set = workspace:GetAttribute("LabBossScale")
		local built = if type(set) == "number" then set else 1
		local data = Mobs[mob.brain.kind]
		if built < row.party then
			data = table.clone(data)
			data.health *= row.solo.health
			data.damage *= row.solo.damage
		end
		mob.data, mob.brain.data = data, data
		count = math.max(count, built)
	end
	local health: number, firm: number
	if row then
		health, firm = BossFight.strength(row, count)
	else
		health, firm = Boss.strength(count)
	end
	local hum = mob.hum
	local share = hum.Health / hum.MaxHealth
	hum.MaxHealth = mob.data.health * health
	hum.Health = hum.MaxHealth * share
	mob.brain.firm = firm
end

local function phase(mob: Mob, fight: Boss.Fight)
	local spec = fight.spec.phases[fight.phase]
	local allowed = {}
	for _, id in spec.attacks do
		allowed[id] = true
	end
	mob.brain.allowed, mob.brain.breath, mob.brain.next = allowed, spec.breath, spec.opens
	mob.brain.phase = fight.phase
end

-- everybody it called falls with it
local function dismiss(mob: Mob, gone: (Mob) -> ())
	for _, other in mobs do
		if other.lord == mob then
			gone(other)
		end
	end
	Hazards.clear(mob)
	tell(mobHazard, mob, "clear", mob.brain.id)
end

local function command(mob: Mob, fight: Boss.Fight, crowd: { [any]: Boss.One }, t: number, gone: (Mob) -> ())
	local b = mob.brain
	-- a knockdown runs to its end and takes the finisher first, the next phase begins after it
	local free = Enemy.mayChange(b)
	local share = mob.hum.Health / mob.hum.MaxHealth
	for _, event in Boss.step(fight, crowd, b.hurt, free, share, t) do
		if event == "wake" then
			phase(mob, fight)
			-- an entrance is drawn from facing whoever woke it
			local own = (mob.data :: any).fight
			if own and not own.fixed then
				-- asleep it has no target yet: whoever stands closest woke it
				local nearest, way = math.huge, Vector3.zero
				for player in crowd do
					local char = (player :: any).Character
					local root = char and char:FindFirstChild("HumanoidRootPart")
					if root then
						local line = (root.Position - middle(mob)) * FLAT
						if line.Magnitude < nearest then
							nearest, way = line.Magnitude, line
						end
					end
				end
				if way.Magnitude > 0.1 then
					b.yaw = Enemy.facing(way.X, way.Z)
					b.version += 1
					-- the camera of the entrance reads this, and the root does not follow a turn on the spot
					local body = mob.model.PrimaryPart :: BasePart
					body.CFrame = CFrame.new(body.Position) * CFrame.Angles(0, b.yaw, 0)
				end
			end
			Enemy.roar(b, fight.spec.wake, t, "wake")
		elseif event == "phase" then
			Turns.done(turns, mob)
			-- the second wind (BossFight.WIND): whoever still stands in the fight gets some health back
			local wind = (mob.data :: any).fight and (mob.data :: any).fight.wind
				or (fight.spec :: any).wind
				or BossFight.WIND
			for who, one in crowd do
				local char = (who :: any).Character
				local hum = char and char:FindFirstChildOfClass("Humanoid")
				if wind > 0 and hum and hum.Health > 0 and one.alive and Boss.fights(fight, who) then
					hum.Health = math.min(hum.MaxHealth, hum.Health + hum.MaxHealth * wind)
				end
			end
			phase(mob, fight)
			-- a row times every change by its own clip
			local row = (mob.data :: any).fight
			local change = row and row.phases[fight.phase].change
			Enemy.roar(b, if change then change.time else fight.spec.roar, t)
		elseif event == "scale" then
			strengthen(mob, fight.count)
		elseif event == "reset" then
			Turns.done(turns, mob)
			Enemy.goHome(b, t)
			dismiss(mob, gone)
		end
	end
end

-- home and well: whoever comes next finds it as it was
local function settle(mob: Mob, fight: Boss.Fight)
	Boss.rest(fight)
	local place = if Features.Arenas then Arenas.list[NewMobs.replaces[mob.brain.kind] or mob.brain.kind] else nil
	if place then
		mob.brain.yaw = place.yaw
	end
	mob.model:SetAttribute("BossYaw", mob.brain.yaw)
	strengthen(mob, 1)
	mob.brain.allowed, mob.brain.next, mob.brain.phase, mob.brain.memory = nil, nil, nil, nil
	table.clear(mob.brain.parries)
	table.clear(mob.brain.pressed)
	table.clear(mob.brain.warded)
	table.clear(mob.brain.took)
	mob.brain.first, mob.brain.anyone = nil, nil
	mob.model:SetAttribute("FinishFirst", nil)
	mob.model:SetAttribute("FinishAnyone", nil)
	for _, player in Players:GetPlayers() do
		mob.model:SetAttribute("Parry" .. player.UserId, nil)
		mob.model:SetAttribute("Part" .. player.UserId, nil)
	end
end

local function plant(mob: Mob, attack: Mobs.Attack, index: number, prey: { Prey })
	local zones, fight = attack.zones, mob.fight
	if not zones or not fight then
		return
	end
	local b = mob.brain
	local home = { x = b.homeX, z = b.homeZ }
	local spots
	if zones.at == "players" then
		local under = {}
		for _, one in prey do
			if Boss.fights(fight, one.player) then
				table.insert(under, { x = one.at.X, z = one.at.Z })
			end
		end
		spots = Hazard.under(under, zones.count, zones.radius, home, fight.arena, chance)
	else
		spots = Hazard.scatter(zones.count, zones.radius, home, fight.arena, chance)
	end
	local burst, places = b.start + attack.hits[index], {}
	local blow = { damage = mob.data.damage * attack.damage, blow = attack.blow :: string }
	for _, spot in spots do
		local at =
			Vector3.new(spot.x, Walls.floor(Vector3.new(spot.x, mob.y, spot.z)) or ground(spot.x, spot.z), spot.z)
		table.insert(places, at)
		Hazards.patch(mob, at, zones.radius, burst, zones.stay or 0, blow)
	end
	tell(mobHazard, mob, "patch", b.id, places, zones.radius, burst - zones.warn, burst, zones.stay or 0, zones.ground)
end

local function ripple(mob: Mob, attack: Mobs.Attack, event: Enemy.Event)
	local strikes, b, index = (attack :: any).strikes, mob.brain, event.index
	local wave = if strikes then strikes[index].ring else attack.wave
	if wave then
		local at = Vector3.new(b.x + (event.dx or 0), mob.y, b.z + (event.dz or 0))
		if strikes and strikes[index].aim then
			local spot = mob.hands and mob.hands.spots[index]
			if not spot then
				return
			end
			at = Vector3.new(spot.x, mob.y, spot.z)
		end
		local start = b.start + attack.hits[index]
		local blow = { damage = mob.data.damage * attack.damage, blow = attack.blow :: string }
		Hazards.wave(mob, at, start, wave.speed, wave.reach, blow)
		tell(mobHazard, mob, "wave", b.id, at, start, wave.speed, wave.reach, Enemy.blows(attack)[index].shape)
	end
end

local function summon(mob: Mob, attack: Mobs.Attack)
	local call, fight = attack.call, mob.fight
	if not call or not fight or not Mobs[call.kind] then
		return
	end
	local here = 0
	for _, other in mobs do
		here += if other.lord == mob and other.brain.state ~= "dead" then 1 else 0
	end
	local turn = math.random() * 2 * math.pi
	local fixed = (mob.data :: any).fight and (mob.data :: any).fight.fixed
	for i = 1, math.min(call.count, call.most - here) do
		-- one that never turns has a wall behind it: they come in front
		local a = if fixed then -math.pi / 2 + (math.random() - 0.5) * 2.2 else turn + i / call.count * 2 * math.pi
		local home = Vector3.new(mob.brain.homeX, mob.y, mob.brain.homeZ)
			+ Vector3.new(math.cos(a), 0, math.sin(a)) * fight.arena * 0.6
		local helper = spawnMob(call.kind, home, nil, 0, mob)
		helper.brain.hurt = true
		local entrance = (helper.data :: any).entrance
		if entrance then
			Enemy.roar(helper.brain, entrance, now(), "wake")
		end
	end
end

-- what a health bar needs, as attributes of the model beside its Humanoid (client/BossFeed)
local function feed(mob: Mob, fight: Boss.Fight)
	local model, b = mob.model, mob.brain
	local most = 0
	for _, count in b.parries do
		most = math.max(most, count)
	end
	model:SetAttribute("BossStage", fight.stage)
	model:SetAttribute("BossPhase", fight.phase)
	model:SetAttribute("BossPlayers", fight.count)
	-- the best count of anybody; each player's own is Parry<UserId>
	model:SetAttribute("BossStance", math.round(most / Enemy.PARRIES * 50) / 50)
end

local function broke(mob: Mob, attack: Mobs.Attack, at: Vector3, t: number)
	local b = mob.brain
	local spot = Vector3.new(at.X, Walls.floor(at) or mob.y, at.Z)
	tell(mobHazard, mob, "patch", b.id, { spot }, 3, t, b.start + attack.hits[#attack.hits], 0, "gold")
end

-- somebody hurt it or what it called while the attack forbids it
local function swung(mob: Mob, player: Player)
	local attack = mob.brain.attack and mob.data.attacks[mob.brain.attack]
	local law, state = attack and (attack :: any).law, mob.law
	local char = player.Character
	if law and state and char and BossLaw.struck(state, law, player, now() - mob.brain.start) then
		broke(mob, attack :: any, char:GetPivot().Position, now())
	end
end

---------------------------------------------------------------- finding the way

-- asks for a way round what blocks the straight line. A few at a time, each enemy once a second at most
local function findPath(mob: Mob, goal: Vector3)
	if mob.busy or pathing >= 4 or os.clock() - mob.asked < 1 then
		return
	end
	mob.busy, mob.asked = true, os.clock()
	pathing += 1
	task.spawn(function()
		local path = mob.path
			or PathfindingService:CreatePath({
				AgentRadius = math.ceil(mob.data.radius),
				AgentHeight = math.ceil(mob.data.height),
				AgentCanJump = false,
				-- an enemy never enters water
				Costs = { Water = math.huge },
				WaypointSpacing = 6,
			})
		mob.path = path
		local ok = pcall(function()
			path:ComputeAsync(middle(mob), goal)
		end)
		pathing -= 1
		mob.busy = false
		if ok and path.Status == Enum.PathStatus.Success then
			local corners = {}
			for _, point in path:GetWaypoints() do
				table.insert(corners, point.Position)
			end
			-- the first one is where it stands
			mob.corners, mob.corner = corners, 2
		else
			mob.corners = {}
		end
	end)
end

-- what the band needs to know of a man and his target, and where it pushes him
local function banded(member: Band.Member, mob: Mob, best: Prey?, t: number): (number, number)
	local root = best and (best.hum.Parent :: Instance):FindFirstChild("HumanoidRootPart") :: BasePart?
	local behind = best ~= nil
		and root ~= nil
		and (middle(mob) - best.at):Dot(root.CFrame.LookVector) < -0.3 * (middle(mob) - best.at).Magnitude
	local state = best and staggers[best.player]
	local reeling = state ~= nil and state.til > t
	local share = mob.hum.Health / mob.hum.MaxHealth
	local at = if best then best.at else Vector3.zero
	return Band.think(member, best and best.player, at.X, at.Z, behind, reeling, share, t, chance)
end

-- what it knows of the world, a few times a second. all: the fallen as well
local function think(mob: Mob, prey: { Prey }, all: { Prey }, t: number, gone: (Mob) -> ())
	local b, data = mob.brain, mob.data
	local at = middle(mob)
	local home = Vector3.new(b.homeX, at.Y, b.homeZ)
	local life = mob.life
	local hunting = b.hurt or not Den.calm(b.state)
	local best: Prey?, closest, nearest = nil, math.huge, math.huge
	local fight, chosen = mob.fight, nil
	if fight then
		local crowd = crowdOf(mob, fight, all)
		-- one that is beaten is over: nobody leaving heals it
		if not b.beaten then
			command(mob, fight, crowd, t, gone)
		end
		chosen = Boss.pick(fight, crowd, t)
	end
	for _, one in prey do
		if mob.owner and one.player ~= mob.owner then
			continue
		end
		local far = ((one.at - at) * FLAT).Magnitude
		nearest = math.min(nearest, far)
		if fight then
			best = if one.player == chosen then one else best
			continue
		end
		if
			far
				> (if hunting
					then data.keep
					else data.sight * (if life then Den.sight(life, b, one.at.X - at.X, one.at.Z - at.Z) else 1))
			or math.abs(one.at.Y - at.Y) > 30
			or ((one.at - home) * FLAT).Magnitude > data.leash + 6
		then
			continue
		end
		-- somebody in the water, on a rock or across a drop is left alone, unless it is after him already or he comes
		-- within reach
		if not hunting and Enemy.outOfReach(data, far, footing(one) - mob.y) then
			local ahead = math.min(far, AHEAD)
			if
				far <= Enemy.arm(data)
				or wet(one)
				or Walls.dry(feet(mob), ((one.at - at) * FLAT).Unit, ahead, mob.up) < ahead
			then
				continue
			end
		end
		-- it does not change its mind for a few studs
		local felt = if one.player == mob.target then far - 6 else far
		if felt < closest and (hunting or Walls.clear(at, one.at)) then
			best, closest = one, felt
		end
	end
	mob.awake = nearest < ASLEEP or not Den.calm(b.state)
	mob.think = t + (if mob.awake then THINK else 1)
	mob.target = best and best.player
	local sense = mob.sense
	sense.target = if best then { x = best.at.X, z = best.at.Z, seen = Walls.clear(at, best.at) } else nil
	sense.slow = StatusService.get(mob.model, "slow")

	-- away from the others that stand too close
	local push = Vector3.zero
	for _, other in mobs do
		if other ~= mob and other.brain.state ~= "dead" then
			local gap = Vector3.new(b.x - other.brain.x, 0, b.z - other.brain.z)
			local room = data.radius + other.data.radius + 0.8
			if gap.Magnitude < room then
				local way = if gap.Magnitude > 0.05 then gap.Unit else Vector3.new(math.sin(b.id), 0, math.cos(b.id))
				push += way * (room - gap.Magnitude) * 3
			end
		end
	end
	sense.pushX, sense.pushZ = math.clamp(push.X, -8, 8), math.clamp(push.Z, -8, 8)
	if mob.band then
		local x, z = banded(mob.band, mob, best, t)
		sense.pushX, sense.pushZ = sense.pushX + x, sense.pushZ + z
	end

	local goal = if b.state == "leash" then home elseif best and b.state == "chase" then best.at else nil
	if goal then
		local line = (goal - at) * FLAT
		local far = line.Magnitude
		-- nobody finds a way to somebody in the water, so it runs straight to the shore
		local swimmer = b.state == "chase" and best ~= nil and wet(best)
		local ahead = math.min(far, AHEAD)
		if
			far < 2
			or (
				Walls.room(at, line.Unit, far, data.radius) >= far - data.radius - 1.5
				and (swimmer or Walls.dry(feet(mob), line.Unit, ahead, mob.up) >= ahead)
			)
		then
			mob.corners = {}
		else
			findPath(mob, goal)
		end
	else
		mob.corners = {}
	end

	if not fight then
		local cut = false
		if best and Enemy.attacking(b) then
			-- a leap that falls short at the edge does not bring it closer
			cut = b.cut ~= nil and severed(mob, best)
		elseif best and (mob.refused or mob.corners[mob.corner] == nil) then
			local line = (best.at - at) * FLAT
			local far = line.Magnitude
			local ahead = math.min(far, data.radius + 4)
			-- the second look is for what no path leads round: an edge beside the straight line, or a wall
			cut = severed(mob, best)
				or (
					Enemy.outOfReach(data, far, footing(best) - mob.y)
					and (mob.refused or Walls.room(at, line.Unit, ahead, data.radius) < ahead - data.radius - 1.5)
				)
		end
		mob.refused = false
		if Enemy.waits(b, cut, t) then
			mob.target, mob.sense.target, mob.corners = nil, nil, {}
		end
	end
end

local function nextCorner(mob: Mob): { x: number, z: number }?
	while true do
		local point = mob.corners[mob.corner]
		if not point then
			return nil
		end
		local dx, dz = point.X - mob.brain.x, point.Z - mob.brain.z
		if dx * dx + dz * dz > 4 then
			return { x = point.X, z = point.Z }
		end
		mob.corner += 1
	end
end

---------------------------------------------------------------- living and dying

local fill: (field: Field) -> ()

local function remove(mob: Mob)
	mobs[mob.model] = nil
	if mob.hands then
		MobHands.destroy(mob.hands)
	end
	if mob.band then
		Band.leave(bands, mob.band, mob, now(), false)
	end
	if mob.life then
		Den.quit(mob.life)
	end
	for _, ids in known do
		ids[mob.brain.id] = nil
	end
	mob.model:Destroy()
end

local handHit: (state: MobHands.State, side: any, player: Player, damage: number) -> boolean

local function die(mob: Mob)
	if mob.brain.state == "dead" then
		return
	end
	Enemy.die(mob.brain, now())
	if mob.life then
		Den.quit(mob.life)
	end
	Turns.done(turns, mob)
	if mob.band then
		Band.leave(bands, mob.band, mob, now(), true)
	end
	reward(mob)
	spread(mob)
	local fight = mob.fight
	if fight then
		fight.stage = "over"
		feed(mob, fight)
		dismiss(mob, die)
	end
	local remains = if fight
		then math.max(REMAINS, fight.spec.fall + FADES, BossEnd.remains(mob.brain.kind))
		elseif mob.data.duel then REMAINS_DUEL
		else REMAINS
	task.delay(remains, remove, mob)
	local field, slot = mob.field, mob.slot
	if field then
		task.delay(math.max(mob.data.respawn, remains), function()
			-- unless it has been taken out of its field meanwhile, and another stands there already
			if mob.field == field then
				field.used[slot] = nil
				fill(field)
			end
		end)
	end
end

-- the ground beside and behind a boss that sits against a wall is one solid block nobody gets into (Rules/BossKeep). It
-- is made once and stays when the boss is gone, or somebody would stand in it when the next one comes
local closedOff: { [Field]: boolean } = {}
local function shut(field: Field, closed: BossKeep.Closed, foot: CFrame)
	if closedOff[field] then
		return
	end
	closedOff[field] = true
	local keeps = workspace:FindFirstChild("BossKeeps")
	if not keeps then
		local made = Instance.new("Folder")
		made.Name, made.Parent = "BossKeeps", workspace
		keeps = made
	end
	local box = BossKeep.box(closed, field.radius)
	local part = Instance.new("Part")
	part.Name, part.Anchored, part.Transparency = "BossKeep", true, 1
	part.CanTouch, part.CastShadow = false, false
	part.CustomPhysicalProperties = PhysicalProperties.new(1, 0, 0, 100, 1)
	part.Size, part.CFrame = Vector3.new(box.wide, box.tall, box.deep), foot * CFrame.new(box.x, box.y, box.z)
	part:AddTag("NoClimb")
	part.Parent = keeps
end

function spawnMob(kind: string, home: Vector3, field: Field?, slot: number, lord: Mob?): Mob
	local data = Mobs[kind]
	nextId = nextId % 65535 + 1
	local brain = Enemy.new(kind, nextId, home.X, home.Z, now())
	-- in its own arena a boss sleeps facing the way in
	local place = if Features.Arenas then Arenas.list[NewMobs.replaces[kind] or kind] else nil
	brain.yaw = if place
		then place.yaw
		elseif (data :: any).fight and (data :: any).fight.fixed then 0 -- the lab is walked into from the south

		elseif (data :: any).fight then math.pi
		else math.random() * 2 * math.pi
	local y = ground(home.X, home.Z)
	local model = Instance.new("Model")
	model.Name = data.name
	local root = Instance.new("Part")
	root.Name = "HumanoidRootPart"
	root.Anchored, root.CanCollide, root.CanTouch = true, false, false
	root.Transparency = 1
	root.Size = Vector3.new(data.radius * 1.6, data.height * 0.9, data.radius * 1.6)
	root.CFrame = CFrame.new(home.X, y + data.stand, home.Z) * CFrame.Angles(0, brain.yaw, 0)
	root.Parent = model
	local hum = Instance.new("Humanoid")
	hum.RequiresNeck, hum.BreakJointsOnDeath = false, false
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.MaxHealth, hum.Health = data.health, data.health
	hum.DisplayName = data.name
	hum.Parent = model
	model.PrimaryPart = root
	model:SetAttribute("Kind", kind)
	model:SetAttribute("Id", brain.id)
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	-- parts of one rig of which each body shows only one
	local holds = (data :: any).holds
	if holds then
		local kept, hidden = math.random(#holds), {}
		for i, name in holds do
			if i ~= kept then
				table.insert(hidden, name)
			end
		end
		model:SetAttribute("Hide", table.concat(hidden, ","))
	end

	local mob: Mob
	mob = {
		field = field,
		slot = slot,
		fight = if data.boss and field then Boss.new(Bosses[kind], field.radius) else nil,
		lord = lord,
		life = nil,
		band = Band.join(bands, brain),
		brain = brain,
		data = data,
		model = model,
		hum = hum,
		y = y,
		parked = root.Position,
		up = Footing.up(data.stand),
		refused = false,
		target = nil,
		sense = {
			target = nil,
			corner = nil,
			ask = function(blowAt: number, attack: Mobs.Attack): boolean
				local class, t = Turns.class(attack :: any), now()
				local last = blowAt + Enemy.lastBlow(attack) - Enemy.firstBlow(attack)
				local fight, band = mob.fight, mob.band
				if band then
					local id = Band.name(mob.data.attacks, attack)
					return mob.target ~= nil
						and Band.ask(band, turns, mob.target, mob, id, class, blowAt, last, t, chance)
				end
				if not fight then
					return mob.target ~= nil and Turns.ask(turns, mob.target, mob, class, blowAt, t, last)
				end
				-- what a boss does concerns everybody in the arena, so it needs a turn with all of them
				for player in fight.people do
					if Boss.fights(fight, player) and not Turns.free(turns, player, mob, class, blowAt, t, last) then
						return false
					end
				end
				for player in fight.people do
					if Boss.fights(fight, player) then
						Turns.take(turns, player, mob, class, blowAt, t, last)
					end
				end
				return true
			end,
			room = function(x, z, distance)
				local way = Vector3.new(x, 0, z)
				return Walls.dry(feet(mob), way, Walls.room(middle(mob), way, distance, data.radius), mob.up)
			end,
			roll = chance,
			slow = 0,
			pushX = 0,
			pushZ = 0,
		},
		-- so they do not all think in the same frame
		think = now() + math.random() * THINK,
		awake = true,
		path = nil,
		corners = {},
		corner = 1,
		asked = -math.huge,
		busy = false,
		damage = {},
		struck = {},
		told = brain.version,
		toldX = brain.x,
		toldZ = brain.z,
		toldAt = 0,
		sent = Vector3.zero,
		sentAt = -math.huge,
		moving = false,
	}
	mobs[model] = mob
	local row = (data :: any).fight
	if mob.fight and row and row.hands then
		mob.hands = MobHands.create(folder, model, data.health)
	end
	local fight = mob.fight
	if fight and field then
		-- the body stays inside, not only its middle
		brain.bound = field.radius - data.radius
		local marks = {}
		for i = 2, #fight.spec.phases do
			table.insert(marks, tostring(fight.spec.phases[i].from))
		end
		model:SetAttribute("BossMarks", table.concat(marks, ","))
		model:SetAttribute("BossMiddle", Vector3.new(home.X, y, home.Z))
		-- for whoever comes when he has long left his seat
		model:SetAttribute("BossYaw", brain.yaw)
		model:SetAttribute("BossArena", field.radius)
		-- the first bosses have no row in BossFights
		local row = (data :: any).fight
		local closed = row and row.closed
		if closed then
			shut(field, closed, CFrame.new(home.X, y, home.Z) * CFrame.Angles(0, brain.yaw, 0))
		end
		strengthen(mob, 1)
		feed(mob, fight)
	end
	hum.HealthChanged:Connect(function(health)
		if health <= 0 then
			die(mob)
		end
	end)
	model.Parent = folder
	return mob
end

local function night(t: number): boolean
	return DayCycle.nightness(DayCycle.read(t).clock) > 0.5
end

local function putInto(mob: Mob, life: Den.Life, index: number, t: number)
	Den.settle(life, mob.brain, index, t, math.random())
	mob.y = ground(mob.brain.x, mob.brain.z) + (life.rise or 0)
	mob.parked = middle(mob);
	(mob.model.PrimaryPart :: BasePart).CFrame = CFrame.new(mob.parked) * CFrame.Angles(0, mob.brain.yaw, 0)
end

-- one that lives in a home. Whoever comes later finds it busy already
local function resident(field: Field, place: Den.Place, slot: number)
	local t = now()
	local life = Den.join(place, slot, t)
	local mob = spawnMob(field.kind, Vector3.new(life.rest[1], 0, life.rest[2]), field, slot)
	mob.life = life
	for _, player in Players:GetPlayers() do
		local char = player.Character
		if char and ((char:GetPivot().Position - middle(mob)) * FLAT).Magnitude < NEAR then
			return
		end
	end
	local index = Den.choose(place, night(t), math.random())
	if index then
		putInto(mob, life, index, t)
	end
end

-- somebody for every free place of a field
function fill(field: Field)
	for slot = 1, field.count do
		if not field.used[slot] then
			field.used[slot] = true
			if field.place then
				resident(field, field.place, slot)
				continue
			end
			local angle, reach = slot * 2.4, field.radius * 0.8 * math.sqrt((slot - 0.5) / field.count)
			local boss = Mobs[field.kind].boss
			local off = if boss then Vector3.zero else Vector3.new(math.cos(angle) * reach, 0, math.sin(angle) * reach)
			spawnMob(field.kind, field.centre + off, field, slot)
		end
	end
end

local function resize(field: Field, count: number)
	field.count = math.clamp(math.floor(count), 0, 60)
	for _, mob in table.clone(mobs) do
		if mob.field == field and mob.slot > field.count then
			field.used[mob.slot] = nil
			mob.field = nil
			if mob.fight then
				dismiss(mob, die)
			end
			Turns.done(turns, mob)
			remove(mob)
		end
	end
	fill(field)
end

-- the lab only: those of a kind are made anew in their fields, whole and asleep
function MobService.labReset(kind: string)
	if not Features.Lab then
		return
	end
	local emptied: { [Field]: boolean } = {}
	for _, mob in table.clone(mobs) do
		local field = mob.field
		if field and mob.brain.kind == kind then
			field.used[mob.slot] = nil
			mob.field = nil
			if mob.fight then
				dismiss(mob, die)
			end
			Turns.done(turns, mob)
			remove(mob)
			emptied[field] = true
		end
	end
	for field in emptied do
		fill(field)
	end
end

---------------------------------------------------------------- the loop

-- while somebody stands in a boss fight the body mends slowly: BossFight.MEND instead of the engine's Health script
local mending = 0
local function mends(dt: number)
	mending += dt
	if mending < 0.5 then
		return
	end
	local passed = mending
	mending = 0
	for _, player in Players:GetPlayers() do
		local regen = player.Character and player.Character:FindFirstChild("Health")
		if regen and regen:IsA("BaseScript") then
			local fighting = false
			for _, mob in mobs do
				local fight = mob.fight
				if fight and mob.brain.state ~= "dead" and not mob.brain.beaten and Boss.fights(fight, player) then
					fighting = true
					break
				end
			end
			if regen.Enabled == fighting then
				regen.Enabled = not fighting
			end
			local hum = player.Character:FindFirstChildOfClass("Humanoid")
			if fighting and hum and hum.Health > 0 then
				hum.Health = math.min(hum.MaxHealth, hum.Health + hum.MaxHealth * BossFight.MEND * passed)
			end
		end
	end
end

local function step(mob: Mob, prey: { Prey }, all: { Prey }, t: number, dt: number)
	local b = mob.brain
	if b.state == "dead" then
		return
	end
	if t >= mob.think then
		think(mob, prey, all, t, die)
	end
	if not mob.awake then
		return
	end
	mob.sense.corner = nextCorner(mob)
	local x, z, was = b.x, b.z, b.attack
	local events: { Enemy.Event } = {}
	local life = mob.life
	if life and Den.owns(life, b) then
		Den.step(life, b, mob.sense, t, dt, night(t))
	else
		if life and life.slot then
			-- a blow has thrown it out of what it was doing
			Den.quit(life)
		end
		events = Enemy.step(b, mob.sense, t, dt)
	end
	if b.attack ~= was then
		table.clear(mob.struck)
		local begun = b.attack and mob.data.attacks[b.attack]
		mob.law = if begun and (begun :: any).law then BossLaw.new() else nil
	end
	if was and not Enemy.attacking(b) then
		Turns.done(turns, mob)
		if mob.band then
			Band.done(mob.band, mob, t)
		end
		local row, fight = (mob.data :: any).fight, mob.fight
		local target = mob.sense.target
		if row and fight and b.memory and b.state == "chase" then
			local attack = row.attacks[was]
			local far = target and (target.x - b.x) ^ 2 + (target.z - b.z) ^ 2 > (attack.to + 4) ^ 2
			local deed: BossFight.Deed? = mob.deed or (if far then "fled" else nil)
			local next = deed and BossFight.follow(row, b.memory, was, deed, fight.phase, chance)
			if next then
				b.next, b.rest = next, t + 0.25
			end
		end
		mob.deed = nil
	end

	for _, one in prey do
		if b.state ~= "leap" and math.abs(one.at.Y - mob.y) < mob.data.height then
			Enemy.apart(b, one.at.X, one.at.Z, dt)
		end
	end
	if b.state == "chase" and not b.attack then
		for _, other in mobs do
			if math.abs(other.y - mob.y) < mob.data.height then
				Enemy.elbow(b, other.brain, dt)
			end
		end
	end
	Enemy.keepIn(b)
	local own = (mob.data :: any).fight
	if own and own.fixed then
		b.x, b.z = b.homeX, b.homeZ
	end
	local running = b.attack and mob.data.attacks[b.attack]
	local law = running and (running :: any).law
	if law and mob.law and mob.fight then
		for _, one in prey do
			if
				Boss.fights(mob.fight, one.player)
				and BossLaw.seen(mob.law, law, one.player, t - b.start, one.at.X, one.at.Z)
			then
				broke(mob, running :: any, one.at, t)
			end
		end
	end

	local moved = Vector3.new(b.x - x, 0, b.z - z)
	if events[1] and events[1].type == "heal" then
		-- one that did not find the way back is put there, over whatever lies between
		mob.y = ground(b.x, b.z)
	elseif life and life.rise then
		-- on its bed, in the jelly or on the way there through the air
		mob.y = ground(b.x, b.z) + life.rise
	elseif moved.Magnitude > 1e-4 then
		local old = Vector3.new(x, mob.y + mob.data.stand, z)
		local free = Walls.step(old, moved, mob.data.radius * 0.7)
		local spot = old + free
		local under, depth = Walls.ground(Vector3.new(spot.X, mob.y, spot.Z))
		local floor = under or ground(spot.X, spot.Z)
		-- one that stands in water already, however it got there, may walk out
		local drowns = depth > Walls.SHALLOW and select(2, Walls.ground(Vector3.new(x, mob.y, z))) <= Walls.SHALLOW
		if drowns or (free.Magnitude > 1e-4 and Walls.edge(Vector3.new(x, mob.y, z), (free * FLAT).Unit, mob.up)) then
			-- a drop, a wall or the shore: it stays where it is
			b.x, b.z = x, z
			local target = mob.sense.target
			if b.state == "chase" and target then
				-- one that only circles is not on its way to him
				local corner = mob.sense.corner or target
				local way = Vector3.new(corner.x - x, 0, corner.z - z)
				mob.refused = mob.refused or (way.Magnitude > 0.1 and moved.Unit:Dot(way.Unit) > 0.5)
			end
		else
			b.x, b.z = spot.X, spot.Z
			if floor - mob.y > -Footing.DOWN * 2 then
				-- over a gap between two planks it stays up
				mob.y += (floor - mob.y) * math.min(1, dt * 14)
			end
		end
	end

	local attack = b.attack and mob.data.attacks[b.attack]
	local hands = mob.hands
	if hands and mob.fight then
		local after: Vector3? = nil
		for _, one in prey do
			if Boss.fights(mob.fight, one.player) and (not after or one.player == mob.target) then
				after = one.at
			end
		end
		MobHands.step(hands, {
			brain = b,
			data = mob.data,
			arena = mob.fight.arena,
			floor = mob.y,
			target = after,
			t = t,
			send = function(kind: string, ...)
				tell(mobHazard, mob, kind, ...)
			end,
		})
	end
	for _, event in events do
		if event.type == "heal" then
			if mob.fight then
				settle(mob, mob.fight)
			end
			mob.hum.Health = mob.hum.MaxHealth
			table.clear(mob.damage)
		elseif attack then
			if mob.band and (event.type == "hit" or event.type == "shoot") then
				Band.blow(mob.band, b.attack :: string, t)
			end
			if event.type == "hit" then
				strike(mob, attack, prey, event)
			elseif event.type == "sweep" then
				sweep(mob, attack, prey)
			elseif event.type == "shoot" then
				shoot(mob, attack, prey, t, event.index)
			elseif event.type == "plant" then
				plant(mob, attack, event.index, prey)
			elseif event.type == "wave" then
				ripple(mob, attack, event)
			elseif event.type == "call" then
				summon(mob, attack)
			end
		end
	end

	-- the replicated root only follows now and then, for players who arrive and for streaming
	local at = middle(mob)
	if (at - mob.parked).Magnitude > 12 then
		mob.parked = at;
		(mob.model.PrimaryPart :: BasePart).CFrame = CFrame.new(at) * CFrame.Angles(0, b.yaw, 0)
	end
end

-- further out than any map
local WORLD = 1e6

-- the players enemies can go for, and everybody who watches, the fallen included
local function people(): ({ Prey }, { Prey })
	local out: { Prey }, all: { Prey } = {}, {}
	for _, player in Players:GetPlayers() do
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		-- a changed client can put its body at a place that is no number, which would spread to whatever comes near
		if root and root:IsA("BasePart") and hum and root.Position.Magnitude < WORLD then
			local one = { player = player, hum = hum, at = root.Position }
			table.insert(all, one)
			if hum.Health > 0 then
				table.insert(out, one)
			end
		end
	end
	return out, all
end

---------------------------------------------------------------- for the other services

export type Foe = StatusService.Foe

-- every enemy that can be hit, where it stands now
-- from: who strikes. Bosses are then where his blow would meet them
function MobService.foes(from: Vector3?): { Foe }
	local out = {}
	for model, mob in mobs do
		if mob.brain.state ~= "dead" and mob.hum.Health > 0 then
			local at = middle(mob)
			if from and mob.data.boss then
				local b = mob.brain
				local x, y, z =
					Boss.surface(from.X - b.x, from.Y - mob.y, from.Z - b.z, mob.data.radius, mob.data.height)
				at = Vector3.new(b.x + x, mob.y + y, b.z + z)
			end
			table.insert(out, { model = model, hum = mob.hum, at = at })
			if mob.hands then
				MobHands.foes(mob.hands, from, now(), out)
			end
		end
	end
	return out
end

-- the root of an enemy lags behind on the server, this is where it really is. Nothing for anything else
function MobService.position(model: Model): Vector3?
	local hand = MobHands.of[model]
	if hand then
		return (model.PrimaryPart :: BasePart).Position
	end
	local mob = mobs[model]
	return mob and middle(mob)
end

-- pulls an enemy towards a point, or away from it when pull is less than zero, and stuns it
function MobService.shove(model: Model, from: Vector3, pull: number, stun: number)
	local mob = mobs[model]
	-- dummies are nailed down
	if not mob then
		return
	end
	if pull ~= 0 then
		Enemy.pull(mob.brain, from.X, from.Z, pull)
	end
	Enemy.stun(mob.brain, stun, now())
	spread(mob)
end

-- does nothing this player does count now? It runs home or roars, belongs to somebody's finisher, or he strikes a boss
-- from outside of its arena, or another one out of the water. blow: he strikes now, which he may not from where it cannot answer. A burn he lit earlier
-- goes on wherever he runs
local function shrugs(mob: Mob, player: Player, blow: boolean): boolean
	local b, fight = mob.brain, mob.fight
	if
		(mob.owner and mob.owner ~= player)
		or Enemy.immune(b)
		or (b.beaten and b.holder ~= player)
		or (b.holder ~= nil and b.holder ~= player and mob.hum.Health <= 1)
	then
		return true
	end
	if not fight and not blow then
		return false
	end
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return true
	end
	local at = root.Position
	if fight then
		local far = math.sqrt((at.X - b.homeX) ^ 2 + (at.Z - b.homeZ) ^ 2)
		return not Boss.within(fight, far, at.Y - mob.y)
	end
	-- the water and the edges are looked at last, a place that is no number is out by then
	if Enemy.unfair(b, at.X, at.Y - mob.y, at.Z) or Enemy.unfair(b, at.X, at.Y - mob.y, at.Z, Walls.wet(at)) then
		return true
	end
	return Enemy.severed(b, now()) and severed(mob, { player = player, hum = mob.hum, at = at })
end

-- the shot of aim mode, see Enemy.pierce. Returns true when it brought the enemy to its knee
function MobService.pierce(model: Model): boolean
	local mob = mobs[model]
	return mob ~= nil and mob.hum.Health > 0 and Enemy.pierce(mob.brain, now())
end

-- for a burn that goes on; a blow asks deflect
function MobService.deflects(model: Model, player: Player): boolean
	local mob = mobs[model]
	return mob ~= nil and shrugs(mob, player, false)
end

-- true when the blow does nothing, and everybody close by sees and hears that it glanced off
-- react: what the blow would do to a body. A light one can be thrown back by somebody behind his blade
function MobService.deflect(model: Model, player: Player, from: Vector3, react: string?): boolean
	-- a blow on a hand is a blow on its boss, the flood too
	local hand = MobHands.of[model]
	local mob = mobs[if hand then hand.state.boss else model]
	if mob and not shrugs(mob, player, true) and Enemy.parries(mob.brain, react, from.X, from.Z, now()) then
		spread(mob)
		tell(deflected, mob, model, from, player.UserId)
		return true
	end
	if not mob then
		return false
	end
	if not shrugs(mob, player, true) then
		-- swing after swing on a boss is turned aside (Enemy.wards). Skills and burns come without react
		local character = PlayerData.get(player)
		local rhythm = if react
				and character
				and character.weapon.id ~= ""
			then Combat.rhythm(
				Loadout.combo(character.race, character.weapon.id),
				StatusService.get(player.Character, "haste")
			)
			else nil
		if react and Enemy.wards(mob.brain, player, from.X, from.Z, now(), rhythm) then
			mob.brain.hurt = true
			spread(mob)
			tell(deflected, mob, model, from, player.UserId)
			return true
		end
		return false
	end
	if mob.brain.state ~= "dead" then
		tell(deflected, mob, model, from, player.UserId)
	end
	return true
end

-- one that lands on the bell and on a hand in the same moment counts once
local BOTH_AT_ONCE, BELL_HIGH = 0.06, 0.5

-- a blow on a hand: it counts in full on the boss and fills the bar of that hand
function handHit(state: MobHands.State, side: any, player: Player, damage: number): boolean
	local boss = mobs[state.boss]
	local t = now()
	if not boss or boss.hum.Health <= 0 or t - (state.struck[player] or -1) < BOTH_AT_ONCE then
		return false
	end
	local before = boss.hum.Health
	-- no place it came from: a hand throws nobody back and the bell does not stagger from it
	if not MobService.hit(state.boss, player, damage) then
		return false
	end
	state.struck[player] = t
	-- a slack hand lies and takes blows, but only three perfect guards bring the bell down
	MobHands.hit(state, side, (before - boss.hum.Health) / boss.hum.MaxHealth, t)
	return true
end

-- no health left: it kneels and waits for somebody's E. After Enemy.BEATEN it falls by itself, so no fight can hang and
-- nobody loses what it leaves
local function beat(mob: Mob)
	if mob.brain.beaten then
		return
	end
	Enemy.beat(mob.brain, now())
	Turns.done(turns, mob)
	dismiss(mob, die)
	local function fall(late: number)
		if mobs[mob.model] ~= mob or mob.brain.state == "dead" then
			return
		end
		-- a finisher that is under way ends it itself
		if mob.brain.holder ~= nil and late < 8 then
			task.delay(1, fall, late + 1)
			return
		end
		mob.hum:TakeDamage(mob.hum.Health)
		die(mob)
	end
	task.delay(Enemy.BEATEN, fall, 0)
	spread(mob)
end

-- blow: what the hit does to a body (light, heavy, launch, slam) and where it came from; a burn has none. False when it
-- did nothing
function MobService.hit(
	model: Model,
	player: Player,
	damage: number,
	react: string?,
	from: Vector3?,
	last: boolean?
): boolean
	local hum = model:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 then
		return false
	end
	local hand = MobHands.of[model]
	if hand then
		return handHit(hand.state, hand.side, player, damage)
	end
	local mob = mobs[model]
	if mob then
		if shrugs(mob, player, from ~= nil) then
			if from then
				MobService.deflect(model, player, from)
			end
			return false
		end
		local b = mob.brain
		if b.holder ~= nil and b.holder ~= player then
			-- held for somebody's finisher: nobody else takes the kill
			damage = math.min(damage, hum.Health - 1)
		end
		local hands = mob.hands
		-- the bell hangs high and takes little: the hands are what to strike, until it lies
		if hands and from then
			local t = now()
			if t - (hands.struck[player] or -1) < BOTH_AT_ONCE then
				return false
			end
			hands.struck[player] = t
			if b.state ~= "kneel" and b.state ~= "pinned" then
				damage *= BELL_HIGH
			end
		end
		-- the finisher goes through the threshold of a phase, which begins once he is up (Enemy.mayChange)
		if mob.fight and b.holder ~= player then
			damage = Boss.most(mob.fight, hum.Health, hum.MaxHealth, damage)
		end
		-- the last of a boss's health leaves it on its knee, only a finisher kills at once
		if b.data.boss and b.holder ~= player and damage >= hum.Health then
			damage = hum.Health - 1
			beat(mob)
		end
		mob.damage[player.UserId] = (mob.damage[player.UserId] or 0) + math.min(damage, hum.Health)
		if b.data.boss and mob.damage[player.UserId] >= hum.MaxHealth * Enemy.PART then
			model:SetAttribute("Part" .. player.UserId, true)
		end
		b.hurt = true
		swung(mob.lord or mob, player)
		if from then
			if damage >= hum.Health then
				b.push = Enemy.facing(b.x - from.X, b.z - from.Z)
			else
				Enemy.hit(b, react, from.X, from.Z, now(), damage / hum.MaxHealth, last)
			end
		end
	end
	-- never below nothing, or bars and numbers see it for a moment
	hum:TakeDamage(math.clamp(damage, 0, hum.Health))
	if mob then
		spread(mob)
	end
	return damage > 0
end

function MobService.canFinish(model: Model, player: Player): boolean
	local mob = mobs[model]
	return mob ~= nil
		and (mob.owner == nil or mob.owner == player)
		and Enemy.canFinish(mob.brain, player, now(), (mob.damage[player.UserId] or 0) / mob.hum.MaxHealth)
end

-- holds an enemy for this player's finisher: it cannot act and only he can kill it. False when somebody was faster
function MobService.reserve(model: Model, player: Player, seconds: number): boolean
	local mob = mobs[model]
	if
		not mob
		or (mob.owner and mob.owner ~= player)
		or not Enemy.reserve(mob.brain, player, math.clamp(seconds, 0.1, 6), now())
	then
		return false
	end
	Turns.done(turns, mob)
	spread(mob)
	return true
end

function MobService.release(model: Model, player: Player)
	local mob = mobs[model]
	if mob and Enemy.release(mob.brain, player, now()) then
		spread(mob)
	end
end

-- one that is only this player's, in a body of its own numbers (same attacks, so clients draw it as ever)
function MobService.duel(player: Player, kind: string, at: Vector3, data: Mobs.Mob): Model
	local mob = spawnMob(kind, Vector3.new(at.X, at.Y, at.Z), nil, 0)
	if mob.band then
		Band.leave(bands, mob.band, mob, now(), false)
		mob.band = nil
	end
	mob.owner, mob.data, mob.brain.data = player, data, data
	mob.brain.hurt = true
	mob.y = Walls.floor(at) or at.Y
	mob.brain.yaw = Enemy.facing(0, 1)
	mob.parked = middle(mob);
	(mob.model.PrimaryPart :: BasePart).CFrame = CFrame.new(mob.parked) * CFrame.Angles(0, mob.brain.yaw, 0)
	mob.hum.MaxHealth, mob.hum.Health = data.health, data.health
	mob.model:SetAttribute("Owner", player.UserId)
	return mob.model
end

-- a short act for one of those: it turns toward a place and either stumbles away from it or stands and looks
function MobService.act(model: Model, toward: Vector3, seconds: number, thrown: number?)
	local mob = mobs[model]
	if not mob then
		return
	end
	local b = mob.brain
	local x, z = toward.X - b.x, toward.Z - b.z
	if thrown then
		b.yaw = Enemy.facing(-x, -z)
		Enemy.stun(b, seconds, now())
		Enemy.pull(b, toward.X, toward.Z, -thrown)
	else
		b.yaw = Enemy.facing(x, z)
		Enemy.roar(b, seconds, now(), "wake")
	end
	b.version += 1
	spread(mob)
end

function MobService.remove(model: Model)
	local mob = mobs[model]
	if mob then
		Turns.done(turns, mob)
		remove(mob)
	end
end

-- the lab only: brings an enemy to its knee with a fifth of its health left, or less (share)
function MobService.labKneel(model: Model, seconds: number, share: number?): boolean
	local mob = mobs[model]
	if not Features.Lab or not mob or mob.hum.Health <= 0 then
		return false
	end
	local t = now()
	mob.model:SetAttribute("FinishAnyone", true)
	if not Enemy.kneel(mob.brain, math.max(seconds, 8), t) then
		return false
	end
	local fight = mob.fight
	if fight then
		Boss.last(fight, t)
		phase(mob, fight)
		mob.brain.next = nil
	end
	mob.brain.hurt = true
	mob.hum.Health = mob.hum.MaxHealth * math.clamp(share or Enemy.FINISH, 0.01, Enemy.FINISH)
	Turns.done(turns, mob)
	spread(mob)
	return true
end

-- the lab only: shows one thing a kind does at home (Data/HomeLife) in the middle of its field, with as many as it takes.
-- Returns where they are. It goes on until the next one is asked for; without act they live on as they like
function MobService.labHome(kind: string, act: string?, deaf: boolean): { CFrame }
	local out = {}
	local middleOf: Den.Place? = nil
	if not Features.Lab then
		return out
	end
	local free: { Mob } = {}
	for _, mob in mobs do
		if mob.brain.kind == kind and mob.field and Den.calm(mob.brain.state) then
			table.insert(free, mob)
			local life = mob.life
			if life then
				life.held, life.deaf = false, false
				mob.brain.till = math.min(mob.brain.till, now())
			end
		end
	end
	table.sort(free, function(a: Mob, b: Mob): boolean
		return a.slot < b.slot
	end)
	local place = Den.place(kind, 0, 0)
	if not place or not act then
		return out
	end
	local t = now()
	for index, slot in place.home.slots do
		local mob = free[#out + 1]
		if slot.act ~= act or not mob or (middleOf and act ~= "play") then
			continue
		end
		local field = mob.field :: Field
		if not middleOf then
			place.x, place.z = field.centre.X - slot.x, field.centre.Z - slot.z
			middleOf = place
		end
		if mob.life then
			Den.quit(mob.life)
		end
		local life = Den.join(place, #out + 1, t)
		mob.life = life
		putInto(mob, life, index, t)
		-- it settles again wherever it stood before when somebody chases it off
		mob.brain.homeX, mob.brain.homeZ = life.rest[1], life.rest[2]
		life.held, life.deaf = true, deaf
		spread(mob)
		table.insert(out, CFrame.new(feet(mob)) * CFrame.Angles(0, mob.brain.yaw, 0))
	end
	return out
end

local function letGo(player: Player)
	for _, mob in mobs do
		Enemy.abandon(mob.brain, player, now())
	end
end

local function open(kind: string, centre: Vector3, radius: number, count: number, place: Den.Place?): Field
	local field: Field = { kind = kind, centre = centre, radius = radius, count = count, used = {}, place = place }
	fill(field)
	return field
end

-- waits until nobody fights those of a field that are about to leave it: one that vanishes in a fight pays nothing
local PATIENCE = 60
local function untilCalm(field: Field, count: number)
	local til = os.clock() + PATIENCE
	local function fought(): boolean
		for _, mob in mobs do
			if mob.field == field and mob.slot > count and (mob.target ~= nil or next(mob.damage) ~= nil) then
				return true
			end
		end
		return false
	end
	while fought() and os.clock() < til do
		task.wait(0.5)
	end
end

-- the home of a kind, as soon as it stands (Map/ArenaBuild). Those who live there come out of its fields, the nearest
-- ones first, so there are as many as before
local function settleHome(kind: string, fields: { Field })
	-- a kind that took another's place moves into its home
	local home = NewMobs.replaces[kind] or kind
	local at = ArenaData.middles[home]
	local place = at and Den.place(kind, at[1], at[3])
	if not place then
		return
	end
	local homes = workspace:WaitForChild("MobHomes", 60)
	if not homes or not homes:WaitForChild(home, 120) then
		return
	end
	local middleAt = Vector3.new(at[1], 0, at[3])
	local near = table.clone(fields)
	table.sort(near, function(a, b)
		return ((a.centre - middleAt) * FLAT).Magnitude < ((b.centre - middleAt) * FLAT).Magnitude
	end)
	local count = #place.home.rest
	local left = count
	for _, field in near do
		local take = math.min(left, field.count)
		if take > 0 then
			untilCalm(field, field.count - take)
			resize(field, field.count - take)
			left -= take
		end
	end
	fill({ kind = kind, centre = middleAt, radius = 0, count = count, used = {}, place = place })
end

-- a marker of the lab: half its width is the field, its attribute Count how many, which may change at any time
local function follow(mark: Instance): Field?
	if not mark:IsA("BasePart") or not Mobs[mark.Name] then
		return nil
	end
	local function wanted(): number
		return (mark:GetAttribute("Count") :: number?) or COUNT[mark.Name] or 4
	end
	-- a marker of a camp: its men live in it (Data/HomeLife)
	local at = mark.Position
	local place = if mark:GetAttribute("Home") then Den.place(mark.Name, at.X, at.Z) else nil
	local field = open(mark.Name, at, mark.Size.X / 2, wanted(), place)
	mark:GetAttributeChangedSignal("Count"):Connect(function()
		resize(field, wanted())
	end)
	return field
end

function MobService.start(): Folder
	GearService.start()
	collectOrb.OnServerEvent:Connect(collect)
	if Features.Lab then
		MobWear.start()
	end
	Players.PlayerRemoving:Connect(function(player)
		drops[player], known[player], books[player], staggers[player], turns[player] = nil, nil, nil, nil, nil
		letGo(player)
		for _, mob in mobs do
			if mob.fight then
				Boss.leave(mob.fight, player)
			end
		end
	end)
	local function watch(player: Player)
		local function came(char: Model)
			local hum = char:WaitForChild("Humanoid", 10)
			if hum and hum:IsA("Humanoid") then
				hum.Died:Once(function()
					letGo(player)
				end)
			end
		end
		player.CharacterAdded:Connect(came)
		if player.Character then
			task.spawn(came, player.Character)
		end
	end
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		watch(player)
	end

	folder = Instance.new("Folder")
	folder.Name = "Mobs"
	folder.Parent = workspace
	local marks = workspace:FindFirstChild("MobSpots")
	local fields: { [string]: { Field } } = {}
	if marks then
		marks.ChildAdded:Connect(follow)
		for _, mark in marks:GetChildren() do
			local field = follow(mark)
			if field then
				fields[field.kind] = fields[field.kind] or {}
				table.insert(fields[field.kind], field)
			end
		end
	else
		for kind, field in Map.hunts do
			local area = Map.areas[field]
			if area then
				fields[kind] = { open(kind, Vector3.new(area.x, 0, area.z), area.r, COUNT[kind] or 0) }
			end
		end
	end
	if Features.Arenas then
		for kind, own in fields do
			if Arenas.homes[NewMobs.replaces[kind] or kind] then
				task.spawn(settleHome, kind, own)
			end
		end
	end

	local sending = 0
	RunService.Heartbeat:Connect(function(dt)
		-- after a hitch nobody jumps
		dt = math.min(dt, 0.1)
		local t = now()
		local prey, watching = people()
		-- some may come and go meanwhile
		for _, mob in table.clone(mobs) do
			step(mob, prey, watching, t, dt)
			spread(mob)
		end
		mends(dt)
		fly(prey, t, dt)
		Hazards.step(prey, t, function(mob, victim, from, damage, blow, answers)
			wound(mob, victim, from, damage, blow, true, nil, nil, answers)
		end)
		sending += dt
		if sending >= SEND then
			sending = 0
			for _, mob in mobs do
				-- one that stands still is only mentioned now and then, in case a packet was lost
				local at = middle(mob) + Vector3.new(0, mob.brain.yaw, 0)
				local moving = mob.brain.speed > 0
				if (at - mob.sent).Magnitude > 0.05 or moving ~= mob.moving or t - mob.sentAt > 0.7 then
					mob.sent, mob.sentAt, mob.moving = at, t, moving
				end
				if mob.fight and mob.brain.state ~= "dead" then
					feed(mob, mob.fight)
				end
			end
			sendPlaces(watching, t)
		end
	end)
	return folder
end

return MobService
