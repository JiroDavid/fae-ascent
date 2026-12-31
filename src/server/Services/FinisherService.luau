--!strict
-- the server's side of a paired finisher: decides whether it may start, holds the enemy for one player, deals the
-- damage on the beats and tells everybody close by when it began, so every screen plays both bodies on one clock.
-- The client only asks, with the enemy, the moment it pressed and which way the pair stands. docs/combat/FINISHERS.md
--
-- for the code of combat: FinisherService.busy(player) where a move is asked for, true means he has no hand free
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local FinisherMoves = require(Shared.Data.FinisherMoves)
local Mobs = require(Shared.Data.Mobs)
local Features = require(Shared.Features)
local Net = require(Shared.Net)
local Enemy = require(Shared.Rules.Enemy)
local Finisher = require(Shared.Rules.Finisher)
local RateLimit = require(Shared.Rules.RateLimit)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local KnockService = require(script.Parent.KnockService)
local PlayerData = require(script.Parent.PlayerDataService)
local PlayerGuard = require(script.Parent.PlayerGuard)
local Walls = require(script.Parent.Walls)

local FinisherService = {}

local FLAT, UP = Vector3.new(1, 0, 1), Vector3.yAxis
local SEEN = 150
-- requests a second
local LIMIT = 5

type Run = {
	player: Player,
	char: Model,
	model: Model,
	hum: Humanoid,
	entry: FinisherMoves.Entry,
	at: Vector3,
	start: number,
	short: boolean,
	speed: number,
	weak: boolean,
	boss: boolean?,
	reach: number,
	died: RBXScriptConnection,
}
-- what it needs of MobService, which only runs where there is combat and is handed in by start
type Holder = {
	position: (Model) -> Vector3?,
	hit: (Model, Player, number, string?, Vector3?) -> boolean,
	canFinish: (Model, Player) -> boolean,
	reserve: (Model, Player, number) -> boolean,
	release: (Model, Player) -> (),
}
local mobs: Holder
local runs: { [Player]: Run } = {}
local asked: { [Player]: { number } } = {}
local done: { [Player]: { number } } = {}
-- when somebody's last one was broken off
local broke: { [Player]: number } = {}
local remote: RemoteEvent

local function now(): number
	return workspace:GetServerTimeNow()
end

local begun: ((Player) -> ())? = nil

local function body(char: Model?): (BasePart?, Humanoid?)
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if root and root:IsA("BasePart") and hum and hum.Health > 0 then
		return root, hum
	end
	return nil, nil
end

local function tell(at: Vector3, ...: any)
	for _, player in Players:GetPlayers() do
		local char = player.Character
		if char and (char:GetPivot().Position - at).Magnitude < SEEN then
			remote:FireClient(player, ...)
		end
	end
end

-- seconds of the server until a moment of the clip
local function when(run: Run, mark: number): number
	return Finisher.when(run.entry.beats, mark, run.short) / run.speed
end

local function over(run: Run)
	if runs[run.player] == run then
		runs[run.player] = nil
		run.died:Disconnect()
	end
end

-- is somebody in the middle of one with this enemy
local function held(model: Model): boolean
	for _, run in runs do
		if run.model == model then
			return true
		end
	end
	return false
end

-- broken off: he fell, left or is somewhere else. The enemy gets up
local function stop(run: Run)
	if runs[run.player] ~= run then
		return
	end
	over(run)
	broke[run.player] = now()
	tell(run.at, "stop", run.char, run.model)
	-- a moment later, so nobody is hit by it in the same breath
	task.delay(0.5, function()
		-- a newer one with the same enemy keeps it
		if not held(run.model) then
			mobs.release(run.model, run.player)
		end
	end)
end

local function strike(run: Run, index: number)
	if runs[run.player] ~= run then
		return
	end
	local root = body(run.char)
	if not root or run.player.Character ~= run.char or ((root.Position - run.at) * FLAT).Magnitude > run.reach then
		stop(run)
		return
	end
	-- a burn of his own may have been faster
	if not run.model.Parent or run.hum.Health <= 0 then
		return
	end
	local blows = run.entry.beats.blows
	local last = index == #blows
	local damage = Finisher.damage(last, blows[index].part, run.hum.Health, run.hum.MaxHealth, run.weak, run.boss)
	if damage <= 0 then
		return
	end
	mobs.hit(run.model, run.player, damage, "heavy", root.Position)
	tell(run.at, "blow", run.char, run.model, damage, run.hum.Health <= 0)
end

local function valid(n: unknown): boolean
	return type(n) == "number" and n == n and math.abs(n) < 1e12
end

