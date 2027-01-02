--!strict
-- swings, skills, charge, block and hits for the local player, plus its walk under them. Only in the lab for now:
-- the main game runs Explore.client (camera and walk) in its place.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Combat then
	return
end
local Moves = require(Shared.Data.Poses) :: any
local Swings = require(Shared.Data.Swings)
local Net = require(Shared.Net)
local Rules = require(Shared.Data.Moves)
local Items = require(Shared.Data.Items)
local Races = require(Shared.Data.Races)
local Attacks = require(Shared.Data.Attacks)
local KitIndex = require(Shared.Data.KitIndex)
local Recipes = require(Shared.Data.Recipes)
local Skills = require(Shared.Data.Skills)
local Aim = require(Shared.Rules.Aim)
local CombatRules = require(Shared.Rules.Combat)
local Guard = require(Shared.Rules.Guard)
local Imbue = require(Shared.Rules.Imbue)
local Impact = require(Shared.Rules.Impact)
local Loadout = require(Shared.Rules.Loadout)
local Progression = require(Shared.Rules.Progression)
local SkillTree = require(Shared.Rules.SkillTree)
local Stamina = require(Shared.Rules.Stamina)
local Stance = require(Shared.Rules.Stance)
local Stats = require(Shared.Rules.Stats)
local Status = require(Shared.Rules.Status)
local Weapon = require(Shared.Rules.Weapon)
local AimMode = require(script.Parent:WaitForChild("AimMode"))
local Bolts = require(script.Parent:WaitForChild("Bolts"))
local Casts = require(script.Parent:WaitForChild("Casts"))
local ChargeFx = require(script.Parent:WaitForChild("ChargeFx"))
local Body6 = require(script.Parent:WaitForChild("Body6"))
local KitSwing = (require :: any)(script.Parent:WaitForChild("AnimKit"):WaitForChild("KitSwing"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local ComboView = require(script.Parent:WaitForChild("ComboView"))
local SkillBar = require(script.Parent:WaitForChild("SkillBar"))
local ContactFx = require(script.Parent:WaitForChild("ContactFx"))
local DamageNumbers = require(script.Parent:WaitForChild("DamageNumbers"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local Finishers = require(script.Parent:WaitForChild("Finishers"))
local FxWarm = require(script.Parent:WaitForChild("FxWarm"))
local HitReact = require(script.Parent:WaitForChild("HitReact"))
local HurtView = require(script.Parent:WaitForChild("HurtView"))
local Locomotion = require(script.Parent:WaitForChild("Locomotion"))
local Low = require(script.Parent:WaitForChild("Low"))
local MobView = require(script.Parent:WaitForChild("MobView"))
local PadKeys = require(script.Parent:WaitForChild("PadKeys"))
local Rig = require(script.Parent:WaitForChild("Rig"))
local SkillForms = require(script.Parent:WaitForChild("SkillForms"))
local SwingFx = require(script.Parent:WaitForChild("SwingFx"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))
local Traversal = require(script.Parent:WaitForChild("Traversal"))
local Vitals = require(script.Parent:WaitForChild("Vitals"))
local sparks, arc, ring = Fx.sparks, Fx.arc, Fx.ring
local strike = Net.event("UseMove")
local hitFx = Net.event("HitFx")
local block = Net.event("Block")
local chargeUp = Net.event("Charge")

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local VIOLET = Color3.fromRGB(150, 70, 255)
local ENERGY = VIOLET
local PALE = Fx.PALE
local profile: Progression.Profile? = nil
local JOINTS = {
	"Root",
	"Waist",
	"Neck",
	"RightShoulder",
	"RightElbow",
	"LeftShoulder",
	"LeftElbow",
	"RightHip",
	"RightKnee",
	"LeftHip",
	"LeftKnee",
	"RightWrist",
}

local Audio = Instance.new("AudioDeviceOutput")
Audio.Parent = camera
local function sound(id: number, volume: number, speed: number?, looped: boolean?)
	if not looped and player:GetAttribute("Sfx") == false then
		return
	end
	local p = Instance.new("AudioPlayer")
	p.Asset = "rbxassetid://" .. id
	p.Volume = volume
	p.PlaybackSpeed = speed or 1
	p.Looping = looped == true
	local wire = Instance.new("Wire")
	wire.SourceInstance = p
	wire.TargetInstance = Audio
	wire.Parent = p
	p.Parent = script
	p:Play()
	if looped then
		player:GetAttributeChangedSignal("Music"):Connect(function()
			p.Volume = if player:GetAttribute("Music") == false then 0 else volume
		end)
	end
	if not looped then
		Debris:AddItem(p, 6)
	end
end
sound(1840401478, 0.25, 1, true)
task.spawn(function()
	while true do
		task.wait(math.random(30, 90) / 10)
		sound(9113859538, 0.12, math.random(9, 13) / 10)
	end
end)
local current: any = nil
local elapsed = 0
local freeze = 0
local ready: { [string]: number } = {}
local waits: { [string]: number } = {}
local combo, comboUntil = 0, 0
-- a click made during a swing is kept for the next one
local queued = false
-- a skill pressed too early waits this long for the cancel point of the running move
local BUFFER = 0.6
local waiting: { slot: string, til: number }? = nil
-- when the server lets the next move begin (os.clock), for a swing whose recovery a roll cut short
local serverBusy = 0
-- when the server is through with the last swing: it counts an early one from when it was due
local serverDue = 0
-- the click kept during a roll or a stagger is forgotten after this moment
local queuedTil = 0
local cutSeen: number? = nil
-- enemies whose hit was already shown on this machine, so the server's answer only adds the number
local shown: { [Instance]: number } = {}
-- the skeleton of the current character and what the weapon animations last did with it
local rig: Rig.Rig? = nil
local rigOf: Model? = nil
local stance: Rig.Pose? = nil
local mover = Locomotion.new()
local worn = ClipPlayer.worn()
-- the last swing or block, after a while the battle stance is dropped
local lastFight = -math.huge
-- 1 is standing with both feet planted, 0 is walking
local planted = 1
-- attacks made since the last time both feet were on the ground
local airUsed = 0
-- whether the server knows the shield is up, and for how long it has been
local shielding, shieldTime = false, 0
-- a short guard has run out, the key has to be let go before it comes up again
local guardSpent = false
local shieldFrom: Rig.Pose? = nil
-- a press longer than this is a hold, and everything about the charge it starts
local HOLD = 0.22
local heldFor, spent = 0, false
type Charge = { time: number, stage: number, id: string, stages: { number }, from: Rig.Pose? }
local charge: Charge? = nil

local function afterImage(char: Model)
	for _, p in char:GetChildren() do
		if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" then
			if p.Name == "Head" or p.Name == "Torso" or p.Name == "UpperTorso" or p.Name == "LeftLowerLeg" then
				Fx.smokeAt(p.Position, ENERGY, 2.2, 0.35)
			end
		end
	end
end

local function moveId(name: string): string
	return string.lower(string.sub(name, 1, 1)) .. string.sub(name, 2)
end

local function poseName(id: string): string
	return string.upper(string.sub(id, 1, 1)) .. string.sub(id, 2)
end

for id, move in Swings.moves do
	Moves[poseName(id)] = move
end
-- attacks from the skill tree are weapon swings played one after the other
for id, rule in Rules :: any do
	if rule.kit then
		-- a kit move draws itself, see Casts
		Moves[poseName(id)] = {
			kit = true,
			air = rule.air,
			rule = rule,
			keys = { {} },
			duration = rule.duration,
			hit = rule.hit,
			burden = rule.burden or 0.35,
		}
	elseif rule.parts then
		local parts = {}
		for _, part in rule.parts do
			table.insert(parts, { move = Swings.moves[part.swing], at = part.at, speed = part.speed })
		end
		Moves[poseName(id)] = {
			rule = rule,
			parts = parts,
			keys = parts[1].move.keys,
			duration = rule.duration,
			hit = rule.hit,
			leap = rule.leap,
			lunge = rule.lunge,
			dash = rule.dash,
			stop = 0.08,
			burden = 0.35,
		}
	end
end

for id, rule in Rules :: any do
	if KitSwing.plain(id) then
		Moves[poseName(id)] =
			{ kit = true, rule = rule, keys = { {} }, duration = rule.duration, hit = rule.hit, burden = 0.35 }
	end
end

local function held(): string
	return if profile then profile.weapon.id else ""
end

local function raceNow(): string
	return if profile then profile.race else ""
end

local function bonus(stat: Skills.Stat, id: string): number
	return if profile then SkillTree.bonus(profile.skills, stat, id) else 0
end

-- how much faster the combo swings while a haste buff is on you, the server keeps the same pace
local pace = 1
local function buff(on: Instance?, stat: string): number
	if not on then
		return 0
	end
	local amountKey, endsKey = Status.key(stat)
	return Status.value(
		on:GetAttribute(amountKey) :: number?,
		on:GetAttribute(endsKey) :: number?,
		workspace:GetServerTimeNow()
	)
end
local function haste(): number
	return buff(player.Character, "haste")
end

-- what the server will most likely say this blow did, without the luck of a critical hit
local function guess(id: string, index: number, model: Instance): number
	local now = profile
	local hum = model:FindFirstChildOfClass("Humanoid")
	if not now or not hum then
		return 0
	end
	local has = {}
	for _, stat in { "damage", "skillDamage", "comboDamage", "finisher", "execute" } do
		has[stat] = bonus(stat :: any, id)
	end
	has.damage += buff(player.Character, "damage")
	local isSkill = CombatRules.isSkill(id)
	local last = not isSkill and Loadout.finishes(now.race, held(), id)
	local item = Items[held()]
	local weapon = (item and item.attack or 0) + now.weapon.upgrade * Recipes.sword_upgrade_1.attackPerUpgrade
	local more = CombatRules.hitBonus(has, isSkill, last, hum.Health / math.max(hum.MaxHealth, 1))
	local power, scale = Stats.of(now, model:GetAttribute("Kind") :: string?).power, Weapon.mastery(now.race, held())
	return math.floor(CombatRules.damage(id, power, weapon, more, scale, index) * (1 + buff(model, "expose")))
end

local function torsoOf(model: Instance): BasePart?
	local target = model:FindFirstChild("HumanoidRootPart")
	local hum = model:FindFirstChildOfClass("Humanoid")
	return if target and target:IsA("BasePart") and hum and hum.Health > 0 then target else nil
end

-- the same choice the server makes, so the drawing flies to the enemy that gets hurt
local function throw(bolt: Rules.Bolt, cf: CFrame, further: number, plain: boolean?)
	local targets, offsets = {}, {}
	for _, folder in { workspace:FindFirstChild("Mobs"), workspace:FindFirstChild("Dummies") } :: { any } do
		for _, model in folder:GetChildren() do
			local target = torsoOf(model)
			if target then
				table.insert(targets, target)
				table.insert(offsets, cf:PointToObjectSpace(target.Position))
			end
		end
	end
	local reach = bonus("reach", "") + Weapon.reach(held()) + further
	bolt = table.clone(bolt)
	bolt.splash *= 1 + further
	local hit = CombatRules.aim(bolt, offsets, reach)
	local char = player.Character
	Bolts.fire(
		bolt,
		cf,
		if hit then targets[hit] else nil,
		bolt.reach * (1 + reach),
		if char then Casts.muzzle(char, cf) else nil,
		plain
	)
end

local function impact(move: any, root: BasePart, hit: number, stage: number)
	local cf = root.CFrame
	local rule = move.rule
	if rule then
		local id = moveId(move.name)
		local effect = 1 + bonus("effect", id)
		SkillForms.play(cf, rule, 1 + bonus("reach", id), hit, #current.times)
		if hit == 1 and rule.heal then
			SkillForms.mend(root)
			Sfx.play("heal")
		end
		if hit == 1 and rule.guard then
			SkillForms.guard(root, rule.element, rule.guard * effect)
		end
		local huge = rule.form == "meteor" or rule.form == "slam"
		sound(128314503038887, 0.7, if huge then 0.55 else 0.9)
		ShoulderCamera.kick(if rule.form == "meteor" then 1.8 elseif huge then 1.2 else 0.5)
		return
	end
	if move.keys[1].body then
		local _, further = CombatRules.chargeGain(moveId(move.name), stage)
		if further > 0 then
			move = table.clone(move)
			move.radius = (move.radius or 6) * (1 + further)
			move.shake = (move.shake or 0.25) * 1.4
			if hit == 1 then
				ChargeFx.release(cf, ENERGY)
				sound(128314503038887, 0.7, 0.5)
			end
		end
		SwingFx[move.fx](cf, move, ENERGY, hit)
		local bolt = Rules[move.name] or Rules[moveId(move.name)]
		if bolt and bolt.bolt then
			throw(bolt.bolt, cf, further)
		end
		if move.fx == "slam" or move.fx == "maul" or move.fx == "bash" or move.fx == "tide" or move.fx == "rift" then
			sound(128314503038887, 0.6, if move.fx == "slam" then 0.6 else 0.85)
		end
		ShoulderCamera.kick(move.shake or 0.25)
		return
	end
	local skill = Fx.skills[move.name]
	if skill then
		local id = moveId(move.name)
		skill(root, 1 + bonus("reach", id))
		sound(128314503038887, 0.7, if move.leap then 0.6 else 0.85)
		ShoulderCamera.setShake(if move.leap then 1.5 else 0.7)
		return
	end
	if move.fx == "nova" then
		sound(8454586330, 0.8, 0.9)
		sound(128314503038887, 0.7, 0.7)
	end
	if move.fx == "wave" then
		arc(cf * CFrame.new(0, 0.3, -2), 5, move.tilt, ENERGY, 3, cf.LookVector * 36, 0.6)
		arc(cf * CFrame.new(0, 0.3, 0), 4, move.tilt, PALE, 1, cf.LookVector * 30, 0.5)
		sparks((cf * CFrame.new(0, 0, -3)).Position, ENERGY, 30, 22)
		ShoulderCamera.setShake(0.55)
	elseif move.fx == "dash" then
		local mid = cf * CFrame.new(0, 0, 12)
		for i = 1, 7 do
			local off = CFrame.new(math.random(-30, 30) / 14, math.random(-20, 30) / 14, 0)
				* CFrame.Angles(0, 0, math.rad(math.random(-60, 60)))
			local at = mid * off
			Fx.line(
				(at * CFrame.new(0, 0, 13)).Position,
				(at * CFrame.new(0, 0, -13)).Position,
				0.5,
				if i % 2 == 0 then PALE else ENERGY,
				0.3
			)
		end
		arc(cf, 6, 8, ENERGY, 2, nil, 0.35)
		ShoulderCamera.setShake(0.5)
	elseif move.fx == "nova" then
		local at = cf.Position - Vector3.new(0, 2.7, 0)
		Fx.contact(at + Vector3.new(0, 3, 0), ENERGY, 12)
		Fx.line(at, at + Vector3.new(0, 34, 0), 5, ENERGY, 0.45)
		ring(at, 19, ENERGY, 0.6)
		task.delay(0.08, ring, at, 14, PALE, 0.5)
		sparks(at, ENERGY, 120, 55)
		for i = 1, 14 do
			local dir = CFrame.new(at) * CFrame.Angles(0, math.rad(i * 360 / 14), 0)
			Fx.fling(
				dir * CFrame.new(0, 0.4, -7) * CFrame.Angles(1, 0, 0),
				"chip",
				Color3.fromRGB(70, 60, 85),
				2,
				6,
				0.8,
				30,
				0.6
			)
		end
		local cc = Instance.new("ColorCorrectionEffect")
		cc.Brightness = 0.25
		cc.TintColor = PALE
		cc.Parent = game:GetService("Lighting")
		TweenService:Create(cc, TweenInfo.new(0.35), { Brightness = 0, TintColor = Color3.new(1, 1, 1) }):Play()
		Debris:AddItem(cc, 0.4)
		ShoulderCamera.setShake(1.6)
	end
end

local function setTrail(on: boolean)
	local char = player.Character
	if not char then
		return
	end
	for _, blade in char:GetChildren() do
		local trail = blade.Name == "Blade" and blade:FindFirstChild("BladeTrail")
		if trail then
			(trail :: Trail).Enabled = on
		end
	end
end

-- one swing turning into the next: the old one keeps moving while the new wind up takes over
type Link = {
	move: any,
	entry: Rig.Pose,
	old: any,
	oldTime: number,
	rest: number,
	from: Rig.Pose,
	age: number,
	length: number,
	turns: { number },
}
local link: Link? = nil
local late = 0

local function begin(move: any, early: number)
	local last = current
	if
		not rig
		or not last
		or move.kit
		or last.move.rule
		or last.move.air
		or not last.move.keys[1].body
		or not move.keys[1].body
	then
		return
	end
	local entry, at = Rig.entry(rig, move)
	local rest = Rig.rest(last.move, last.times[#last.times])
	local from = last.from or stance or Rig.settle(entry)
	local final = Rig.sample(rig, last.move, math.max(elapsed, rest), from).body
	local turns = {}
	for i = 1, 3 do
		turns[i] = math.round((final[i + 3] - entry.body[i + 3]) / 360)
	end
	link = {
		move = move,
		entry = entry,
		old = last.move,
		oldTime = elapsed,
		rest = rest,
		from = from,
		turns = turns,
		age = 0,
		length = math.max(early + at, 0.06),
	}
end

local function linked(pose: Rig.Pose, dt: number): Rig.Pose
	local now = link
	if not now or not rig then
		return pose
	end
	now.age += dt
	if now.age >= now.length then
		link = nil
		return pose
	end
	local x = now.age / now.length
	local old = Rig.sample(rig, now.old, math.max(now.oldTime, math.min(now.oldTime + now.age, now.rest)), now.from)
	return Rig.carry(old, pose, x * x * (3 - 2 * x), now.turns)
end

-- your bolt that is still in the air, and how long you feel it when it lands
local thrown: { til: number, stop: number }? = nil

-- your own blow landing: the bolt it throws and the marks on everybody it touches, before the server has answered
local function touch(
	model: Model,
	strength: Impact.Strength,
	react: string?,
	stop: number,
	damage: number,
	element: string?,
	plain: boolean?
)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not char or not root then
		return
	end
	shown[model] = os.clock()
	HitReact.play(model, react, root.Position, stop, true)
	local state = MobView.state(model)
	if state == "leash" or state == "roar" then
		-- nothing hurts it now. MobView draws how the blow glances off, a number or a cut would say it landed
		return
	end
	local at, cut = ContactFx.play(model, char, root.Position, raceNow(), strength, false, plain)
	if not at then
		return
	end
	if damage > 0 then
		DamageNumbers.expect(model, at, damage, element, strength, cut)
	end
	-- the view is knocked the way the blade went
	local seen = camera.CFrame:VectorToObjectSpace(cut)
	local much = Impact.FEEL[strength].punch * Impact.JOLT
	Casts.jolt(seen.Y * much, -seen.X * much, -seen.X * much * 0.8)
end

-- how the weapon in his hand sounds when there is no magic in the blow
local function voiceOf(who: Player): string
	local char = who.Character
	return Imbue.voice(char and char:GetAttribute("Make"), who:GetAttribute("WeaponType") :: string?)
end

-- one sound with a second, low one under everything that is more than a tap
local function thud(strength: Impact.Strength, plain: boolean?)
	Sfx.play(`hit_{strength}`, { race = if plain then voiceOf(player) else raceNow() })
end

local function struck(id: string, index: number, touched: { Model }, strength: Impact.Strength, stop: number)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local race = raceNow()
	local rule = KitIndex.tint(Rules[id], race, Attacks.elements[race or ""])
	if not root or not rule then
		return
	end
	local plain = Imbue.plain(root.Parent and root.Parent:GetAttribute("Make"), rule)
	if rule.bolt then
		throw(rule.bolt, root.CFrame, 0, plain)
		thrown = { til = os.clock() + 1.5, stop = stop }
	end
	for _, model in touched do
		touch(model, strength, rule.react, stop, guess(id, index, model), if plain then nil else rule.element, plain)
	end
	if #touched > 0 then
		thud(strength, plain)
	end
end

-- seconds until the body is free for a swing: a roll lets go at AttackFrom (Traversal), a blow after its stagger, and
-- the server does not take the next move before the last one was open
local function wait(): number
	local char = player.Character
	local from = (char and char:GetAttribute("AttackFrom") or 0) :: number
	local left = math.max(from, if current then 0 else serverBusy) - os.clock()
	-- under a low ceiling there is no room for a blow, anywhere else he stands up for it at once
	return if HurtView.staggered() or Low.trapped() then math.max(left, 1 / 60) else left
end

-- ends whatever is being swung, wound up or aimed: a roll, a heavy blow or a new body takes over
local function letGo(char: Model)
	if current and current.cast then
		Casts.stop(current.cast)
	end
	setTrail(false)
	if charge then
		charge, spent = nil, true
		ChargeFx.stop()
		chargeUp:FireServer(false)
	end
	AimMode.drop()
	current, link, freeze = nil, nil, 0
	-- a raised shield keeps its two marks until the key is let go
	if not shielding then
		char:SetAttribute("Attacking", false)
		char:SetAttribute("Burden", nil)
	end
end

local function play(name: string, stage: number?): boolean
	if Finishers.busy() then
		return false
	end
	if player:GetAttribute("UIOpen") or not player:GetAttribute("Armed") then
		return false
	end
	if wait() > 0 or AimMode.busy() then
		return false
	end
	local move = Moves[name]
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (char and root and hum) or hum.Health <= 0 then
		return false
	end
	local id = moveId(name)
	local rule = Rules[id]
	-- a skill may cut in at the cancel point, the next swing of the combo waits until the move opens
	if current and elapsed < (if rule.mana then current.cancel else current.open) then
		return false
	end
	-- the lab can switch every price off
	local free = player:GetAttribute("LabFree") == true
	-- the key cools down too, or another weapon would bring a second set (Rules/Combat.begin)
	local key = profile and Loadout.key(profile.race, held(), profile.skills, id)
	local shared = key and "key " .. key
	if not free and os.clock() < math.max(ready[name] or 0, shared and ready[shared] or 0) then
		return false
	end
	if not free and (player:GetAttribute("Mana") or 100) < (rule.mana or 0) * (1 + bonus("manaCost", id)) then
		return false
	end
	if profile and not Loadout.canUse(profile.race, held(), profile.skills, id, profile.level) then
		return false
	end
	local spend = Vitals.spend
	if rule.stamina and spend and not free and not spend(rule.stamina) then
		return false
	end
	if current and not stage and not rule.mana and not rule.charge and not move.air then
		if not link or link.move ~= move then
			link = nil
			begin(move, 0)
		end
	else
		link = nil
	end
	move.name = name
	if current and current.cast then
		Casts.stop(current.cast)
	end
	waiting = nil
	pace = CombatRules.pace(id, haste(), Casts.speed())
	waits[name] = rule.cooldown * (if rule.mana then 1 + bonus("cooldown", id) else 1) / pace
	ready[name] = os.clock() + waits[name]
	if shared then
		ready[shared], waits[shared] = ready[name], waits[name]
	end
	if move.fire then
		Fx.lightBlade(char, true)
	end
	local swings = move.keys[1].body ~= nil
	charge = nil
	ChargeFx.stop()
	local times = CombatRules.strikes(id)
	-- a little early is fine, CombatService allows for an uneven connection
	serverDue = math.max(os.clock(), serverDue) + CombatRules.open(id) / pace
	serverBusy = serverDue
	current = {
		move = move,
		stage = stage or 0,
		open = CombatRules.open(id),
		cancel = CombatRules.cancel(id),
		times = times,
		-- from here on it is only recovery, and a roll may cut it
		free = math.min(CombatRules.cancel(id), (times[#times] or 0) + 0.1),
		parts = move.parts or { { move = move, at = 0, speed = 1 } },
		part = 1,
		landed = 0,
		pushed = 0,
		from = if link then link.entry elseif swings and stance then Rig.settle(stance) else nil,
		-- a swing out of a stance flows on, one out of a run has to be blended in
		blend = if stance then 1 else 0,
	}
	local cast = if move.kit
		then Casts.start(char, id, player:GetAttribute("WeaponType") :: string?, raceNow(), {
			mine = true,
			pace = pace,
			reach = bonus("reach", id) + (if rule.mana then 0 else Weapon.reach(held())),
			from = stance and Rig.settle(stance),
			worn = worn,
			onStrike = function(index, touched, strength, stop)
				struck(id, index, touched, strength, stop)
			end,
		})
		else nil
	current.cast = cast
	if not swings then
		stance = nil
	end
	char:SetAttribute("Burden", move.burden)
	char:SetAttribute("Attacking", true)
	-- the server lowers the shield by itself when an attack starts
	shielding = false
	char:SetAttribute("Blocking", false)
	-- a frame that came late must not slow the rhythm down
	elapsed = if link and link.length > 0.06 then late else 0
	late = 0
	lastFight = os.clock()
	strike:FireServer(id)
	if not swings and not move.kit then
		sound(7118966167, 0.6, if move.pitch then move.pitch elseif move.fx == "nova" then 0.65 else 1)
	end
	if move.leap then
		local look = root.CFrame.LookVector
		root.AssemblyLinearVelocity = Vector3.new(look.X * 18, move.leap, look.Z * 18)
		ring(root.Position - Vector3.new(0, 2.7, 0), 8, PALE, 0.35)
	end
	return true
end

-- how far down the ground is, or nothing when it is out of sight
local function drop(root: BasePart): number?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances =
		{ player.Character :: any, workspace:FindFirstChild("Dummies") :: any, workspace:FindFirstChild("Mobs") :: any }
	local hit = workspace:Raycast(root.Position, Vector3.new(0, -90, 0), params)
	return hit and hit.Distance - 3
end

local function airborne(): boolean
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	return root ~= nil and hum ~= nil and hum.FloorMaterial == Enum.Material.Air and (drop(root) or math.huge) > 1.2
end

-- a blow of a jump holds him up, and the second one brings him down
local function hanging(root: BasePart, move: any, t: number)
	local v = root.AssemblyLinearVelocity
	local dive = Rules[moveId(move.name)].dive
	if not dive or t < dive then
		root.AssemblyLinearVelocity = Vector3.new(v.X, math.clamp(v.Y, 2, 13), v.Z)
	elseif t < move.hit then
		-- fast enough to touch the ground together with the blow
		current.fall = current.fall or math.clamp((drop(root) or 60) / (move.hit - t), 50, 260)
		root.AssemblyLinearVelocity = Vector3.new(v.X, -current.fall, v.Z)
	end
end

local function upcoming(): (string, number)
	local names = Loadout.combo(raceNow(), held())
	local i = (if os.clock() > comboUntil then 0 else combo) % #names + 1
	return poseName(names[i]), i
end

local function attack()
	-- an enemy that kneels in front of you is finished instead of hit
	-- a finisher is E only (Finishers), never the attack button
	if Finishers.busy() then
		return
	end
	if AimMode.busy() then
		AimMode.fire("shot")
		return
	end
	if (current and elapsed < current.open) or wait() > 0 then
		queued, queuedTil = true, os.clock() + BUFFER
		return
	end
	queued = false
	if airborne() then
		local name = Loadout.air(raceNow(), held())[airUsed + 1]
		if name and play(poseName(name)) then
			airUsed += 1
		end
		return
	end
	local name, nextOne = upcoming()
	if play(name) then
		combo = nextOne
		comboUntil = os.clock() + (Moves[name].duration + require(Shared.Rules.Clip).CHAIN) / pace
	end
end

local context = Instance.new("InputContext")
context.Parent = script
local function bind(name: string, keys: { Enum.KeyCode }, callback: () -> ()): InputAction
	local action = Instance.new("InputAction")
	action.Name = name
	for _, key in keys do
		local binding = Instance.new("InputBinding")
		binding.KeyCode = key
		binding.Parent = action
	end
	action.Parent = context
	local button = PadKeys.of(keys)
	action.Pressed:Connect(function()
		if not PadKeys.taken(button) then
			callback()
		end
	end)
	return action
end
local attackKey = bind("Attack", { Enum.KeyCode.MouseLeftButton, Enum.KeyCode.J, Enum.KeyCode.ButtonR2 }, attack)
local shieldKey = bind("Block", { Enum.KeyCode.MouseRightButton, Enum.KeyCode.ButtonL2 }, function() end)
local aimKey = bind("Aim", { Enum.KeyCode.LeftAlt, Enum.KeyCode.MouseMiddleButton }, function() end)

local function guardSpec(): Guard.Spec?
	local item = Items[held()]
	return if item then Guard.of(item.weaponType) else nil
end
-- the skill keys do nothing until an attack from the tree sits on them
local function equipped(slot: string): string?
	local id = profile and Loadout.moveOn(profile.race, held(), profile.skills, slot, profile.level)
	return id and poseName(id)
end
for slot, keys in
	{
		Q = { Enum.KeyCode.Q, Enum.KeyCode.ButtonX },
		E = { Enum.KeyCode.E, Enum.KeyCode.ButtonY },
		R = { Enum.KeyCode.R, Enum.KeyCode.ButtonB },
		C = { Enum.KeyCode.C, Enum.KeyCode.ButtonR1 },
		X = { Enum.KeyCode.X, Enum.KeyCode.DPadUp },
	}
do
	bind(slot, keys, function()
		if slot == "E" and Finishers.try() then
			return
		end
		if slot == "E" and AimMode.busy() then
			AimMode.fire("strike")
			return
		end
		local name = equipped(slot)
		if name and Moves[name] and not play(name) and (current or wait() > 0) then
			waiting = { slot = slot, til = os.clock() + BUFFER }
		end
	end)
end

-- stops holding without a blow, the button has to be pressed again
local function dropCharge(char: Model)
	charge, spent = nil, true
	ChargeFx.stop()
	chargeUp:FireServer(false)
	char:SetAttribute("Attacking", false)
	char:SetAttribute("Burden", nil)
end

-- starts winding up, out of standing still or out of a swing that has not landed yet
local function tryCharge(char: Model)
	if Finishers.busy() then
		return
	end
	if current and elapsed < current.open then
		local swing = current.move
		local rule = Rules[moveId(swing.name)]
		if rule.mana or rule.charge or swing.air or current.landed > 0 or current.times[1] - elapsed < 0.1 then
			return
		end
		ready[swing.name] = nil
		combo = math.max(0, combo - 1)
	end
	local id = Weapon.charge(held())
	setTrail(false)
	if current and current.cast then
		Casts.stop(current.cast)
	end
	current, queued, link = nil, false, nil
	charge =
		{ time = 0, stage = 0, id = id, stages = Rules[id].charge :: { number }, from = stance and Rig.settle(stance) }
	char:SetAttribute("Attacking", true)
	char:SetAttribute("Burden", 0.4)
	shielding = false
	char:SetAttribute("Blocking", false)
	chargeUp:FireServer(true)
end

local function sample(move: any, t: number, joint: string): CFrame
	local keys = move.keys
	local a, b = keys[1], keys[#keys]
	for i = 1, #keys - 1 do
		if t >= keys[i].t and t <= keys[i + 1].t then
			a, b = keys[i], keys[i + 1]
			break
		end
	end
	local alpha = math.clamp((t - a.t) / math.max(b.t - a.t, 1e-3), 0, 1)
	-- strikes accelerate hard then settle, everything else eases both ways
	if b.t > a.t and b.t <= move.hit + 0.03 and b.t >= move.hit - 0.05 then
		alpha = 1 - (1 - alpha) ^ 4
	else
		alpha = alpha * alpha * (3 - 2 * alpha)
	end
	local function cf(pose: any): CFrame
		local r = pose[joint]
		if not r then
			return CFrame.identity
		end
		return CFrame.fromEulerAnglesYXZ(math.rad(r[1]), math.rad(r[2]), math.rad(r[3]))
	end
	return cf(a.pose):Lerp(cf(b.pose), alpha)
end

local function rootMotion(move: any, t: number): CFrame
	local keys = move.root
	local a, b = keys[1], keys[#keys]
	for i = 1, #keys - 1 do
		if t >= keys[i][1] and t <= keys[i + 1][1] then
			a, b = keys[i], keys[i + 1]
			break
		end
	end
	local x = math.clamp((t - a[1]) / math.max(b[1] - a[1], 1e-3), 0, 1)
	x = x * x * (3 - 2 * x)
	local function mix(i: number): number
		return a[i] + (b[i] - a[i]) * x
	end
	return CFrame.new(0, mix(4), 0) * CFrame.Angles(0, math.rad(mix(2)), 0) * CFrame.Angles(math.rad(mix(3)), 0, 0)
end

-- an arm that has to change the side it bends to turns there quickly instead of jumping
local FASTEST = math.rad(2200)
local FREE = { Root = true, Waist = true, Neck = true }
local frameTime = 1 / 60
local function wear(turns: { [string]: CFrame }, w: number)
	if not rig then
		return
	end
	for name, goal in turns do
		local joint = rig.joints[name].instance
		local before = worn.turns[name]
		if before and not FREE[name] then
			local _, angle = before:ToObjectSpace(goal):ToAxisAngle()
			angle = math.abs(angle)
			if angle > FASTEST * frameTime then
				goal = before:Lerp(goal, FASTEST * frameTime / angle)
			end
		end
		worn.turns[name] = goal
		joint.Transform = if w >= 1 then goal else joint.Transform:Lerp(goal, w)
	end
	worn.at = os.clock()
end

-- the swing keeps the hands, the legs keep walking underneath it
local function stepping(pose: Rig.Pose, base: Rig.Pose, own: number): Rig.Pose
	local out = table.clone(pose)
	out.rightFoot = Rig.mix(base.rightFoot, pose.rightFoot, own)
	out.leftFoot = Rig.mix(base.leftFoot, pose.leftFoot, own)
	return out
end

-- after the Animator writes Transform each frame, blend our pose over it
local function frame(dt: number)
	local char = player.Character
	if not char then
		return
	end
	frameTime = dt
	local cutAt = char:GetAttribute("MoveCut") :: number?
	if cutAt ~= cutSeen then
		cutSeen = cutAt
		if cutAt and rigOf == char then
			letGo(char)
		end
	end
	if rigOf ~= char then
		worn = ClipPlayer.worn()
		if current then
			-- the old body is gone, so its move ends here too
			if current.cast then
				Casts.stop(current.cast)
			end
			current, link, queued, waiting = nil, nil, false, nil
		end
		rig, rigOf, stance, charge, link = nil, char, nil, nil, nil
		ChargeFx.stop()
		AimMode.drop()
		serverBusy, serverDue = 0, 0
		mover = Locomotion.new()
		char.DescendantAdded:Connect(function(d)
			-- a new race or outfit swaps the joints for new ones
			if rigOf == char and (d:IsA("Attachment") or d:IsA("AnimationConstraint") or d:IsA("Motor6D")) then
				rig = nil
			end
		end)
	end
	rig = rig or Rig.new(char)
	local weaponType = Weapon.typeOf(held()) and Items[held()].weaponType
	local guard = Stance.guard(weaponType)
	local walker = char:FindFirstChildOfClass("Humanoid")
	local walks = walker ~= nil and walker.MoveDirection.Magnitude > 0.05
	planted = math.clamp(planted + (if walks then -dt else dt) * 7, 0, 1)
	local armed = player:GetAttribute("Armed") and not player:GetAttribute("UIOpen") and not Low.trapped()
	if walker and walker.FloorMaterial ~= Enum.Material.Air and not (current and current.move.air) then
		airUsed = 0
	end
	local base: Rig.Pose?, loco = nil, 0
	local body = char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if rig and walker and body and walker.Health > 0 then
		local motion = player:GetAttribute("Motion")
		local goal, weight = mover:update(rig, {
			style = Stance.style(weaponType),
			guard = guard,
			way = body.CFrame:VectorToObjectSpace(walker.MoveDirection) * Vector3.new(1, 0, 1),
			speed = (body.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude,
			sprint = motion == "sprint",
			grounded = walker.FloorMaterial ~= Enum.Material.Air and (motion == "none" or motion == "sprint"),
			calm = os.clock() - lastFight > 3.5,
		}, dt)
		base, loco = goal, weight
	end
	local pressed = armed == true and attackKey:GetState() == true
	heldFor = if pressed then heldFor + dt else 0
	if not pressed then
		spent = false
	end
	local kit = Loadout.kit(raceNow(), held()) ~= nil or weaponType == "blade"
	-- with a kit holding the button keeps the combo going, the charged swing belongs to the old weapon combos
	local dead = walker == nil or walker.Health <= 0
	local aims = armed == true and not dead and held() ~= "" and aimKey:GetState() == true
	local striking = AimMode.busy()
	if (dead or not armed or HurtView.staggered()) and striking then
		AimMode.drop()
	end
	AimMode.want(aims and not Finishers.busy(), current == nil and charge == nil and wait() <= 0 and not airborne())
	AimMode.step(dt)
	if AimMode.busy() then
		-- a strike owns the body, holding only slows it down, so a roll can still end it
		char:SetAttribute("Attacking", AimMode.striking())
		char:SetAttribute("Burden", 0.5)
		queued, lastFight = false, os.clock()
	elseif striking and not current then
		char:SetAttribute("Attacking", false)
		char:SetAttribute("Burden", nil)
	end
	if not current and queued then
		if os.clock() > queuedTil then
			queued = false
		elseif wait() <= 0 then
			attack()
		end
	end
	local kept = waiting
	if not current and kept and wait() <= 0 then
		waiting = nil
		local name = equipped(kept.slot)
		if name and os.clock() <= kept.til then
			play(name)
		end
	end
	if
		kit
		and pressed
		and heldFor >= HOLD
		and not queued
		and not charge
		and not AimMode.busy()
		and not Finishers.busy()
		and not airborne()
	then
		if current then
			queued = true
		else
			attack()
		end
	end
	local wants = not kit
		and heldFor >= HOLD
		and not spent
		and not dead
		and not airborne()
		and not AimMode.busy()
		and (current ~= nil or wait() <= 0)
	if wants and not charge then
		tryCharge(char)
	end
	local winding = charge
	if winding then
		if not armed or not walker or walker.Health <= 0 or shieldKey:GetState() == true then
			dropCharge(char)
		elseif not pressed then
			charge = nil
			ChargeFx.stop()
			char:SetAttribute("Attacking", false)
			char:SetAttribute("Burden", nil)
			if winding.stage > 0 then
				play(poseName(winding.id), winding.stage)
			else
				attack()
			end
		elseif rig and body then
			winding.time += dt
			local hold = Swings.charges[string.gsub(winding.id, "_charge$", "")]
			local pose =
				Rig.sample(rig, hold, math.min(winding.time, hold.duration), winding.from or Rig.still(rig, guard))
			local at = body.CFrame * (pose.right * CFrame.new(0, 0, -hold.tip)).Position
			local stage = CombatRules.chargeStage(winding.id, winding.time)
			if stage > winding.stage then
				winding.stage = stage
				ChargeFx.reached(at, body.Position - Vector3.new(0, 2.8, 0), ENERGY, stage)
				Sfx.play(if stage >= 2 then "charge_two" else "charge_one")
				ShoulderCamera.kick(0.15 * stage)
			end
			local share = winding.time / winding.stages[2]
			ChargeFx.gather(at, ENERGY, stage, share, Rules[winding.id].bolt ~= nil)
			ChargeFx.meter(winding.time, winding.stages, stage, ENERGY)
			stance, lastFight = pose, os.clock()
			-- muscles start to shake when it is hard to hold
			local shown = table.clone(pose)
			local strain = 0.012 * stage
			shown.body = table.clone(pose.body)
			shown.body[1] += math.sin(os.clock() * 61) * strain
			shown.body[2] += math.sin(os.clock() * 47) * strain
			wear(
				Rig.solve(rig, if base then stepping(shown, base, planted) else shown),
				math.min(1, winding.time / 0.08)
			)
			return
		end
	end
	if not current then
		local spec = guardSpec()
		local key = shieldKey:GetState() == true
		if not key then
			guardSpent = false
		elseif shielding and spec and shieldTime >= spec.hold then
			guardSpent = true
		end
		local up = armed
			and not AimMode.busy()
			and key
			and spec ~= nil
			and not guardSpent
			-- a roll takes the guard down, and it comes back up behind it while the key is held
			and Traversal.owner() ~= "roll"
			and walker ~= nil
			and walker.Health > 0
		if up ~= shielding then
			shielding, shieldTime = up, 0
			shieldFrom = stance and Rig.settle(stance)
			-- when it was pressed, the server judges a perfect block by this (Rules/Guard)
			block:FireServer(up, workspace:GetServerTimeNow())
			char:SetAttribute("Attacking", up)
			char:SetAttribute("Burden", if up then 0.45 else nil)
			char:SetAttribute("Blocking", up)
			if up then
				Sfx.play("shield_up")
			end
		end
		if up and rig then
			shieldTime += dt
			local from = shieldFrom or Rig.still(rig, guard)
			local brace = Swings.braces[weaponType]
			local pose = if brace
				then Rig.sample(rig, brace, math.min(shieldTime, brace.duration), from)
				else Rig.still(rig, guard)
			stance, lastFight = pose, os.clock()
			local shown = if base then stepping(pose, base, planted) else pose
			wear(Rig.solve(rig, shown), math.min(1, shieldTime / 0.08))
			return
		end
		stance = nil
		if rig then
			local under = base or Rig.still(rig, guard)
			local pose = HurtView.pose(rig, guard) or AimMode.pose(rig, under, dt)
			if pose then
				stance = pose
				wear(Rig.solve(rig, if base and not AimMode.striking() then stepping(pose, base, planted) else pose), 1)
				return
			end
		end
		if rig and base and loco > 0 then
			stance = base
			wear(Rig.solve(rig, base), loco)
			Body6.ground(rig)
		end
		return
	end
	local move = current.move
	local root = char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local early = waiting
	if early and elapsed >= current.cancel then
		local name = equipped(early.slot)
		if os.clock() > early.til or not name then
			waiting = nil
		elseif play(name) then
			-- a move of a kit draws its first frame below, a frame nobody poses shows the bare body standing
			if not current or not current.cast then
				return
			end
		end
	end
	local cast = current.cast
	if cast then
		local going = Casts.step(cast, rig, worn, if loco > 0 then base else nil, planted, dt)
		elapsed, lastFight = cast.time, os.clock()
		if move.air and cast.hold <= 0 and not cast.over then
			hanging(root, move, cast.shown)
		end
		if elapsed >= current.free and char:GetAttribute("Burden") then
			char:SetAttribute("Burden", nil)
		end
		if queued and elapsed >= current.open then
			attack()
		elseif not going or (walker and walker.Health <= 0) then
			Casts.stop(cast)
			current = nil
			char:SetAttribute("Attacking", false)
			char:SetAttribute("Burden", nil)
			-- its last frame poses nothing any more
			if rig and base and loco > 0 then
				stance = base
				wear(Rig.solve(rig, base), loco)
				Body6.ground(rig)
			end
		end
		return
	end
	if freeze > 0 then
		freeze -= dt
	else
		elapsed += dt * pace
	end
	if move.air and freeze <= 0 then
		hanging(root, move, elapsed)
	end
	-- the weapon swing that is playing now, a plain attack only has the one
	local coming = current.parts[current.part + 1]
	if coming and elapsed >= coming.at then
		current.part += 1
		current.pushed, current.whoosh = 0, nil
		current.from = stance and Rig.settle(stance)
	end
	local part = current.parts[current.part]
	local swing, t = part.move, (elapsed - part.at) * part.speed
	local last = swing.hit
	if swing.keys[1].body then
		local strikes = CombatRules.strikes(moveId(swing.name))
		last = strikes[#strikes]
	end
	setTrail(
		t > swing.hit - (if move.fire then 0.16 else swing.trail or 0.1)
			and t < last + (if move.fire then 0.2 else swing.trail or 0.08)
	)
	-- a skill that already leaps or dashes is not pushed by the swing as well
	if
		swing.push
		and not move.leap
		and not move.dash
		and swing.push[current.pushed + 1]
		and t >= swing.push[current.pushed + 1][1]
	then
		current.pushed += 1
		root.AssemblyLinearVelocity += root.CFrame.LookVector * swing.push[current.pushed][2]
		if swing.burden and swing.burden <= 0.3 then
			SwingFx.step(root.CFrame, swing, ENERGY, 1)
		end
	end
	if stance and not current.whoosh and t >= swing.hit - 0.1 then
		current.whoosh = true
		Sfx.beat({ sound = "whoosh", pitch = swing.pitch }, {}, 0, swing.hit - t, 1)
		if swing.note then
			SwingFx.pluck(root.CFrame, swing, ENERGY, 1)
		end
	end
	if elapsed >= current.free and char:GetAttribute("Burden") then
		char:SetAttribute("Burden", nil)
	end
	if current.landed < #current.times and elapsed >= current.times[current.landed + 1] then
		current.landed += 1
		if move.dash and current.landed == 1 then
			afterImage(char)
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			params.FilterDescendantsInstances =
				{ char, workspace:FindFirstChild("Dummies") :: any, workspace:FindFirstChild("Mobs") :: any }
			local result = workspace:Raycast(root.Position, root.CFrame.LookVector * move.dash, params)
			local distance = if result and result.Instance.CanCollide
				then math.max(result.Distance - 2, 0)
				else move.dash
			root.CFrame += root.CFrame.LookVector * distance
		end
		if move.lunge and current.landed == 1 then
			root.AssemblyLinearVelocity += root.CFrame.LookVector * move.lunge
		end
		impact(move, root, current.landed, current.stage)
	end
	if move.keys[1].body then
		if rig then
			-- the next click is already in, so the body starts towards it while this swing runs out
			local done = current.times[#current.times]
			if
				queued
				and not wants
				and not link
				and not airborne()
				and elapsed > done + (current.open - done) * 0.3
			then
				begin(Moves[(upcoming())], math.max(0, current.open - elapsed))
			end
			local pose: Rig.Pose
			if link and link.move ~= move then
				pose = linked(link.entry, dt)
			else
				pose = linked(Rig.sample(rig, swing, t, current.from or Rig.still(rig, guard)), dt)
			end
			stance = pose
			current.blend = math.min(1, current.blend + dt / 0.08)
			local w = math.min(current.blend, math.clamp((move.duration - elapsed) / 0.16, 0, 1))
			-- light swings let the legs keep walking
			local own = if swing.rides
					or move.air
					or (move.burden and move.burden < 0.5)
					or guard == Swings.guards.claws
				then 1
				else 0.15 + 0.85 * planted
			local shown = pose
			if base and loco > 0 then
				local over = w + (1 - w) * (1 - loco)
				shown = Rig.blend(base, if own < 1 then stepping(pose, base, own) else pose, over)
				w += (1 - w) * loco
			end
			wear(Rig.solve(rig, shown), w)
		end
	end
	local w = math.min(1, elapsed / 0.07, math.max(0, move.duration - elapsed) / 0.14)
	for _, name in if move.keys[1].body then {} else JOINTS do
		local joint = char:FindFirstChild(name, true)
		if joint and (joint:IsA("AnimationConstraint") or joint:IsA("Motor6D")) then
			local j = joint :: any
			local goal = sample(move, elapsed, name)
			if name == "Root" then
				goal = rootMotion(move, elapsed)
				-- full turns must not be blended or they unwind the long way
				j.Transform = goal
			else
				if name == "RightWrist" and not move.wrist then
					goal =
						CFrame.Angles(math.rad(math.sin(math.clamp((elapsed - move.hit) * 12, -1.5, 1.5)) * 35), 0, 0)
				end
				j.Transform = j.Transform:Lerp(goal, w)
			end
		end
	end
	if queued and not wants and elapsed >= current.open then
		late = math.min(elapsed - current.open, 0.05)
		attack()
	elseif elapsed >= move.duration then
		current, link = nil, nil
		char:SetAttribute("Attacking", false)
		char:SetAttribute("Burden", nil)
		setTrail(false)
		Fx.lightBlade(char, false)
	end
end

RunService.PreSimulation:Connect(function(dt: number)
	frame(dt)
	-- a tap does not stop a swing, but it shows on the body that swings
	if rig and current then
		HurtView.bend(rig)
	end
end)

ShoulderCamera.start()
HitReact.start()
HurtView.start()
ComboView.start()
FxWarm.start()
AimMode.race = raceNow
AimMode.weapon = function(): string
	local item = Items[held()]
	return item and item.weaponType or ""
end
AimMode.landed = function(model: Model, kind: string)
	local strength: Impact.Strength = if kind == "strike" then "finisher" else "heavy"
	local way = Aim.WAYS[kind]
	touch(model, strength, way.react, Impact.stop(strength), 0)
	thud(strength)
	ShoulderCamera.trauma(Impact.FEEL[strength].trauma)
end
AimMode.start()
HurtView.onHit(function(blow)
	ComboView.reset()
	-- your own swing stands with you
	if current then
		freeze = math.max(freeze, blow.stop)
	end
	local char = player.Character
	-- a heavy blow takes the body away, whatever it was doing
	if char and blow.heavy and HurtView.staggered() then
		letGo(char)
	end
end)

Net.event("Deflect").OnClientEvent:Connect(DamageNumbers.refuse)

hitFx.OnClientEvent:Connect(
	function(
		position: Vector3,
		damage: number,
		attacker: number,
		kind: string?,
		model: Instance?,
		crit: boolean?,
		react: string?,
		plain: boolean?
	)
		if kind == "mend" then
			-- your own heal is drawn when your swing lands, an ally's heal reaches you from the server
			local healed = model and model:FindFirstChild("HumanoidRootPart")
			if healed and healed:IsA("BasePart") and not (attacker == player.UserId and model == player.Character) then
				SkillForms.mend(healed)
			end
			return
		end
		if kind == "burn" then
			Fx.lick(position)
			DamageNumbers.over(position, damage, kind, model)
			return
		end
		local element = kind and string.match(kind, "^tick_(.+)$")
		if element then
			SkillForms.tick(position, element)
			DamageNumbers.over(position, damage, element, model)
			return
		end
		if attacker == player.UserId then
			ComboView.hit(damage)
		end
		if attacker == player.UserId and model and os.clock() - (shown[model] or -math.huge) < 0.6 then
			-- this blow was already drawn when it landed on this screen
			DamageNumbers.show(position, damage, kind, model, true, crit)
			return
		end
		local by = Players:GetPlayerByUserId(attacker)
		local body = by and by.Character
		local from = if body then body:GetPivot().Position else position
		local strength: Impact.Strength = if react ~= "light" or crit then "heavy" else "light"
		if model and model:IsA("Model") then
			HitReact.play(model, react, from, Impact.stop(strength))
		end
		if attacker == player.UserId and not (current and current.cast) then
			-- heavier weapons bite for longer
			local rule = current and Rules[moveId(current.move.name)]
			-- something thrown lands while the next swing is already going
			freeze = if current and not (rule and rule.bolt) then current.move.stop or 0.07 else 0
			ShoulderCamera.kick(0.3)
		end
		local flying = thrown
		if attacker == player.UserId and flying and os.clock() < flying.til then
			thrown = nil
			if current and current.cast then
				Casts.bite(current.cast, flying.stop)
			end
			ShoulderCamera.trauma(Impact.FEEL[strength].trauma)
		end
		if attacker == player.UserId then
			thud(strength, plain)
		else
			local voice = by and (if plain then voiceOf(by) else by:GetAttribute("Race") :: string?)
			Sfx.play(`hit_{strength}`, { at = position, race = voice })
		end
		local race = by and by:GetAttribute("Race") :: string?
		if model then
			ContactFx.play(model, body, from, race, strength, attacker ~= player.UserId, plain)
		elseif not plain then
			Casts.impact(race, position, from, strength ~= "light")
		end
		DamageNumbers.show(position, damage, kind, model, attacker == player.UserId, crit)
	end
)

local SPARK = Color3.fromRGB(255, 180, 70)
Net.event("Blocked").OnClientEvent:Connect(function(from: Vector3, perfect: boolean)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local way = (from - root.Position) * Vector3.new(1, 0, 1)
	way = if way.Magnitude > 0.1 then way.Unit else root.CFrame.LookVector
	local at = root.Position + way * 2.2 + Vector3.new(0, 0.5, 0)
	DamageNumbers.word(at + Vector3.new(0, 2, 0), if perfect then "Perfect!" else "Block", "block", perfect)
	Sfx.play(if perfect then "block_perfect" else "block")
	-- steel on steel: thin streaks thrown back off the guard, never the burst a wound gets
	local back = CFrame.lookAt(at, at + way)
	for i = 1, if perfect then 5 else 2 do
		local turn = CFrame.Angles(math.rad((i % 3) * 28 - 14), math.rad((i - 3) * 30), 0)
		Fx.streaks(back * turn, SPARK, if perfect then 6 else 4, if perfect then 6 else 3.5)
	end
	sparks(at, SPARK, if perfect then 14 else 6, 30)
	local shove = if perfect then 0 else 22
	root.AssemblyLinearVelocity -= way * shove
	ShoulderCamera.kick(if perfect then 1.4 else 0.6)
	if perfect then
		-- the hard stop: the attacker freezes where the guard caught it, then is thrown off by the server
		MobView.halt(from, 0.16)
		Fx.halo(back, 3.2, 0.45, SPARK, 0.26, 1.2)
		Fx.flare(at, SPARK, 6, 0.14)
	end
end)

local fires: { [Instance]: { Instance } } = {}
local function burning(model: Instance)
	if model:IsA("Model") and not fires[model] then
		fires[model] = Fx.burn(model)
	end
end
CollectionService:GetInstanceAddedSignal("Burning"):Connect(burning)
CollectionService:GetInstanceRemovedSignal("Burning"):Connect(function(model)
	for _, d in fires[model] or {} do
		d:Destroy()
	end
	fires[model] = nil
end)
for _, model in CollectionService:GetTagged("Burning") do
	burning(model)
end

local slots: { { key: string, names: { any } } } = {}
for _, key in { "Attack", "Block", "Aim", "Q", "E", "R", "C", "X" } do
	local action = context:FindFirstChild(key)
	if action and action:IsA("InputAction") then
		SkillBar.bind(key, action)
	end
	table.insert(slots, { key = key, names = {} })
end

RunService.PreRender:Connect(function()
	local now = os.clock()
	for _, slot in slots do
		local remaining, total = 0, 1
		local shared = "key " .. slot.key
		if (ready[shared] or 0) > now then
			remaining, total = ready[shared] - now, waits[shared] or 1
		end
		for _, name in slot.names do
			local left = (ready[name] or 0) - now
			if left > remaining then
				remaining, total = left, waits[name] or 1
			end
		end
		-- a key you cannot pay for is as dark as one that is still cooling down
		local id = slot.names[1] and moveId(slot.names[1])
		local rule = id and Rules[id]
		local poor = rule ~= nil
			and rule.mana ~= nil
			and (
				(player:GetAttribute("Mana") or 100) < rule.mana * (1 + bonus("manaCost", id :: string))
				or (player:GetAttribute("Stamina") or 100)
					< (rule.stamina or 0) * Stamina.effort((player:GetAttribute("Tireless") or 0) :: number)
			)
		SkillBar.update(slot.key, remaining, total, not poor)
	end
end)

Net.event("ProfileChanged").OnClientEvent:Connect(function(data: { character: Progression.Profile })
	profile = data.character
	local race = Races[data.character.race]
	local glow = race and race.glow
	ENERGY = if glow then Color3.fromRGB(glow[1], glow[2], glow[3]) else VIOLET
	local weapon = Items[held()]
	SkillBar.set("Attack", { name = "Attack", icon = (weapon and weapon.weaponType) or "blade" })
	SkillBar.set("Block", if guardSpec() then { name = "Block", icon = "shield" } else nil)
	SkillBar.set("Aim", if AimMode.ready() then { name = "Aim", icon = "aim" } else nil)
	SkillBar.loadout(raceNow(), held(), data.character.skills, data.character.level)
	for _, slot in slots do
		if slot.key == "Attack" then
			slot.names = {}
			for _, id in Loadout.combo(raceNow(), held()) do
				table.insert(slot.names, poseName(id))
			end
		elseif slot.key ~= "Block" and slot.key ~= "Aim" then
			slot.names = { equipped(slot.key) }
		end
	end
end)
Net.event("Ready"):FireServer()
