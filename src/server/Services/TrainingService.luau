--!strict
-- the training of Features.TrainingMode (Rules/Training, Data/Trainings): OpeningService hands a new player over, he is
-- brought to one of his own people in his homeland, learns his weapon on a partner nobody else can touch, and comes
-- back to Pip. Everything of the opening is in his save before he leaves, and every way out of here ends in home(), so
-- nobody can be stranded or sent twice. In the lab workspace.LabTraining = true plays it on open ground
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage.Shared
local Features = require(Shared.Features)
local Items = require(Shared.Data.Items)
local Map = require(Shared.Data.MapLayout)
local Mobs = require(Shared.Data.Mobs)
local Trainings = require(Shared.Data.Trainings)
local Net = require(Shared.Net)
local Guard = require(Shared.Rules.Guard)
local Inventory = require(Shared.Rules.Inventory)
local RateLimit = require(Shared.Rules.RateLimit)
local Stand = require(Shared.Rules.Stand)
local Stats = require(Shared.Rules.Stats)
local Training = require(Shared.Rules.Training)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local DodgeService = require(script.Parent.DodgeService)
local MoveGuard = require(script.Parent.MoveGuard)
local NpcRigService = require(script.Parent.NpcRigService)
local PlayerData = require(script.Parent.PlayerDataService)
local Walls = require(script.Parent.Walls)

local TrainingService = {}

local FLAT = Vector3.new(1, 0, 1)
-- the open ground of the lab, and where its trainer stands from there
local LAB_AT, LAB_TRAINER = Vector3.new(-120, 0, -60), Vector3.new(0, 0, -11)
-- studs from the middle of the yard toward the trainer: the partner, and away from him: the player
local PARTNER, STUDENT = 3, 2.5
-- how he moves who only stands there
local CALM = { walk = 2, hold = 6 }
-- beside Pip
local BESIDE = 6
-- less than any skill costs, more than anything else could take
local CAST = 5
-- a skill has this many seconds to reach the partner
local REACHES = 3
local EVERY = 0.1

export type Plan = {
	data: Trainings.Training,
	-- where he learns, on the floor, and the way from there to the trainer
	yard: Vector3,
	way: Vector3,
	-- where he stood before, on the floor
	from: Vector3,
	-- where the stand-in is put when the trainer himself is too far away
	double: Vector3?,
	lab: boolean,
}
type Ending = "learned" | "skipped" | "fell" | "walked off" | "left"
type Visit = {
	plan: Plan,
	char: Model,
	model: Model?,
	foe: Humanoid?,
	skip: boolean,
	ashore: boolean,
	-- how often the thing of this lesson was done
	lesson: Training.Lesson?,
	done: number,
	rolled: number,
	cast: number,
	-- since when he is too far away
	away: number?,
}

local remote: RemoteEvent
-- handed in by the server script, only a place with combat has one
local MobService: any
local visits: { [Player]: Visit } = {}
local requests: { [Player]: { number } } = {}
-- the yard of a race stays where it is
local yards: { [string]: Vector3 } = {}
-- how many are taught by each stand-in right now
local PEOPLE = "TrainingPeople"
local doubles: { [string]: number } = {}

local function body(player: Player): (Model?, BasePart?, Humanoid?)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if player.Parent == Players and char and root and hum and hum.Health > 0 then
		return char, root, hum
	end
	return nil, nil, nil
end

---------------------------------------------------------------- where

local world: Training.World = {
	floor = function(x, y, z)
		return Walls.floor(Vector3.new(x, y, z))
	end,
	wet = function(x, y, z)
		return Walls.wet(Vector3.new(x, y, z))
	end,
	room = function(x, y, z, dx, dz, distance)
		return Walls.room(Vector3.new(x, y + 3, z), Vector3.new(dx, 0, dz), distance, 1)
	end,
	open = function(x, y, z)
		return Walls.hit(Vector3.new(x, y + 1, z), Vector3.new(x, y + 15, z)) == nil
	end,
	sees = function(from, to)
		return Walls.hit(Vector3.new(from.x, from.y + 4, from.z), Vector3.new(to.x, to.y + 4, to.z)) == nil
	end,
}

