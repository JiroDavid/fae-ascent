--!strict
-- watches how far every player gets and puts him back to the last good place when he cannot have come this far
-- (Rules/MoveCheck). It never hurts, kicks or counts against anybody. Every correction is one line in the output, and
-- honest play writes none.
--
-- whoever moves a player on the server calls MoveGuard.allow(player) right after, a new body included. Not needed for
-- one that is anchored meanwhile (the ferry), sits or is dead.
-- whoever lets a player move further than running calls MoveGuard.grant(player, studs, seconds, why).
-- DodgeService passes on what his own machine says about dashes, hops, glides and wall runs
--
-- in Studio it only watches with the attribute MoveGuard = true on workspace, so flying about while building works
local CollectionService = game:GetService("CollectionService")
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
	-- the server held the body still, its own machine still has to hear that it is free
	held: boolean,
	grounded: boolean,
	looked: number,
	-- the fastest he was in the last moments: a buff ends here before it has ended on his way here
	boost: number,
	boostTil: number,
	-- when the check of him last went wrong and was written down
	failed: number,
}
local watched: { [Player]: Watched } = {}
-- seconds for places from before somebody was put somewhere to run out, on top of the way there and back, and the
-- longest a new body goes without being judged
local ALLOW, BORN = 1, 4
-- studs from the edge of a spawn that still are the spawn
local BESIDE = 12
-- seconds between two looks for the ground, on it and in the air, where a landing is short
local LOOK, LANDS = 0.2, 0.1
-- seconds between two lines about the same player when his check goes wrong
local QUIET = 30

local function of(player: Player): Watched
	local one = watched[player]
	if not one then
		one = {
			state = MoveCheck.new(),
			char = nil,
			bornTil = 0,
			seat = nil,
			held = false,
			grounded = true,
			looked = 0,
			boost = 1,
			boostTil = 0,
			failed = -math.huge,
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
	one.char, one.bornTil, one.seat, one.held = char, 0, nil, false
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

function MoveGuard.grant(player: Player, studs: number, seconds: number, why: string?)
	MoveCheck.grant(of(player).state, studs, seconds, os.clock(), why)
end

-- a move of Rules/MoveWire that his own machine makes now
function MoveGuard.move(player: Player, name: string)
	MoveCheck.move(of(player).state, name, os.clock())
end

-- a ladder carries a body like ground does, and so does water: the sea is deeper than anybody can jump.
-- The box is the one of client/Ladder with a little for the way here
local function onLadder(at: Vector3): boolean
	for _, ladder in CollectionService:GetTagged("Ladder") do
		if ladder:IsA("BasePart") then
			local rel = ladder.CFrame:PointToObjectSpace(at)
			if math.abs(rel.X) < 4 and math.abs(rel.Z) < 4 and math.abs(rel.Y) < ladder.Size.Y / 2 + 5 then
				return true
			end
		end
	end
	return false
end

local function look(player: Player, now: number)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local one = of(player)
	local s = one.state
	if one.char ~= char then
		one.char, one.bornTil, one.seat, one.held = char, now + BORN, nil, false
		MoveCheck.reset(s)
	end
	if not char or not root or not root:IsA("BasePart") or not hum then
		return
	end
	if root.Anchored or hum.Health <= 0 then
		one.held = root.Anchored
		MoveCheck.reset(s)
		return
	end
	if now < one.bornTil then
		if not onSpawn(player, root.Position) then
			return
		end
		one.held = true
	end
	if one.held then
		MoveGuard.allow(player)
	end
	local at = root.Position
	if now - one.looked > (if one.grounded then LOOK else LANDS) then
		one.looked = now
		one.grounded = Walls.hit(at, at - Vector3.new(0, 5, 0)) ~= nil or onLadder(at) or Walls.sunk(at)
	end
	local swift = (player:GetAttribute("Swift") or 0) :: number
	-- the same attributes the client walks with, but the server's own copy of them
	local haste = Status.value(
		char:GetAttribute("S_speed") :: number?,
		char:GetAttribute("S_speed_until") :: number?,
		workspace:GetServerTimeNow()
	)
	local boost = (1 + swift) * (1 + haste)
	if boost >= one.boost or now > one.boostTil then
		one.boost, one.boostTil = boost, now + 1
	end
	-- Sit alone is only a word of his own machine. In a seat he belongs where the seat is, which has to be in reach
	local seat = hum.SeatPart
	if seat then
		local there = seat.Position
		if one.seat == seat or MoveCheck.near(s, there.X, there.Y, there.Z) then
			one.seat = seat
			MoveCheck.rebase(s, there.X, there.Y, there.Z, now, 0)
		else
			hum.Sit = false
		end
		return
	end
	one.seat = nil
	if MoveCheck.step(s, at.X, at.Y, at.Z, one.boost, one.grounded, lag(player), now) then
		return
	end
	if s.x then
		root.AssemblyLinearVelocity = Vector3.zero
		char:PivotTo(CFrame.new(s.x, s.y, s.z) * root.CFrame.Rotation)
		warn(`[MoveGuard] {string.format("%.2f", now)} {player.Name} put back, {s.corrected} so far. {s.why}`)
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
			-- what goes wrong with one of them must not leave the others unwatched
			local ok, problem = pcall(look, player, now)
			local one = of(player)
			if not ok and now - one.failed > QUIET then
				one.failed = now
				warn(`[MoveGuard] could not look at {player.Name}: {problem}`)
			end
		end
	end)
end

return MoveGuard
