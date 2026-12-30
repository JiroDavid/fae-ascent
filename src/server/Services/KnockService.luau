--!strict
-- throws a player to the ground. For the code of enemies: KnockService.throw(player, from) at a blow marked with knock
-- that was neither blocked, rolled nor guarded; true means he goes down, and nothing touches him until he stands.
-- He is never carried over an edge, into water or through a wall
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Net = require(Shared.Net)
local Knock = require(Shared.Rules.Knock)
local Stand = require(Shared.Rules.Stand)

local DodgeService = require(script.Parent.DodgeService)
local MoveGuard = require(script.Parent.MoveGuard)
local PlayerGuard = require(script.Parent.PlayerGuard)
local Walls = require(script.Parent.Walls)

local KnockService = {}

local SEEN = 150
-- studs he may be off the way before he is no longer taken for lying there
local SLACK = 6
-- a step higher than this stops him
local UP = 1

type Down = { at: number, from: Vector3, far: number }
local downs: { [Player]: Down } = {}
local last: { [Player]: number } = {}
local told: { (Player) -> () } = {}
local remote: RemoteEvent

local function rootOf(player: Player): (BasePart?, Humanoid?)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if root and root:IsA("BasePart") and hum and hum.Health > 0 then
		return root, hum
	end
	return nil, nil
end

-- he cannot strike, aim or finish anybody
function KnockService.down(player: Player): boolean
	local one = downs[player]
	return one ~= nil and workspace:GetServerTimeNow() - one.at < Knock.STANDS
end

function KnockService.protects(player: Player, now: number): boolean
	local one, root = downs[player], rootOf(player)
	if not one or not root or now - one.at >= Knock.STANDS + Knock.LATE then
		return false
	end
	return ((root.Position - one.from) * Vector3.new(1, 0, 1)).Magnitude <= one.far + SLACK
end

-- hears of everybody who goes down
function KnockService.onDown(fn: (Player) -> ())
	table.insert(told, fn)
end

function KnockService.throw(player: Player, from: Vector3): boolean
	local now = workspace:GetServerTimeNow()
	local root, hum = rootOf(player)
	if not root or not hum or hum.Sit or not Knock.ready(last[player], now) then
		return false
	end
	local at = root.Position
	local foot = at - Vector3.new(0, Stand.of(hum, root), 0)
	local floor = Walls.floor(foot)
	if not floor or math.abs(foot.Y - floor) > Knock.STEP or Walls.wet(foot) then
		return false
	end
	local way = (at - from) * Vector3.new(1, 0, 1)
	way = if way.Magnitude > 0.1 then way.Unit else -(root.CFrame.LookVector * Vector3.new(1, 0, 1)).Unit
	local start, side = Vector3.new(at.X, floor, at.Z), Vector3.new(-way.Z, 0, way.X)
	local lanes = {}
	for _, off in { -Knock.SIDE, 0, Knock.SIDE } do
		table.insert(lanes, Walls.dry(start + side * off, way, Knock.FAR + Knock.MARGIN, UP))
	end
	local far = Knock.far(lanes, Walls.room(at, way, Knock.FAR, 1.5))
	last[player] = now
	downs[player] = { at = now, from = at, far = far }
	MoveGuard.grant(player, far + 4, 1, "knock")
	for _, fn in told do
		fn(player)
	end
	for _, other in Players:GetPlayers() do
		local eye = other.Character
		if other == player or eye and (eye:GetPivot().Position - at).Magnitude < SEEN then
			remote:FireClient(other, player.Character, at + way * far, -way)
		end
	end
	return true
end

function KnockService.start()
	remote = Net.event("Knocked")
	PlayerGuard.provide(KnockService.protects)
	-- up at once with a roll, which has a protection of its own
	DodgeService.onRoll(function(player)
		downs[player] = nil
	end)
	Players.PlayerRemoving:Connect(function(player)
		downs[player], last[player] = nil, nil
	end)
end

return KnockService
