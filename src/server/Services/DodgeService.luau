--!strict
-- the server's side of moving: keeps its own window, cooldown and stamina of the dodge roll, and tells players in sight
-- which move somebody makes so they draw the same clip. Nothing the client says about time, place or cost is believed.
--
-- for the code of enemies: DodgeService.protects(player) right where a block is checked, true means the blow misses.
-- for the code of combat: DodgeService.cancel(player) when an attack starts, and DodgeService.ledger(player) as the one
-- count of stamina
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Net = require(Shared.Net)
local Dodge = require(Shared.Rules.Dodge)
local Low = require(Shared.Rules.Low)
local MoveWire = require(Shared.Rules.MoveWire)
local RateLimit = require(Shared.Rules.RateLimit)
local Stamina = require(Shared.Rules.Stamina)
local Traverse = require(Shared.Rules.Traverse)

local MoveGuard = require(script.Parent.MoveGuard)
local PlayerGuard = require(script.Parent.PlayerGuard)

local DodgeService = {}

-- seconds a request may arrive early because of an uneven connection
local JITTER = 0.1
-- how far away a move is still drawn, the same as CombatService.show
local SEEN = 150
-- a marker is where the client says it is, give or take rounding
local NEAR = 1

type Mover = { roll: Dodge.State, from: Vector3?, ledger: Stamina.Ledger, times: { number }, acts: { number } }
local movers: { [Player]: Mover } = {}
local rolled: { (Player) -> () } = {}

local function of(player: Player): Mover
	local mover = movers[player]
	if not mover then
		mover = { roll = Dodge.new(), ledger = Stamina.new(), times = {}, acts = {} }
		movers[player] = mover
	end
	return mover
end

local function rootOf(player: Player): BasePart?
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	return if root and root:IsA("BasePart") and hum and hum.Health > 0 then root else nil
end

-- true while a roll keeps a blow from landing. A body that has come further than a roll goes is not protected
function DodgeService.protects(player: Player, now: number?): boolean
	local mover, root = movers[player], rootOf(player)
	if not mover or not mover.from or not root then
		return false
	end
	local moved = ((root.Position - mover.from) * Vector3.new(1, 0, 1)).Magnitude
	return Dodge.protects(mover.roll, now or workspace:GetServerTimeNow(), moved)
end

function DodgeService.cancel(player: Player)
	local mover = movers[player]
	if mover then
		Dodge.cancel(mover.roll)
	end
end

-- hears of every roll: CombatService, KnockService
function DodgeService.onRoll(fn: (Player) -> ())
	table.insert(rolled, fn)
end

-- counted with os.clock, like CombatService does
function DodgeService.ledger(player: Player): Stamina.Ledger
	return of(player).ledger
end

local function roll(player: Player, mover: Mover, root: BasePart): boolean
	local cost = Dodge.COST * Stamina.effort((player:GetAttribute("Tireless") or 0) :: number)
	if not Stamina.can(mover.ledger, cost, os.clock()) then
		return false
	end
	if not Dodge.begin(mover.roll, workspace:GetServerTimeNow(), JITTER) then
		return false
	end
	Stamina.spend(mover.ledger, cost, os.clock())
	mover.from = root.Position
	for _, fn in rolled do
		fn(player)
	end
	return true
end

local function isPerch(at: Vector3): boolean
	for _, perch in CollectionService:GetTagged("Perch") do
		local point = Traverse.point(perch)
		if point and (point - at).Magnitude < NEAR then
			return true
		end
	end
	return false
end

function DodgeService.start()
	local traverse = Net.event("Traverse")
	traverse.OnServerEvent:Connect(function(player: Player, id: unknown, at: unknown, value: unknown)
		local mover, root = of(player), rootOf(player)
		local kind = if type(id) == "string" then MoveWire.MOVES[id] else nil
		if not root or not kind then
			return
		end
		local act = kind.act ~= nil
		if
			not RateLimit.allow(
				if act then mover.acts else mover.times,
				os.clock(),
				if act then MoveWire.ACTS else MoveWire.LIMIT,
				1
			)
		then
			return
		end
		local here = root.Position
		if at ~= nil and typeof(at) ~= "Vector3" then
			return
		end
		local point = at :: Vector3?
		local numbers = if point then { point.X, point.Y, point.Z } else nil
		if not MoveWire.check(id, numbers, { here.X, here.Y, here.Z }, value) then
			return
		end
		local name = id :: string
		if MoveWire.MOVES[name].perch and not isPerch(point :: Vector3) then
			return
		end
		if (name == "roll_f" or name == "roll_b") and not roll(player, mover, root) then
			return
		end
		if not act then
			MoveGuard.move(player, name)
			local char, low = player.Character :: Model, Low.SPECS[name]
			Stamina.hurry(mover.ledger, if low then Low.REFILL else 1, os.clock())
			-- it lasts, so whoever comes later has to see it too
			if char:GetAttribute("Low") ~= (if low then name else nil) then
				char:SetAttribute("Low", if low then name else nil)
			end
		end
		local now = workspace:GetServerTimeNow()
		for _, other in Players:GetPlayers() do
			local eye = other.Character
			if other ~= player and eye and (eye:GetPivot().Position - here).Magnitude < SEEN then
				traverse:FireClient(other, player.Character, name, point, value, now)
			end
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		movers[player] = nil
	end)
	-- the enemies ask through this one, see docs/combat/ENEMIES.md
	PlayerGuard.provide(DodgeService.protects)
end

return DodgeService