local function ask(player: Player, model: unknown, pressed: unknown, yaw: unknown): boolean
	if typeof(model) ~= "Instance" or not model:IsA("Model") or not valid(pressed) or not valid(yaw) then
		return false
	end
	local folder = workspace:FindFirstChild("Mobs")
	local kind = model:GetAttribute("Kind")
	local data = if type(kind) == "string" then Mobs[kind] else nil
	local root, own = body(player.Character)
	local target, character = model:FindFirstChildOfClass("Humanoid"), PlayerData.get(player)
	-- bosses only, and MobService.canFinish below wants it down
	if not folder or model.Parent ~= folder or not data or not data.boss or not root or not own or not target or runs[player] then
		return false
	elseif not Finisher.rested(broke[player], now()) or KnockService.down(player) then
		return false
	elseif not character or character.weapon.id == "" then
		return false
	end
	local entry = FinisherMoves.get(character.race, data.height, data.boss)
	local middle = mobs.position(model)
	if not entry or not middle then
		return false
	end
	local foot = middle - UP * data.stand
	local line = root.Position - middle
	if
		(line * FLAT).Magnitude > Finisher.REACH + data.radius + Finisher.SLACK
		or math.abs(root.Position.Y - foot.Y - 3) > Finisher.HEIGHT
	then
		return false
	end
	-- where he will stand: on a floor, and nothing solid on the way there or to the enemy
	local look = CFrame.Angles(0, yaw :: number, 0).LookVector
	local mark = foot + look * (data.radius + entry.gap)
	local floor = Walls.floor(mark)
	if not floor or math.abs(floor - foot.Y) > Finisher.SLOPE then
		return false
	end
	mark = Vector3.new(mark.X, floor + 3, mark.Z)
	if not Walls.clear(root.Position, mark) or not Walls.clear(mark, middle) then
		return false
	end
	if not mobs.canFinish(model, player) then
		return false
	end
	local t, b = now(), entry.beats
	local times = done[player] or {}
	done[player] = times
	local short = Finisher.short(times, t)
	local speed = if Features.Lab then (workspace:GetAttribute("LabSpeed") :: number?) or 1 else 1
	if not mobs.reserve(model, player, Finisher.length(b, short) / speed + 0.5) then
		return false
	end
	table.insert(times, t)
	if #times > Finisher.OFTEN then
		table.remove(times, 1)
	end
	local run: Run
	run = {
		player = player,
		char = player.Character :: Model,
		model = model,
		hum = target,
		entry = entry,
		at = foot,
		start = math.clamp(pressed :: number, t - Finisher.EARLY, t),
		short = short,
		speed = speed,
		weak = target.Health / target.MaxHealth <= Enemy.FINISH,
		boss = data.boss,
		reach = data.radius + entry.gap + Finisher.SLACK + 3,
		died = own.Died:Once(function()
			stop(run)
		end),
	}
	runs[player] = run
	-- both hands are on the blade, so the shield is down
	player:SetAttribute("BlockFrom", nil)
	if begun then
		begun(player)
	end
	AnalyticsLog.step(player, "first finisher")
	tell(foot, "start", run.char, model, foot, yaw, run.start, short, speed)
	for i, blow in b.blows do
		task.delay(math.max(0, run.start + when(run, blow.at) - t), strike, run, i)
	end
	task.delay(math.max(0, run.start + when(run, b.free) - t), function()
		if runs[player] == run then
			over(run)
			-- does nothing when it is dead
			mobs.release(model, player)
		end
	end)
	return true
end

-- CombatService hears of every accepted finisher through this
function FinisherService.onStart(fn: (Player) -> ())
	begun = fn
end

-- he is in the middle of one and can do nothing else
function FinisherService.busy(player: Player): boolean
	return runs[player] ~= nil
end

function FinisherService.protects(player: Player, at: number): boolean
	local run = runs[player]
	return run ~= nil and at < run.start + when(run, run.entry.beats.cut + Finisher.SAFE)
end

function FinisherService.start(holder: Holder)
	mobs = holder
	remote = Net.event("Finisher")
	remote.OnServerEvent:Connect(function(player: Player, model: unknown, pressed: unknown, yaw: unknown)
		local times = asked[player] or {}
		asked[player] = times
		if not RateLimit.allow(times, os.clock(), LIMIT, 1) then
			return
		end
		if not ask(player, model, pressed, yaw) then
			remote:FireClient(player, "refused", player.Character)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		local run = runs[player]
		if run then
			stop(run)
		end
		-- after stop, which writes it down
		asked[player], done[player], broke[player] = nil, nil, nil
	end)
	PlayerGuard.provide(FinisherService.protects)
end

return FinisherService
