--!strict
-- watches how far every player gets and puts him back to the last place that was possible (Rules/MoveCheck). It never
-- hurts, kicks or counts against anybody: a wrong correction costs a step, not a player.
--
-- whoever moves a player on the server calls MoveGuard.allow(player) right after, a new body included. Not needed for
-- one that is anchored meanwhile (the ferry), sits or is dead.
-- whoever lets a player move further than running calls MoveGuard.grant(player, studs, seconds)
--
-- in Studio it only watches with the attribute MoveGuard = true on workspace, so flying about while building works
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local MoveCheck = require(ReplicatedStorage.Shared.Rules.MoveCheck)
local Status = require(ReplicatedStorage.Shared.Rules.Status)
local Walls = require(script.Parent.Walls)

local MoveGuard = {}

type Watched = {
	state: MoveCheck.State,
	char: Model?,
	-- a new body is not judged before it stands on the spawn or a service has put it somewhere, at the latest until then
	bornTil: number,
	seat: BasePart?,
	grounded: boolean,
	looked: number,
	told: number,
}
local watched: { [Player]: Watched } = {}
-- seconds for places from before somebody was put somewhere to run out, on top of the way there and back, and the
-- longest a new body goes without being judged
local ALLOW, BORN = 1, 4
-- studs from the edge of a spawn that still are the spawn
local BESIDE = 12
local LOOK = 0.2

local function of(player: Player): Watched
	local one = watched[player]
	if not one then
		one = {
			state = MoveCheck.new(),
			char = nil,
			bornTil = 0,
			seat = nil,
			grounded = true,
			looked = 0,
			told = -math.huge,
		}
		watched[player] = one
	end
	return one
end

local function lag(player: Player): number
	return math.clamp(player:GetNetworkPing() * 2, 0, 1)
end

-- the server has just moved him: from now on he belongs where his body is
function MoveGuard.allow(player: Player)
	local one = of(player)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	one.char, one.bornTil, one.seat = char, 0, nil
	if root and root:IsA("BasePart") then
		local at = root.Position
		MoveCheck.rebase(one.state, at.X, at.Y, at.Z, os.clock(), lag(player) + ALLOW)
	else
		MoveCheck.reset(one.state)
	end
end

local spawnAt: SpawnLocation? = nil
local function onSpawn(player: Player, at: Vector3): boolean
	if not spawnAt or not spawnAt:IsDescendantOf(workspace) then
		spawnAt = workspace:FindFirstChildWhichIsA("SpawnLocation", true)
	end
	local spawn = player.RespawnLocation or spawnAt
	if not spawn then
		return false
	end
	local way = (at - spawn.Position) * Vector3.new(1, 0, 1)
	return way.Magnitude <= math.max(spawn.Size.X, spawn.Size.Z) * 0.75 + BESIDE
end

function MoveGuard.grant(player: Player, studs: number, seconds: number)
	MoveCheck.grant(of(player).state, studs, seconds, os.clock())
end

local function look(player: Player, now: number)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local one = of(player)
	if one.char ~= char then
		one.char, one.bornTil, one.seat = char, now + BORN, nil
		MoveCheck.reset(one.state)
	end
	if not char or not root or not root:IsA("BasePart") or not hum then
		return
	end
	if root.Anchored or hum.Health <= 0 then
		MoveCheck.reset(one.state)
		return
	end
	local at = root.Position
	if now < one.bornTil then
		if not onSpawn(player, at) then
			return
		end
		one.bornTil = 0
	end
	if now - one.looked > LOOK then
		one.looked = now
		one.grounded = Walls.hit(at, at - Vector3.new(0, 5, 0)) ~= nil
	end
	local swift = (player:GetAttribute("Swift") or 0) :: number
	-- the same attributes the client walks with, but the server's own copy of them
	local haste = Status.value(
		char:GetAttribute("S_speed") :: number?,
		char:GetAttribute("S_speed_until") :: number?,
		workspace:GetServerTimeNow()
	)
	local boost = (1 + swift) * (1 + haste)
	local ping = lag(player)
	-- Sit alone is only a word of his own machine. In a seat he belongs where the seat is, which has to be in reach
	local seat = hum.SeatPart
	if seat then
		local there = seat.Position
		if one.seat == seat or MoveCheck.step(one.state, there.X, there.Y, there.Z, boost, one.grounded, ping, now) then
			one.seat = seat
			MoveCheck.rebase(one.state, there.X, there.Y, there.Z, now, 0)
		else
			hum.Sit = false
		end
		return
	end
	one.seat = nil
	if MoveCheck.step(one.state, at.X, at.Y, at.Z, boost, one.grounded, ping, now) then
		return
	end
	local s = one.state
	if s.x then
		local back = Vector3.new(s.x, s.y, s.z)
		root.AssemblyLinearVelocity = Vector3.zero
		char:PivotTo(CFrame.new(back) * root.CFrame.Rotation)
		if now - one.told > 5 then
			one.told = now
			print(`[MoveGuard] {player.Name} put back {math.round((at - back).Magnitude)} studs, {s.corrected} so far`)
		end
	end
end

function MoveGuard.start()
	Players.PlayerRemoving:Connect(function(player)
		watched[player] = nil
	end)
	local studio = RunService:IsStudio()
	RunService.Heartbeat:Connect(function()
		if studio and workspace:GetAttribute("MoveGuard") ~= true then
			table.clear(watched)
			return
		end
		local now = os.clock()
		for _, player in Players:GetPlayers() do
			look(player, now)
		end
	end)
end

return MoveGuard