local function yardOf(race: string, data: Trainings.Training, trainer: Vector3): Vector3?
	local ready = yards[race]
	if ready then
		return ready
	end
	local people = workspace:FindFirstChild("Npcs")
	local person = people and people:FindFirstChild(data.trainer)
	local torso = person and person:FindFirstChild("HumanoidRootPart") :: BasePart?
	local faces = if torso then torso.CFrame.LookVector else nil
	local points: { Training.Point } = {
		{
			at = { x = trainer.X, y = trainer.Y, z = trainer.Z },
			on = false,
			look = if faces then { x = faces.X, z = faces.Z } else nil,
		},
	}
	for _, yard in data.yards do
		table.insert(points, { at = { x = yard[1], y = yard[2], z = yard[3] }, on = true })
	end
	for _, dock in Map.docks do
		if dock.id == data.dock then
			table.insert(points, { at = { x = dock.x, y = dock.y, z = dock.z }, on = true })
		end
	end
	local spot = Training.spot(world, points)
	if not spot then
		return nil
	end
	yards[race] = Vector3.new(spot.x, spot.y, spot.z)
	return yards[race]
end

local function doubleOf(yard: Vector3, trainer: Vector3): Vector3?
	local line = (trainer - yard) * FLAT
	if line.Magnitude <= Training.LONELY then
		return nil
	end
	local spot = Training.stand(world, { x = yard.X, y = yard.Y, z = yard.Z }, { x = line.X, z = line.Z })
	return if spot then Vector3.new(spot.x, spot.y, spot.z) else nil
end

local function clearDouble(id: string)
	local folder = workspace:FindFirstChild(PEOPLE)
	local model = folder and folder:FindFirstChild(id)
	while model do
		model:Destroy()
		model = (folder :: Instance):FindFirstChild(id)
	end
end

-- the same person once more, for as long as somebody is taught there. The real one stays at his post
local function callDouble(plan: Plan)
	local id, at = plan.data.trainer, plan.double
	local folder = workspace:FindFirstChild(PEOPLE)
	if not at or not folder then
		return
	end
	doubles[id] = (doubles[id] or 0) + 1
	if doubles[id] > 1 then
		return
	end
	task.spawn(function()
		local face = Vector3.new(plan.yard.X, at.Y, plan.yard.Z)
		local ok, problem = pcall(NpcRigService.lab, id, CFrame.lookAt(at, face), "stand", "trainer", folder)
		if not ok then
			warn(`TrainingService: {problem}`)
		end
		local model = folder:FindFirstChild(id)
		local prompt = model and model:FindFirstChild("TalkPrompt", true)
		if prompt then
			prompt:Destroy()
		end
		-- building takes a moment, everybody may have left meanwhile
		if doubles[id] == 0 then
			clearDouble(id)
		end
	end)
end

local function dropDouble(plan: Plan)
	local id = plan.data.trainer
	if plan.double and doubles[id] then
		doubles[id] = math.max(doubles[id] - 1, 0)
		if doubles[id] == 0 then
			clearDouble(id)
		end
	end
end

-- everything that has to be there before he is taken anywhere. Nothing: he stays, and the game goes on without it
function TrainingService.plan(player: Player, lab: boolean, asked: string?): Plan?
	if not Features.TrainingMode or not MobService or visits[player] then
		return nil
	end
	local profile = PlayerData.get(player)
	local char, root, hum = body(player)
	local race = asked or (profile and profile.race) or ""
	local data = Trainings[race]
	if not profile or profile.weapon.id == "" or not data or not char or not root or not hum then
		return nil
	end
	local from = root.Position - Vector3.new(0, Stand.of(hum, root), 0)
	local trainer, yard: Vector3?
	if lab then
		yard = Vector3.new(LAB_AT.X, Walls.floor(LAB_AT) or 0, LAB_AT.Z)
		trainer = yard + LAB_TRAINER
	else
		trainer = NpcRigService.position(data.trainer)
		if not trainer then
			warn(`TrainingService: {data.trainer} is not in this place, no training for {race}`)
			return nil
		end
		yard = yardOf(race, data, trainer)
	end
	if not yard or not trainer then
		warn(`TrainingService: no clear ground for {race} near {data.trainer}`)
		return nil
	end
	local double = if lab then nil else doubleOf(yard, trainer)
	local line = ((double or trainer) - yard) * FLAT
	return {
		double = double,
		data = data,
		yard = yard,
		way = if line.Magnitude > 0.1 then line.Unit else Vector3.new(0, 0, -1),
		from = from,
		lab = lab,
	}
