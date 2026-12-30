--!strict
-- the opening of Features.OpeningMode: whoever has just chosen a race stands before the tower gate, something strikes it
-- from inside and one road cutter who fled it turns on him. When he falls the gate opens a hand's width (client), and
-- the first job is his. Each player has a runner of his own. In the lab workspace.LabOpening plays it on a stand-in gate
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Features = require(Shared.Features)
local Items = require(Shared.Data.Items)
local Mobs = require(Shared.Data.Mobs)
local TowerGate = require(Shared.Data.TowerGate)
local Net = require(Shared.Net)
local Balance = require(Shared.Rules.Balance)
local Inventory = require(Shared.Rules.Inventory)
local Opening = require(Shared.Rules.Opening)
local Quest = require(Shared.Rules.Quest)
local Stand = require(Shared.Rules.Stand)
local Stats = require(Shared.Rules.Stats)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local MoveGuard = require(script.Parent.MoveGuard)
local PlayerData = require(script.Parent.PlayerDataService)
local Walls = require(script.Parent.Walls)

local OpeningService = {}

-- studs in front of the gate: where the player is put, and where the runner leaves it
local STAND = 20
-- where the runner is thrown out: just in front of the doors, at the gap of the leaf that jerks open
local DOOR = { lab = 2, main = 5 }
local LAB_AT = Vector3.new(-120, 0, 90)

local remote: RemoteEvent
local running: { [Player]: boolean } = {}
-- handed in by the server script, only a place with combat has one
local MobService: any
-- the same: Services/TrainingService with Features.TrainingMode
local TrainingService: any
local skipped: { [Player]: boolean } = {}

-- a frame as Data/TowerGate has it: at the foot of the gate, looking out of its front
local function gateOf(lab: boolean): CFrame?
	if lab then
		return workspace:GetAttribute("LabOpeningGate") :: CFrame?
	end
	local model = workspace:FindFirstChild("TowerGate")
	if not model or not model:FindFirstChild("TowerGate") then
		return nil
	end
	local at = TowerGate.at
	return CFrame.new(at[1], at[2], at[3]) * CFrame.Angles(0, math.rad(TowerGate.yaw), 0)
end

-- two doors and nothing else, on the open ground of the lab
local function standIn()
	if workspace:FindFirstChild("LabOpeningGate") then
		return
	end
	local floor = Walls.floor(LAB_AT + Vector3.new(0, 3, 0)) or 0
	local home = CFrame.new(LAB_AT.X, floor, LAB_AT.Z) * CFrame.Angles(0, math.pi, 0)
	local model = Instance.new("Model")
	model.Name = "LabOpeningGate"
	for name, side in { LeafLeft = -1, LeafRight = 1, PostLeft = -2.2, PostRight = 2.2 } do
		local post = math.abs(side) > 1
		local part = Instance.new("Part")
		part.Name, part.Anchored = name, true
		part.Size = if post then Vector3.new(2, 15, 3) else Vector3.new(4, 12, 1)
		part.CFrame = home * CFrame.new(if post then side * 2.3 else side * 2.02, part.Size.Y / 2, 0)
		part.Color = if post then Color3.fromRGB(118, 110, 100) else Color3.fromRGB(86, 60, 42)
		part.Material = if post then Enum.Material.Slate else Enum.Material.WoodPlanks
		part.Parent = model
	end
	local lintel = Instance.new("Part")
	lintel.Name, lintel.Anchored = "Lintel", true
	lintel.Size, lintel.CFrame = Vector3.new(11.2, 3, 3), home * CFrame.new(0, 13.5, 0)
	lintel.Color, lintel.Material = Color3.fromRGB(118, 110, 100), Enum.Material.Slate
	lintel.Parent = model
	model.Parent = workspace
	workspace:SetAttribute("LabOpeningGate", home)
end

-- the road cutter's own attacks, so every client draws and warns of them as ever; softer, slower, never behind a guard
local function runner(level: number, attack: number): any
	local data = table.clone(Mobs.road_cutter) :: any
	data.damage *= Opening.DAMAGE
	data.health = math.round(Balance.output(level, attack, Opening.CONTACT) * Opening.SECONDS)
	data.sight, data.keep, data.leash = 90, 90, 90
	data.duel = table.clone(data.duel)
	data.duel.breath = Opening.BREATH
	data.duel.guard = table.clone(data.duel.guard)
	data.duel.guard.near = 0
	return data
end

local function parts(player: Player): (Model?, BasePart?, Humanoid?)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	return char, root, hum
end

local function finish(player: Player)
	local profile = PlayerData.get(player)
	if not profile then
		return
	end
	(profile.quests :: any).opening = true
	if Features.Quests and Quest.accept(profile, "first_blade") then
		AnalyticsLog.step(player, "accept first quest")
		AnalyticsLog.floor(player, "take first_blade")
	end
	PlayerData.changed(player)
end

-- the first job is in his save by now. With Features.TrainingMode he is off to his homeland before Pip sends him out
local function onward(player: Player, how: "done" | "left", gate: CFrame, lab: boolean)
	-- in the lab the training is asked for on its own (workspace.LabTraining)
	local plan = if TrainingService and not lab then TrainingService.plan(player, false) else nil
	if not plan then
		remote:FireClient(player, how, gate)
		return
	end
	player:SetAttribute("Opening", nil)
	remote:FireClient(player, "away", gate, if how == "left" then 1 else 0)
	task.wait(Opening.AWAY)
	if player.Parent ~= Players then
		return
	end
	TrainingService.run(player, plan)
	if player.Parent == Players then
		remote:FireClient(player, "back", gate)
	end
