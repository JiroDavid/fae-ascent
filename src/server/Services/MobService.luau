--!strict
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Items = require(ReplicatedStorage.Shared.Data.Items)
local Mobs = require(ReplicatedStorage.Shared.Data.Mobs)
local Map = require(ReplicatedStorage.Shared.Data.MapLayout)
local Combat = require(ReplicatedStorage.Shared.Rules.Combat)
local Orbs = require(ReplicatedStorage.Shared.Rules.Orbs)
local Reward = require(ReplicatedStorage.Shared.Rules.Reward)
local SkillTree = require(ReplicatedStorage.Shared.Rules.SkillTree)
local PlayerData = require(script.Parent.PlayerDataService)
local CharacterService = require(script.Parent.CharacterService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local StatusService = require(script.Parent.StatusService)
local Status = require(ReplicatedStorage.Shared.Rules.Status)
local ground = require(script.Parent.Ground)
local Net = require(ReplicatedStorage.Shared.Net)

type Look = { body: BasePart, parts: { [BasePart]: CFrame }, height: number }
type Zone = { centre: Vector3, radius: number, speed: number, reach: number, windup: number }

local function centre(id: string): Vector3
	return Vector3.new(Map.areas[id].x, 0, Map.areas[id].z)
end

local ZONES: { [string]: Zone } = {
	slime = { centre = centre("meadow"), radius = Map.areas.meadow.r, speed = 8, reach = 4.5, windup = 0.7 },
	oni = { centre = centre("cloister"), radius = 70, speed = 9, reach = 6.5, windup = 0.8 },
}
-- a place with its own marker parts (the lab) puts each kind's zone there: the part's middle, half its width
local marks = workspace:FindFirstChild("MobSpots")
for kind, zone in ZONES do
	local mark = marks and marks:FindFirstChild(kind)
	if mark and mark:IsA("BasePart") then
		zone.centre = mark.Position * Vector3.new(1, 0, 1)
		zone.radius = mark.Size.X / 2
	end
end

local MobService = {}
local folder: Folder
-- how much softer blows land while a guard from a skill is up
local GUARD = 0.4
-- what gets through a raised shield, how fresh it has to be to parry, and how long a parried enemy is dazed
local BLOCKED, PERFECT, PARRY = 0.2, 0.3, 1.5
type Shove = { slide: Vector3, left: number, stun: number }
local shoves: { [Model]: Shove } = {}
local damageBy: { [Model]: { [number]: number } } = {}

local function part(props: { [string]: any }, parent: Instance): BasePart
	local p = Instance.new("Part") :: any
	p.Anchored, p.CanCollide, p.CanTouch = true, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for key, value in props do
		p[key] = value
	end
	p.Parent = parent
	return p
end

local function slimeLook(model: Model): Look
	local body = part({
		Name = "Body",
		Shape = Enum.PartType.Ball,
		Size = Vector3.one * 3.4,
		Color = Color3.fromRGB(110, 220, 130),
		Material = Enum.Material.Glass,
		Transparency = 0.25,
	}, model)
	local parts: { [BasePart]: CFrame } = {}
	for _, x in { -0.55, 0.55 } do
		local eye = part(
			{ Name = "Eye", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.45, Color = Color3.fromRGB(20, 30, 25) },
			model
		)
		parts[eye] = CFrame.new(x, 0.3, -1.5)
	end
	return { body = body, parts = parts, height = 1.5 }
end

local function oniLook(model: Model): Look
	local mesh = ReplicatedStorage:WaitForChild("Meshes"):WaitForChild("Oni") :: MeshPart
	local body = mesh:Clone()
	body.Anchored, body.CanCollide = true, false
	body.Parent = model
	return { body = body, parts = {}, height = 4 }
end

local function telegraph(at: Vector3, size: number, time: number)
	local p = part({
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(0.2, 1, 1),
		Color = Color3.fromRGB(255, 50, 40),
		Material = Enum.Material.Neon,
		Transparency = 0.6,
		CanQuery = false,
		CFrame = CFrame.new(at.X, ground(at.X, at.Z) + 0.3, at.Z) * CFrame.Angles(0, 0, math.rad(90)),
	}, workspace)
	TweenService:Create(p, TweenInfo.new(time), { Size = Vector3.new(0.2, size, size), Transparency = 0.3 }):Play()
	Debris:AddItem(p, time + 0.05)
end

local function prey(zone: Zone, from: Vector3, within: number?): (BasePart?, Humanoid?)
	local roots, hums, points = {}, {}, {}
	for _, player in Players:GetPlayers() do
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		if
			root
			and hum
			and hum.Health > 0
			and ((root.Position - zone.centre) * Vector3.new(1, 0, 1)).Magnitude < zone.radius
		then
			table.insert(roots, root)
			table.insert(hums, hum)
			table.insert(points, { root.Position.X, root.Position.Z })
		end
	end
	local best = Combat.nearest(from.X, from.Z, points, within)
	if best then
		return roots[best], hums[best]
	end
	return nil, nil
end

local xpFx = Net.event("XpFx")
local blocked = Net.event("Blocked")
local collectOrb = Net.event("CollectOrb")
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

-- a shield only covers the front; raised at the last moment it throws the blow back
local function raised(player: Player, from: Vector3): string?
	local since = player:GetAttribute("BlockSince") :: number?
	local character = PlayerData.get(player)
	local weapon = character and Items[character.weapon.id]
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not since or not root or not weapon or weapon.weaponType ~= "sword_shield" then
		return nil
	end
	local line = (from - root.Position) * Vector3.new(1, 0, 1)
	if line.Magnitude > 0.1 and line.Unit:Dot(root.CFrame.LookVector) < 0.2 then
		return nil
	end
	return if workspace:GetServerTimeNow() - since < PERFECT then "perfect" else "blocked"
end

local function reward(model: Model, kind: string)
	local damage = damageBy[model] or {}
	damageBy[model] = nil
	for _, userId in Combat.credit(damage) do
		local player = Players:GetPlayerByUserId(userId)
		local character = player and PlayerData.get(player)
		if player and character then
			local coins = character.coins
			local levels = Reward.kill(character, kind)
			SkillTree.fell(character.skills, kind)
			dropOrbs(player, kind, model:GetPivot().Position, Mobs[kind].xp)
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

local function spawnMob(kind: string, home: Vector3)
	local data, zone = Mobs[kind], ZONES[kind]
	local model = Instance.new("Model")
	model.Name = data.name
	local root = part(
		{ Name = "HumanoidRootPart", Size = Vector3.new(3, 4, 3), Transparency = 1, CFrame = CFrame.new(home) },
		model
	)
	local look = if kind == "slime" then slimeLook(model) else oniLook(model)
	local hum = Instance.new("Humanoid")
	hum.RequiresNeck, hum.BreakJointsOnDeath = false, false
	hum.MaxHealth, hum.Health = data.health, data.health
	hum.DisplayName = data.name
	hum.Parent = model
	model.PrimaryPart = root
	model:SetAttribute("Kind", kind)
	model.Parent = folder

	local position, yaw, state, timer, flinch, health = home, 0, "chase", 0, 0, data.health
	hum.HealthChanged:Connect(function(now)
		if now < health and now > 0 then
			flinch = 0.2
			local flash = Instance.new("Highlight")
			flash.FillColor, flash.OutlineTransparency = Color3.new(1, 1, 1), 1
			flash.Parent = model
			Debris:AddItem(flash, 0.1)
		end
		health = now
	end)

	-- stretch > 1 is tall and thin, < 1 is squashed
	local function pose(lift: number, pitch: number, stretch: number)
		local at = CFrame.new(position.X, ground(position.X, position.Z) + look.height, position.Z)
			* CFrame.Angles(0, yaw, 0)
		root.CFrame = at
		local base = at
			* CFrame.new(0, -look.height + lift, 0)
			* CFrame.Angles(pitch, 0, 0)
			* CFrame.new(0, look.height * stretch, 0)
		look.body.CFrame = base
		if kind == "slime" then
			local wide = 3.4 / math.sqrt(stretch)
			look.body.Size = Vector3.new(wide, 3 * stretch, wide)
			look.body.Shape = Enum.PartType.Ball
		end
		for p, offset in look.parts do
			p.CFrame = base * offset
		end
	end

	local connection: RBXScriptConnection
	connection = RunService.Heartbeat:Connect(function(dt)
		timer += dt
		flinch = math.max(0, flinch - dt)
		local clock = os.clock()
		local shove = shoves[model]
		if shove then
			local step = math.min(dt, shove.left)
			local moved = position + shove.slide * step
			-- nobody is thrown out of their own area
			if ((moved - zone.centre) * Vector3.new(1, 0, 1)).Magnitude < zone.radius + 6 then
				position = moved
			end
			shove.left -= step
			shove.stun -= dt
			state, timer = "chase", 0
			if shove.left <= 0 and shove.stun <= 0 then
				shoves[model] = nil
			end
			pose(0, math.sin(clock * 9) * 0.12, 0.92)
			return
		end
		if flinch > 0 then
			pose(0, flinch * 1.4, 1 - flinch)
			return
		end
		-- slimes leave you alone until you get close or hit one, so a new player is not swarmed
		local target, victim = prey(zone, position, if kind == "slime" and hum.Health >= hum.MaxHealth then 9 else nil)
		local goal = if target
			then target.Position
			else home + Vector3.new(math.sin(clock * 0.3 + home.Z) * 5, 0, math.cos(clock * 0.23 + home.X) * 5)
		local flat = (goal - position) * Vector3.new(1, 0, 1)
		if flat.Magnitude > 0.3 and state ~= "attack" then
			yaw = math.atan2(-flat.X, -flat.Z)
		end
		if state == "chase" then
			if target and flat.Magnitude < zone.reach then
				state, timer = "windup", 0
				telegraph(position + CFrame.Angles(0, yaw, 0).LookVector * 3, zone.reach * 1.7, zone.windup)
			elseif flat.Magnitude > (if target then zone.reach * 0.9 else 1) then
				local slowed = 1 - StatusService.get(model, "slow")
				position += flat.Unit * dt * (if target then zone.speed else zone.speed * 0.4) * slowed
				local hop = math.abs(math.sin(clock * 7 + home.X))
				pose(
					hop * (if kind == "slime" then 1.6 else 0.6),
					-0.12,
					if kind == "slime" then 0.8 + hop * 0.4 else 1
				)
			else
				local breath = math.sin(clock * 3 + home.X)
				pose(0, 0, 1 + breath * 0.05)
			end
		elseif state == "windup" then
			local a = math.min(timer / zone.windup, 1)
			pose(a * 0.3, a * 0.45, 1 - a * 0.35)
			if a >= 1 then
				state, timer = "attack", 0
				local hit = position + CFrame.Angles(0, yaw, 0).LookVector * 3
				if
					target
					and victim
					and ((target.Position - hit) * Vector3.new(1, 0, 1)).Magnitude < zone.reach
					and target.Position.Y - ground(position.X, position.Z) < 14
				then
					local player = Players:GetPlayerFromCharacter(victim.Parent :: Model)
					local character = player and PlayerData.get(player)
					local guard = if character then SkillTree.bonus(character.skills, "damageTaken") else 0
					local shield = player and player:GetAttribute("GuardUntil") :: number?
					if shield and shield > workspace:GetServerTimeNow() then
						guard -= GUARD
					end
					local stopped = if player then raised(player, position) else nil
					if player and stopped then
						blocked:FireClient(player, model:GetPivot().Position, stopped == "perfect")
					end
					if stopped == "perfect" then
						MobService.shove(model, target.Position, -6, PARRY)
					else
						local rest = if stopped then BLOCKED else 1
						local body = victim.Parent
						local armor = StatusService.get(body, "armor")
						local weak = StatusService.get(model, "weaken")
						local blow = StatusService.absorb(body, Status.incoming(data.damage, armor, weak, guard) * rest)
						if blow > 0 then
							victim:TakeDamage(blow)
						end
					end
				end
			end
		else
			local a = math.min(timer / 0.15, 1)
			pose(math.sin(a * math.pi) * 1.5, -0.7 * a * math.max(0, 1 - timer), 1 + math.max(0, 0.4 - timer))
			if timer > 0.9 then
				state, timer = "chase", 0
			end
		end
	end)

	hum.Died:Once(function()
		connection:Disconnect()
		shoves[model] = nil
		reward(model, kind)
		local fade = TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		TweenService:Create(look.body, fade, {
			Transparency = 1,
			Size = look.body.Size * Vector3.new(1.5, 0.15, 1.5),
			CFrame = look.body.CFrame - Vector3.new(0, look.height, 0),
		}):Play()
		for p in look.parts do
			TweenService:Create(p, fade, { Transparency = 1 }):Play()
		end
		task.wait(data.respawn)
		model:Destroy()
		spawnMob(kind, home)
	end)
end

-- slides an enemy towards a point, or away from it when pull is less than zero, and stuns it
function MobService.shove(model: Model, from: Vector3, pull: number, stun: number)
	local root = model.PrimaryPart
	local hum = model:FindFirstChildOfClass("Humanoid")
	-- dummies are nailed down
	if not root or not model:GetAttribute("Kind") or not hum or hum.Health <= 0 then
		return
	end
	local line = (from - root.Position) * Vector3.new(1, 0, 1)
	local time = 0.25
	local slide = if line.Magnitude > 0.1 then line.Unit * Combat.slide(pull, line.Magnitude) / time else Vector3.zero
	shoves[model] = { slide = slide, left = time, stun = stun }
	if stun > 0 then
		local glow = Instance.new("Highlight")
		glow.FillColor, glow.FillTransparency = Color3.fromRGB(255, 226, 120), 0.6
		glow.OutlineColor = Color3.fromRGB(255, 226, 120)
		glow.Parent = model
		Debris:AddItem(glow, stun)
	end
end

function MobService.hit(model: Model, player: Player, damage: number)
	local hum = model:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 then
		return
	end
	if model:GetAttribute("Kind") then
		local damage_ = damageBy[model] or {}
		damageBy[model] = damage_
		damage_[player.UserId] = (damage_[player.UserId] or 0) + math.min(damage, hum.Health)
	end
	hum:TakeDamage(damage)
end

function MobService.start(): Folder
	collectOrb.OnServerEvent:Connect(collect)
	Players.PlayerRemoving:Connect(function(player)
		drops[player] = nil
	end)
	folder = Instance.new("Folder")
	folder.Name = "Mobs"
	folder.Parent = workspace
	for i = 1, 12 do
		local angle, reach = i * 2.4, 16 + (i * 17) % 44
		spawnMob("slime", ZONES.slime.centre + Vector3.new(math.cos(angle) * reach, 0, math.sin(angle) * reach))
	end
	for _, offset in
		{ Vector3.new(-20, 0, -20), Vector3.new(24, 0, -12), Vector3.new(-14, 0, 26), Vector3.new(18, 0, 22) }
	do
		spawnMob("oni", ZONES.oni.centre + offset)
	end
	return folder
end

return MobService