end

-- a free place beside Pip and the way to look at him, else where he came from
local function beside(plan: Plan): (Vector3, Vector3)
	local pip = if plan.lab then nil else NpcRigService.position("guide")
	for i = 0, if pip then 7 else -1 do
		local at = pip :: Vector3
		local way = Vector3.new(math.cos(i * math.pi / 4), 0, math.sin(i * math.pi / 4))
		local floor = Walls.floor(at + way * BESIDE)
		if
			floor
			and math.abs(floor - at.Y) < 2
			and Walls.room(at + Vector3.new(0, 3, 0), way, BESIDE + 1, 1) > BESIDE + 0.9
			and not Walls.wet(at + way * BESIDE)
		then
			return Vector3.new(at.X, floor, at.Z) + way * BESIDE, -way
		end
	end
	return plan.from, plan.way
end

---------------------------------------------------------------- there and back

-- puts him down on this floor behind a dark screen and lets go of him when his machine has the ground, or after a while.
-- False when he fell or left on the way
local function travel(player: Player, visit: Visit, feet: Vector3, way: Vector3, place: string): boolean
	remote:FireClient(player, "dark", place)
	task.wait(Training.FADE)
	local char, root, hum = body(player)
	if not char or not root or not hum then
		return false
	end
	local function aboard(): boolean
		return player.Parent == Players and player.Character == char and hum.Health > 0
	end
	local shield = Instance.new("ForceField")
	shield.Name, shield.Visible = "TrainingShield", false
	shield.Parent = char
	local ok, problem = pcall(function()
		hum.Sit = false
		root.Anchored = true
		local loaded, why = pcall(player.RequestStreamAroundAsync, player, feet, Training.LOAD)
		if not loaded then
			warn("TrainingService: streaming failed:", why)
		end
		if not aboard() then
			return
		end
		local at = feet + Vector3.new(0, Stand.of(hum, root), 0)
		char:PivotTo(CFrame.lookAt(at, at + way))
		visit.ashore = false
		remote:FireClient(player, "land", feet, way)
		local til = os.clock() + Training.HOLD
		while not visit.ashore and os.clock() < til and aboard() do
			task.wait(EVERY)
		end
	end)
	if not ok then
		warn(`TrainingService: {problem}`)
	end
	-- whatever happened, nobody stays nailed to the air
	root.AssemblyLinearVelocity = Vector3.zero
	root.Anchored = false
	shield:Destroy()
	if aboard() then
		MoveGuard.allow(player)
	end
	return ok and aboard()
end

local function dismiss(visit: Visit)
	local model = visit.model
	visit.model, visit.foe = nil, nil
	if model then
		MobService.remove(model)
	end
end

local function home(player: Player, visit: Visit)
	pcall(dismiss, visit)
	player:SetAttribute(Training.ATTRIBUTE, "home")
	remote:FireClient(player, "off")
	for _ = 1, 3 do
		local til = os.clock() + Training.BODY
		local char, _, hum = body(player)
		-- the ferry has him as long as its shield is on him, and puts him down itself
		while player.Parent == Players and os.clock() < til and (not char or char:FindFirstChild("FerryShield")) do
			task.wait(0.25)
			char, _, hum = body(player)
		end
		if player.Parent ~= Players then
			return
		end
		if char and char ~= visit.char then
			visit.char = char
			task.wait(Training.SETTLE)
		end
		local feet, way = beside(visit.plan)
		if travel(player, visit, feet, way, if visit.plan.lab then "" else "Aster") then
			if hum then
				hum.Health = hum.MaxHealth
			end
			break
		end
	end
	if player.Parent == Players then
		remote:FireClient(player, "light")
	end
