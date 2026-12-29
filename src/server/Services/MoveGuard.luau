--!strict
-- watches how far every player gets and puts him back to the last place that was possible (Rules/MoveCheck). It never
-- hurts, kicks or counts against anybody: a wrong correction costs a step, not a player.
--
-- whoever moves a player on the server calls MoveGuard.allow(player) right after. Not needed for a body that is
-- anchored meanwhile (the ferry), sits, is dead or has just come back.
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
	freeTil: number,
	grounded: boolean,
	looked: number,
	told: number,
}
local watched: { [Player]: Watched } = {}
-- nothing is judged for so long after somebody was put somewhere, and after he came back into the world
local ALLOW, BORN = 1, 4
local LOOK = 0.2

local function of(player: Player): Watched
	local one = watched[player]
	if not one then
		one = { state = MoveCheck.new(), char = nil, freeTil = 0, grounded = true, looked = 0, told = -math.huge }
		watched[player] = one
	end
	return one
end

-- the server has moved him, or is about to
function MoveGuard.allow(player: Player, seconds: number?)
	local one = of(player)
	one.freeTil = math.max(one.freeTil, os.clock() + (seconds or ALLOW))
	MoveCheck.reset(one.state)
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
		one.char = char
		MoveGuard.allow(player, BORN)
	end
	if not char or not root or not root:IsA("BasePart") or not hum then
		return
	end
	if root.Anchored or hum.Sit or hum.Health <= 0 or now < one.freeTil then
		MoveCheck.reset(one.state)
		return
	end
	local at = root.Position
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
	local ping = math.clamp(player:GetNetworkPing() * 2, 0, 1)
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