end

local function duel(player: Player, gate: CFrame, lab: boolean)
	local char, root, hum = parts(player)
	local profile = PlayerData.get(player)
	if not char or not root or not hum or not profile then
		return
	end
	local door = gate.Position + Vector3.new(0, 4, 0)
	local stand = (gate * CFrame.new(0, 4, -STAND)).Position
	local floor = Walls.floor(stand)
	if floor then
		stand = Vector3.new(stand.X, floor + Stand.of(hum, root), stand.Z)
	end
	char:PivotTo(CFrame.lookAt(stand, Vector3.new(door.X, stand.Y, door.Z)))
	MoveGuard.allow(player)
	player:SetAttribute("Opening", "gate")
	remote:FireClient(player, "begin", gate)
	AnalyticsLog.step(player, "opening start")

	task.wait(Opening.RUNNER)
	if player.Parent ~= Players or hum.Health <= 0 then
		return
	end
	-- the door first (client/Opening), then he is through it
	remote:FireClient(player, "runner", gate)
	task.wait(0.3)
	local out = if lab then DOOR.lab else DOOR.main
	local door2 = (gate * CFrame.new(0.6, 4, -out + 1.2)).Position
	local from = (gate * CFrame.new(0.8, 4, -out)).Position
	from = Vector3.new(from.X, Walls.floor(from) or gate.Position.Y, from.Z)
	local weapon = Items[profile.weapon.id]
	local attack = Stats.ATTACK[weapon and weapon.tier or "wood"] or Stats.ATTACK.wood
	local model = MobService.duel(player, "road_cutter", from, runner(profile.level, attack))
	local foe = model:FindFirstChildOfClass("Humanoid") :: Humanoid
	player:SetAttribute("Opening", "duel")
	-- thrown out, a look back at what he ran from, then he draws
	MobService.act(model, door2, 0.9, 5)
	task.delay(1.1, function()
		MobService.act(model, door2, 0.9)
	end)

	local began, struck = os.clock(), os.clock()
	local last = foe.Health
	local watch = foe.HealthChanged:Connect(function(health)
		if health < last then
			struck = os.clock()
		end
		last = health
	end)
	while player.Parent == Players and foe.Health > 0 and hum.Health > 0 do
		local at = MobService.position(model)
		local far = if at then (at - root.Position).Magnitude else math.huge
		if Opening.over(os.clock() - began, os.clock() - struck, far) then
			break
		end
		task.wait(0.25)
	end
	watch:Disconnect()
	if player.Parent ~= Players or foe.Health > 0 then
		MobService.remove(model)
		if player.Parent == Players then
			finish(player)
			onward(player, "left", gate, lab)
		end
		return
	end
	AnalyticsLog.step(player, "opening duel")
	Inventory.add(profile, Opening.PRIZE, Opening.PRIZES)
	PlayerData.changed(player)
	task.wait(Opening.PAUSE)
	if player.Parent ~= Players then
		return
	end
	-- back to where he first stood, so that the shot can count on it
	if char.Parent and hum.Health > 0 then
		char:PivotTo(CFrame.lookAt(stand, Vector3.new(door.X, stand.Y, door.Z)))
		MoveGuard.allow(player)
	end
	skipped[player] = false
	player:SetAttribute("Opening", "show")
	remote:FireClient(player, "show", gate, Opening.SHOW)
	local til = os.clock() + Opening.SHOW
	while os.clock() < til and not skipped[player] and player.Parent == Players do
		task.wait(0.1)
	end
	if player.Parent == Players then
		finish(player)
		AnalyticsLog.step(player, "opening shown")
		onward(player, "done", gate, lab)
	end
end

local function run(player: Player, lab: boolean)
	if running[player] then
		return
	end
	local gate = gateOf(lab)
	if not gate then
		warn("OpeningService: no tower gate in the world (ArenasMode), nobody is shown the opening")
		return
	end
	running[player] = true
	local ok, problem = pcall(duel, player, gate, lab)
	if not ok then
		warn(`OpeningService: {problem}`)
	end
	if player.Parent == Players then
		player:SetAttribute("Opening", nil)
	end
	running[player] = nil
end

-- waits for the save and the race, and looks once
local function watch(player: Player)
	while player.Parent == Players do
		local profile = PlayerData.get(player)
		local _, root = parts(player)
		if profile and profile.race ~= "" and root then
			if Opening.due(profile :: any) then
				-- the race has just been chosen: its body and weapon are still being put on
				task.wait(1.5)
				run(player, false)
			end
			return
		end
		task.wait(0.5)
	end
end

function OpeningService.start(mobs: any, training: any)
	MobService, TrainingService = mobs, training
	remote = Net.event("Opening")
	remote.OnServerEvent:Connect(function(player: Player)
		if skipped[player] == false then
			skipped[player] = true
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		running[player], skipped[player] = nil, nil
	end)
	if Features.Lab then
		local function play()
			if workspace:GetAttribute("LabOpening") == true then
				standIn()
				for _, player in Players:GetPlayers() do
					task.spawn(run, player, true)
				end
			end
		end
		workspace:GetAttributeChangedSignal("LabOpening"):Connect(play)
		play()
		return
	end
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		task.spawn(watch, player)
	end
end

return OpeningService