end

---------------------------------------------------------------- the lessons

local function ended(player: Player, visit: Visit): Ending?
	if player.Parent ~= Players then
		return "left"
	elseif visit.skip then
		return "skipped"
	end
	local char, root = body(player)
	if char ~= visit.char or not root then
		return "fell"
	end
	if ((root.Position - visit.plan.yard) * FLAT).Magnitude < Training.FAR then
		visit.away = nil
		return nil
	end
	visit.away = visit.away or os.clock()
	return if os.clock() - (visit.away :: number) >= Training.GONE then "walked off" else nil
end

local function pause(player: Player, visit: Visit, seconds: number): Ending?
	local til = os.clock() + seconds
	while os.clock() < til do
		local over = ended(player, visit)
		if over then
			return over
		end
		task.wait(EVERY)
	end
	return ended(player, visit)
end

local function say(player: Player, visit: Visit, line: string)
	remote:FireClient(player, "say", `{visit.plan.data.called}: "{line}"`, Training.LINE)
end

-- a blow of the partner has just landed, wherever the player was
local function blow(player: Player, visit: Visit)
	if visit.lesson ~= "defend" then
		return
	end
	local char, root, hum = body(player)
	local profile = PlayerData.get(player)
	local weapon = profile and Items[profile.weapon.id]
	local spec = weapon and Guard.of(weapon.weaponType)
	local at = visit.model and MobService.position(visit.model)
	if not char or not root or not hum or not at then
		return
	end
	local landed, health = workspace:GetServerTimeNow(), hum.Health
	local sinceRoll = os.clock() - visit.rolled
	local line = (at - root.Position) * FLAT
	local ahead = line.Magnitude < 0.1 or line.Unit:Dot(root.CFrame.LookVector) >= (if spec then spec.front else 1)
	-- the press may still be on its way here, and the damage waits for it as well
	task.delay(Guard.CLAMP + 0.05, function()
		if visit.lesson ~= "defend" or visits[player] ~= visit then
			return
		end
		local guarded = spec ~= nil
			and ahead
			and Guard.judge(spec, {
					from = player:GetAttribute("BlockFrom") :: number?,
					since = player:GetAttribute("BlockSince") :: number?,
					till = player:GetAttribute("BlockTill") :: number?,
					dull = player:GetAttribute("BlockDull") == true,
				}, landed)
				~= nil
		local hurt = hum.Health < health - 0.5
		if Training.met(line.Magnitude, guarded, if hurt then math.huge else sinceRoll) then
			visit.done += 1
		end
	end)
end

-- a road cutter in all he does, so every client draws him. A calm one never strikes
local function partner(player: Player, visit: Visit, lively: boolean)
	dismiss(visit)
	local plan = visit.plan
	local profile = PlayerData.get(player)
	local bout = plan.data.bout
	local data = table.clone(Mobs.road_cutter) :: any
	local weapon = profile and Items[profile.weapon.id]
	local attack = Stats.ATTACK[weapon and weapon.tier or "wood"] or Stats.ATTACK.wood
	data.name = "Training Partner"
	data.health = Training.health(if profile then profile.level else 1, attack, bout.seconds)
	data.sight, data.keep, data.leash = 90, 90, 90
	data.duel = table.clone(data.duel)
	data.duel.breath = bout.breath
	data.duel.guard = table.clone(data.duel.guard)
	data.duel.guard.near = 0
	if lively then
		-- MobService reads the damage at the moment a blow lands and at no other time. That is the only word of it a
		-- service outside gets, so it is not kept as a number
		local damage = data.damage * bout.damage
		data.damage = nil
		setmetatable(data, {
			__index = function(_, key)
				if key == "damage" then
					blow(player, visit)
					return damage
				end
				return nil
			end,
		})
	else
		data.walk, data.hold = CALM.walk, CALM.hold
		data.attacks = table.clone(data.attacks)
		for id, one in data.attacks do
			local never = table.clone(one)
			never.from, never.to = 1e6, 1e6
			data.attacks[id] = never
		end
	end
	local model = MobService.duel(player, "road_cutter", plan.yard + plan.way * PARTNER, data)
	local foe = model:FindFirstChildOfClass("Humanoid") :: Humanoid
	visit.model, visit.foe = model, foe
	-- no red cape of a robber, and client/Training.client gives his sword the look of wood
	model:SetAttribute("Hide", "Mantle")
	local last = foe.Health
	foe.HealthChanged:Connect(function(health)
		local struck = health < last
		last = health
		if not struck or visit.foe ~= foe then
			return
		end
		local cast = visit.lesson == "skill" and os.clock() - visit.cast < REACHES
		if visit.lesson == "combo" or cast then
			visit.done += 1
		end
		if health <= foe.MaxHealth * Training.YIELD and health > 0 then
			if visit.lesson == "bout" then
				visit.done += 1
			else
				foe.Health = foe.MaxHealth
			end
		end
	end)
	MobService.act(model, plan.yard - plan.way * STUDENT, 0.9)
