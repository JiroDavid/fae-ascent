--!strict
-- the enemies: one loop thinks for all of them (Rules/Enemy), walks them round walls, lets their blows land and tells
-- the players close by. The bodies are drawn on every client by MobView. How it fits together: docs/combat/ENEMIES.md
local PathfindingService = game:GetService("PathfindingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Items = require(ReplicatedStorage.Shared.Data.Items)
local Mobs = require(ReplicatedStorage.Shared.Data.Mobs)
local Map = require(ReplicatedStorage.Shared.Data.MapLayout)
local Combat = require(ReplicatedStorage.Shared.Rules.Combat)
local Enemy = require(ReplicatedStorage.Shared.Rules.Enemy)
local Hurt = require(ReplicatedStorage.Shared.Rules.Hurt)
local Limits = require(ReplicatedStorage.Shared.Rules.Limits)
local MobWire = require(ReplicatedStorage.Shared.Rules.MobWire)
local Orbs = require(ReplicatedStorage.Shared.Rules.Orbs)
local Reward = require(ReplicatedStorage.Shared.Rules.Reward)
local SkillTree = require(ReplicatedStorage.Shared.Rules.SkillTree)
local Status = require(ReplicatedStorage.Shared.Rules.Status)
local Turns = require(ReplicatedStorage.Shared.Rules.Turns)
local Net = require(ReplicatedStorage.Shared.Net)
local PlayerData = require(script.Parent.PlayerDataService)
local CharacterService = require(script.Parent.CharacterService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local StatusService = require(script.Parent.StatusService)
local PlayerGuard = require(script.Parent.PlayerGuard)
local Walls = require(script.Parent.Walls)
local ground = require(script.Parent.Ground)

-- how many of each live in their field (MapLayout.hunts). The rest wait for their models; a place with its own marker
-- parts (the lab) has only what its markers ask for: workspace.MobSpots.<kind>, attribute Count
local COUNT: { [string]: number } = { slime = 12, oni = 4 }

-- how much softer blows land while a guard from a skill is up
local GUARD = 0.4
-- what gets through a raised shield, how fresh it has to be to parry, and how long a parried enemy is dazed
local BLOCKED, PERFECT, PARRY = 0.2, 0.3, 1.5
-- half the width of a player
local BODY = 1
-- players this close hear of an enemy, a little further away they are forgotten again
local NEAR, FAR = 170, 190
-- nobody this close: it does not need to think
local ASLEEP = 230
local THINK, SEND = 0.15, 0.1
-- a dead body stays this long, the client lets it fall and fade
local REMAINS = 1.7
local FLAT = Vector3.new(1, 0, 1)

type Mob = {
	brain: Enemy.Brain,
	data: Mobs.Mob,
	model: Model,
	hum: Humanoid,
	-- height of the ground it stands on
	y: number,
	-- where its replicated root was left
	parked: Vector3,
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
	told: number,
	sent: Vector3,
	sentAt: number,
	moving: boolean,
}
type Prey = { player: Player, hum: Humanoid, at: Vector3 }
type Shot = {
	mob: Mob,
	at: Vector3,
	velocity: Vector3,
	til: number,
	radius: number,
	damage: number,
	blow: string,
}

local MobService = {}
local folder: Folder
local mobs: { [Model]: Mob } = {}
local shots: { Shot } = {}
local turns: Turns.Book = {}
local staggers: { [Player]: Hurt.State } = {}
local known: { [Player]: { [number]: boolean } } = {}
local books: { [Player]: Limits.Book } = {}
local nextId = 0
local pathing = 0

local xpFx = Net.event("XpFx")
local blocked = Net.event("Blocked")
local collectOrb = Net.event("CollectOrb")
local mobState = Net.event("MobState")
local mobShot = Net.event("MobShot")
local hurtFx = Net.event("Hurt")
local mobMove = Instance.new("UnreliableRemoteEvent")
mobMove.Name = "MobMove"
mobMove.Parent = mobState.Parent

local function now(): number
	return workspace:GetServerTimeNow()
end

local function middle(mob: Mob): Vector3
	return Vector3.new(mob.brain.x, mob.y + mob.data.stand, mob.brain.z)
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

local function reward(mob: Mob)
	local kind, at = mob.brain.kind, middle(mob)
	for _, userId in Combat.credit(mob.damage) do
		local player = Players:GetPlayerByUserId(userId)
		local character = player and PlayerData.get(player)
		if player and character then
			local coins = character.coins
			local levels = Reward.kill(character, kind)
			SkillTree.fell(character.skills, kind)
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
	local at = Vector3.new(if travels then b.fromX else b.x, mob.y, if travels then b.fromZ else b.z)
	mobState:FireClient(player, b.id, b.state, b.start, at, b.yaw, b.push, b.attack, b.reach, b.react, b.side, travels)
end

local function spread(mob: Mob)
	if mob.told == mob.brain.version then
		return
	end
	mob.told = mob.brain.version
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

-- a shield only covers the front; raised at the last moment it throws the blow back
local function raised(player: Player, root: BasePart, from: Vector3): string?
	local since = player:GetAttribute("BlockSince") :: number?
	local character = PlayerData.get(player)
	local weapon = character and Items[character.weapon.id]
	if not since or not weapon or weapon.weaponType ~= "sword_shield" then
		return nil
	end
	local line = (from - root.Position) * FLAT
	if line.Magnitude > 0.1 and line.Unit:Dot(root.CFrame.LookVector) < 0.2 then
		return nil
	end
	return if now() - since < PERFECT then "perfect" else "blocked"
end

-- one blow on one player. thrown: it came through the air, so a perfect block does not reach the one who sent it
local function wound(mob: Mob, victim: Prey, from: Vector3, damage: number, blow: string, thrown: boolean?)
	local player, body = victim.player, victim.hum.Parent
	local root = body and body:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root or victim.hum.Health <= 0 or PlayerGuard.protected(player, now()) then
		return
	end
	local character = PlayerData.get(player)
	local guard = if character then SkillTree.bonus(character.skills, "damageTaken") else 0
	local shield = player:GetAttribute("GuardUntil") :: number?
	if shield and shield > now() then
		guard -= GUARD
	end
	local stopped = raised(player, root, from)
	if stopped then
		blocked:FireClient(player, from, stopped == "perfect")
	end
	if stopped == "perfect" then
		if not thrown then
			Enemy.daze(mob.brain, PARRY, now())
			Enemy.pull(mob.brain, victim.at.X, victim.at.Z, -6)
		end
		return
	end
	local armor = StatusService.get(body, "armor")
	local weak = StatusService.get(mob.model, "weaken")
	local incoming = Status.incoming(damage, armor, weak, guard) * (if stopped then BLOCKED else 1)
	local rest = StatusService.absorb(body, incoming)
	if rest > 0 then
		victim.hum:TakeDamage(rest)
	end
	if not stopped then
		local state = staggers[player] or Hurt.new()
		staggers[player] = state
		hurtFx:FireClient(player, from, rest, blow, Hurt.take(state, blow, now()))
	end
end

local function reaches(mob: Mob, victim: Prey): boolean
	local at = middle(mob)
	return math.abs(victim.at.Y - at.Y) < mob.data.height / 2 + 4 and Walls.clear(at, victim.at)
end

local function strike(mob: Mob, attack: Mobs.Attack, prey: { Prey })
	local b = mob.brain
	for _, victim in prey do
		local dx, dz = victim.at.X - b.x, victim.at.Z - b.z
		if Enemy.inShape(attack.shape, b.yaw, dx, dz, BODY) and reaches(mob, victim) then
			wound(mob, victim, middle(mob), mob.data.damage * attack.damage, attack.blow)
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
			wound(mob, victim, middle(mob), mob.data.damage * attack.damage, attack.blow)
		end
	end
end

local function shoot(mob: Mob, attack: Mobs.Attack, prey: { Prey }, t: number)
	local shot = attack.shot :: any
	local fx, fz = Enemy.look(mob.brain.yaw)
	local look = Vector3.new(fx, 0, fz)
	local from = middle(mob) + Vector3.new(0, mob.data.height * 0.3, 0) + look * mob.data.radius
	local way = look
	for _, one in prey do
		if one.player == mob.target then
			-- it aims where it looks, only the height follows the target, so stepping aside works
			local far = math.max(((one.at - from) * FLAT).Magnitude, 1)
			way = (look * far + Vector3.new(0, math.clamp(one.at.Y - from.Y, -far, far), 0)).Unit
		end
	end
	local velocity = way * shot.speed
	table.insert(shots, {
		mob = mob,
		at = from,
		velocity = velocity,
		til = t + shot.life,
		radius = shot.radius,
		damage = mob.data.damage * attack.damage,
		blow = attack.blow,
	})
	for player, ids in known do
		if ids[mob.brain.id] then
			mobShot:FireClient(player, mob.brain.id, mob.brain.kind, mob.brain.attack, from, velocity, t)
		end
	end
end

local function fly(prey: { Prey }, t: number, dt: number)
	for i = #shots, 1, -1 do
		local shot = shots[i]
		local to = shot.at + shot.velocity * dt
		local wall = Walls.hit(shot.at, to)
		if wall then
			to = wall.Position
		end
		local over = wall ~= nil or t > shot.til
		for _, one in prey do
			local a, b, p = shot.at, to, one.at
			if Enemy.passes({ a.X, a.Y, a.Z }, { b.X, b.Y, b.Z }, { p.X, p.Y, p.Z }, shot.radius + BODY + 0.6) then
				wound(shot.mob, one, shot.at - shot.velocity.Unit * 4, shot.damage, shot.blow, true)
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

-- what it knows of the world, a few times a second
local function think(mob: Mob, prey: { Prey }, t: number)
	local b, data = mob.brain, mob.data
	local at = middle(mob)
	local home = Vector3.new(b.homeX, at.Y, b.homeZ)
	local hunting = b.hurt or b.state ~= "idle"
	local best: Prey?, closest, nearest = nil, math.huge, math.huge
	for _, one in prey do
		local far = ((one.at - at) * FLAT).Magnitude
		nearest = math.min(nearest, far)
		if
			far > (if hunting then data.keep else data.sight)
			or math.abs(one.at.Y - at.Y) > 30
			or ((one.at - home) * FLAT).Magnitude > data.leash + 6
		then
			continue
		end
		-- it does not change its mind for a few studs
		local felt = if one.player == mob.target then far - 6 else far
		if felt < closest and (hunting or Walls.clear(at, one.at)) then
			best, closest = one, felt
		end
	end
	mob.awake = nearest < ASLEEP or b.state ~= "idle"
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

	local goal = if b.state == "leash" then home elseif best and b.state == "chase" then best.at else nil
	if goal then
		local line = (goal - at) * FLAT
		local far = line.Magnitude
		if far < 2 or Walls.room(at, line.Unit, far, data.radius) >= far - data.radius - 1.5 then
			mob.corners = {}
		else
			findPath(mob, goal)
		end
	else
		mob.corners = {}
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

local spawnMob: (kind: string, home: Vector3) -> ()

local function die(mob: Mob, home: Vector3)
	if mob.brain.state == "dead" then
		return
	end
	Enemy.die(mob.brain, now())
	Turns.done(turns, mob)
	reward(mob)
	spread(mob)
	task.delay(REMAINS, function()
		mobs[mob.model] = nil
		for _, ids in known do
			ids[mob.brain.id] = nil
		end
		mob.model:Destroy()
	end)
	task.delay(math.max(mob.data.respawn, REMAINS), spawnMob, mob.brain.kind, home)
end

function spawnMob(kind: string, home: Vector3)
	local data = Mobs[kind]
	nextId = nextId % 65535 + 1
	local brain = Enemy.new(kind, nextId, home.X, home.Z, now())
	brain.yaw = math.random() * 2 * math.pi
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

	local mob: Mob
	mob = {
		brain = brain,
		data = data,
		model = model,
		hum = hum,
		y = y,
		parked = root.Position,
		target = nil,
		sense = {
			target = nil,
			corner = nil,
			ask = function(blowAt, attack)
				return mob.target ~= nil and Turns.ask(turns, mob.target, mob, Turns.class(attack), blowAt, now())
			end,
			room = function(x, z, distance)
				return Walls.room(middle(mob), Vector3.new(x, 0, z), distance, data.radius)
			end,
			roll = math.random,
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
		sent = Vector3.zero,
		sentAt = -math.huge,
		moving = false,
	}
	mobs[model] = mob
	hum.HealthChanged:Connect(function(health)
		if health <= 0 then
			die(mob, home)
		end
	end)
	model.Parent = folder
end

---------------------------------------------------------------- the loop

local function step(mob: Mob, prey: { Prey }, t: number, dt: number)
	local b = mob.brain
	if b.state == "dead" then
		return
	end
	if t >= mob.think then
		think(mob, prey, t)
	end
	if not mob.awake then
		return
	end
	mob.sense.corner = nextCorner(mob)
	local x, z, was = b.x, b.z, b.attack
	local events = Enemy.step(b, mob.sense, t, dt)
	if b.attack ~= was then
		table.clear(mob.struck)
	end
	if was and not Enemy.attacking(b) then
		Turns.done(turns, mob)
	end

	local moved = Vector3.new(b.x - x, 0, b.z - z)
	if moved.Magnitude > 1e-4 then
		local old = Vector3.new(x, mob.y + mob.data.stand, z)
		local free = Walls.step(old, moved, mob.data.radius * 0.7)
		local spot = old + free
		local floor = Walls.floor(Vector3.new(spot.X, mob.y, spot.Z)) or ground(spot.X, spot.Z)
		if math.abs(floor - mob.y) > 5 then
			-- a drop or a ledge: it stays where it is
			b.x, b.z = x, z
		else
			b.x, b.z = spot.X, spot.Z
			mob.y += (floor - mob.y) * math.min(1, dt * 14)
		end
	end

	local attack = b.attack and mob.data.attacks[b.attack]
	for _, event in events do
		if event.type == "heal" then
			mob.hum.Health = mob.hum.MaxHealth
			table.clear(mob.damage)
		elseif attack then
			if event.type == "hit" then
				strike(mob, attack, prey)
			elseif event.type == "sweep" then
				sweep(mob, attack, prey)
			elseif event.type == "shoot" then
				shoot(mob, attack, prey, t)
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

-- the players enemies can go for, and everybody who watches, the fallen included
local function people(): ({ Prey }, { Prey })
	local out: { Prey }, all: { Prey } = {}, {}
	for _, player in Players:GetPlayers() do
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		if root and root:IsA("BasePart") and hum then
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
function MobService.foes(): { Foe }
	local out = {}
	for model, mob in mobs do
		if mob.brain.state ~= "dead" and mob.hum.Health > 0 then
			table.insert(out, { model = model, hum = mob.hum, at = middle(mob) })
		end
	end
	return out
end

-- the root of an enemy lags behind on the server, this is where it really is. Nothing for anything else
function MobService.position(model: Model): Vector3?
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

-- blow: what the hit does to a body (light, heavy, launch, slam) and where it came from; a burn has none
function MobService.hit(model: Model, player: Player, damage: number, react: string?, from: Vector3?)
	local hum = model:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 then
		return
	end
	local mob = mobs[model]
	if mob then
		local b = mob.brain
		if b.holder ~= nil and b.holder ~= player then
			-- held for somebody's finisher: nobody else takes the kill
			damage = math.min(damage, hum.Health - 1)
		end
		mob.damage[player.UserId] = (mob.damage[player.UserId] or 0) + math.min(damage, hum.Health)
		b.hurt = true
		if from then
			if damage >= hum.Health then
				b.push = Enemy.facing(b.x - from.X, b.z - from.Z)
			else
				Enemy.hit(b, react, from.X, from.Z, now())
			end
		end
	end
	hum:TakeDamage(damage)
	if mob then
		spread(mob)
	end
end

function MobService.canFinish(model: Model, player: Player): boolean
	local mob = mobs[model]
	return mob ~= nil and Enemy.canFinish(mob.brain, player, mob.hum.Health / mob.hum.MaxHealth)
end

-- holds an enemy for this player's finisher: it cannot act and only he can kill it. False when somebody was faster
function MobService.reserve(model: Model, player: Player, seconds: number): boolean
	local mob = mobs[model]
	if not mob or not Enemy.reserve(mob.brain, player, math.clamp(seconds, 0.1, 6), now()) then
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

local function letGo(player: Player)
	for _, mob in mobs do
		Enemy.abandon(mob.brain, player, now())
	end
end

local function populate(kind: string, centre: Vector3, radius: number, count: number)
	for i = 1, count do
		local angle, reach = i * 2.4, radius * 0.8 * math.sqrt((i - 0.5) / count)
		spawnMob(kind, centre + Vector3.new(math.cos(angle) * reach, 0, math.sin(angle) * reach))
	end
end

function MobService.start(): Folder
	collectOrb.OnServerEvent:Connect(collect)
	Players.PlayerRemoving:Connect(function(player)
		drops[player], known[player], books[player], staggers[player], turns[player] = nil, nil, nil, nil, nil
		letGo(player)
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
	if marks then
		for _, mark in marks:GetChildren() do
			if mark:IsA("BasePart") and Mobs[mark.Name] then
				local count = (mark:GetAttribute("Count") :: number?) or COUNT[mark.Name] or 4
				populate(mark.Name, mark.Position, mark.Size.X / 2, count)
			end
		end
	else
		for kind, field in Map.hunts do
			local area = Map.areas[field]
			if area then
				populate(kind, Vector3.new(area.x, 0, area.z), area.r, COUNT[kind] or 0)
			end
		end
	end

	local sending = 0
	RunService.Heartbeat:Connect(function(dt)
		-- after a hitch nobody jumps
		dt = math.min(dt, 0.1)
		local t = now()
		local prey, watching = people()
		for _, mob in mobs do
			step(mob, prey, t, dt)
			spread(mob)
		end
		fly(prey, t, dt)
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
			end
			sendPlaces(watching, t)
		end
	end)
	return folder
end

return MobService