end

local function lineOf(data: Trainings.Training, lesson: Training.Lesson): string
	return if lesson == "skill"
		then data.skill.line
		elseif lesson == "defend" then data.defend.line
		elseif lesson == "bout" then data.bout.line
		else data.hello[2]
end

local function teach(player: Player, visit: Visit, lesson: Training.Lesson): Ending?
	local data = visit.plan.data
	if lesson == "combo" or lesson == "defend" then
		partner(player, visit, lesson == "defend")
	elseif visit.foe then
		visit.foe.Health = visit.foe.MaxHealth
	end
	if lesson ~= "combo" then
		say(player, visit, lineOf(data, lesson))
	end
	visit.done, visit.lesson, visit.cast = 0, lesson, -math.huge
	player:SetAttribute(Training.ATTRIBUTE, lesson)
	local began = os.clock()
	local moved, told = began, -1
	while true do
		local over = ended(player, visit)
		if over then
			return over
		end
		if visit.done ~= told then
			told, moved = visit.done, os.clock()
			if told < Training.NEED[lesson] then
				remote:FireClient(player, "step", lesson, told)
			end
		elseif os.clock() - moved >= Training.HINT then
			moved = os.clock()
			say(player, visit, lineOf(data, lesson))
		end
		local stands = Training.stands(lesson, visit.done, os.clock() - began)
		if stands then
			visit.lesson = nil
			remote:FireClient(player, stands, lesson)
			if lesson == "skill" or lesson == "bout" then
				dismiss(visit)
			end
			return pause(player, visit, Training.REST)
		end
		task.wait(EVERY)
	end
end

local function lessons(player: Player, visit: Visit): Ending
	local plan = visit.plan
	if not travel(player, visit, plan.yard - plan.way * STUDENT, plan.way, plan.data.place) then
		return if player.Parent == Players then "fell" else "left"
	end
	AnalyticsLog.step(player, "training start")
	player:SetAttribute(Training.ATTRIBUTE, "hello")
	remote:FireClient(player, "here")
	for _, line in plan.data.hello do
		say(player, visit, line)
	end
	local over = pause(player, visit, Training.HELLO)
	local lesson = Training.next(nil)
	while lesson and not over do
		over = teach(player, visit, lesson)
		lesson = Training.next(lesson)
	end
	if over then
		return over
	end
	-- what he was given is his at once, also when he leaves now
	local profile = PlayerData.get(player)
	if profile and not plan.lab then
		Inventory.add(profile, Training.PRIZE, Training.PRIZES)
		PlayerData.changed(player)
	end
	AnalyticsLog.step(player, "training done")
	say(player, visit, plan.data.farewell)
	pause(player, visit, Training.LINE)
	return "learned"
end

-- returns when he is back
function TrainingService.run(player: Player, plan: Plan)
	local char = player.Character
	if visits[player] or not char then
		return
	end
	local visit: Visit = {
		plan = plan,
		char = char,
		model = nil,
		foe = nil,
		skip = false,
		ashore = false,
		lesson = nil,
		done = 0,
		rolled = -math.huge,
		cast = -math.huge,
		away = nil,
	}
	visits[player] = visit
	callDouble(plan)
	player:SetAttribute(Training.ATTRIBUTE, "away")
	local mana = (player:GetAttribute("Mana") or 0) :: number
	-- at his level there is one skill, and nothing else costs mana
	local watch = player:GetAttributeChangedSignal("Mana"):Connect(function()
		local now = (player:GetAttribute("Mana") or 0) :: number
		if visit.lesson == "skill" and mana - now >= CAST then
			visit.cast = os.clock()
			if not plan.data.skill.strikes then
				visit.done += 1
			end
		end
		mana = now
	end)
	local began = os.clock()
	local ok, how = pcall(lessons, player, visit)
	if not ok then
		warn(`TrainingService: {how}`)
	end
	watch:Disconnect()
	visit.lesson = nil
	if player.Parent == Players then
		AnalyticsLog.event(
			player,
			"Training over",
			math.floor(os.clock() - began),
			{ "End - " .. (if ok then how :: string else "error") }
		)
	end
	local back, problem = pcall(home, player, visit)
	dropDouble(plan)
	if not back then
		warn(`TrainingService: {problem}`)
		if player.Parent == Players then
			remote:FireClient(player, "light")
		end
	end
	visits[player] = nil
	if player.Parent == Players then
		player:SetAttribute(Training.ATTRIBUTE, nil)
	end
end

---------------------------------------------------------------- the lab

local function play(player: Player)
	local plan = TrainingService.plan(player, true)
	if not plan then
		warn("TrainingService: choose a race and take its weapon first")
		return
	end
	local folder = workspace:FindFirstChild("Npcs")
	local standing = folder and folder:FindFirstChild(plan.data.trainer)
	if folder and folder:IsA("Folder") and not standing then
		local at = plan.yard + LAB_TRAINER
		task.spawn(NpcRigService.lab, plan.data.trainer, CFrame.lookAt(at, plan.yard), nil, "trainer", folder)
	end
	TrainingService.run(player, plan)
end

-- where every race would be taught, and what is wrong with it. Changes nothing
local function survey()
	for race, data in Trainings do
		local trainer = NpcRigService.position(data.trainer)
		local yard = trainer and yardOf(race, data, trainer)
		if trainer and yard then
			local far, double = (yard - trainer).Magnitude // 1, doubleOf(yard, trainer)
			print(`training {race}: {data.trainer} at {trainer}, yard {yard}, {far} studs, stand-in {double}`)
		else
			warn(`training {race}: {if trainer then "no clear ground near" else "nobody called"} {data.trainer}`)
		end
	end
end

function TrainingService.start(mobs: any)
	MobService = mobs
	remote = Net.event(Training.REMOTE)
	local people = Instance.new("Folder")
	people.Name = PEOPLE
	people.Parent = workspace
	remote.OnServerEvent:Connect(function(player: Player, what: unknown)
		local visit = visits[player]
		local times = requests[player] or {}
		requests[player] = times
		if not visit or not RateLimit.allow(times, os.clock(), Training.LIMIT, Training.WINDOW) then
			return
		end
		if what == Training.SKIP then
			visit.skip = true
		elseif what == Training.ASHORE then
			visit.ashore = true
		end
	end)
	DodgeService.onRoll(function(player)
		local visit = visits[player]
		if visit then
			visit.rolled = os.clock()
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		visits[player], requests[player] = nil, nil
	end)
	if Features.Lab then
		local function look()
			if workspace:GetAttribute("LabTraining") == true then
				for _, player in Players:GetPlayers() do
					task.spawn(play, player)
				end
			end
		end
		workspace:GetAttributeChangedSignal("LabTraining"):Connect(look)
		look()
	elseif RunService:IsStudio() then
		-- the whole trip in the real homelands: workspace.TrainRace = "undra" on the server
		workspace:GetAttributeChangedSignal("TrainRace"):Connect(function()
			local race = workspace:GetAttribute("TrainRace")
			if race == "all" then
				survey()
				return
			end
			for _, player in Players:GetPlayers() do
				local plan = if type(race) == "string" then TrainingService.plan(player, false, race) else nil
				if plan then
					task.spawn(TrainingService.run, player, plan)
				end
			end
		end)
	end
end

return TrainingService
