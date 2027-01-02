--!strict
-- the ferry between the islands: builds the posts and boats when the server starts, checks every request and moves the
-- passenger. client/Ferry.client draws the crossing. Every dock sails to every other for free, and whoever falls wakes
-- on the same island (CampService), so nobody is ever stranded
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Map = require(ReplicatedStorage.Shared.Data.MapLayout)
local Ferry = require(ReplicatedStorage.Shared.Rules.Ferry)
local RateLimit = require(ReplicatedStorage.Shared.Rules.RateLimit)
local Stand = require(ReplicatedStorage.Shared.Rules.Stand)
local Quest = require(ReplicatedStorage.Shared.Rules.Quest)
local Features = require(ReplicatedStorage.Shared.Features)
local Net = require(ReplicatedStorage.Shared.Net)
local PlayerData = require(script.Parent.PlayerDataService)
local FerryBuild = require(script.Parent.Parent.Map.FerryBuild)

local FerryService = {}

local sailing: { [Player]: Model } = {}
local hurtAt: { [Player]: number } = {}
-- passengers in the mist who still wait for the ground of the far shore
local waiting: { [Player]: boolean } = {}
local requests: { [Player]: { number } } = {}

local function parts(char: Model): (BasePart?, Humanoid?)
	return char:FindFirstChild("HumanoidRootPart") :: BasePart?, char:FindFirstChildOfClass("Humanoid")
end

local function standing(root: BasePart, hum: Humanoid): number
	return Stand.of(hum, root)
end

-- passengers of one dock line up along the pier instead of inside each other
local function landing(dock: Map.Dock, player: Player): CFrame
	local back = player.UserId % 5 * 3
	local at = Vector3.new(dock.x - dock.out[1] * back, dock.y, dock.z - dock.out[2] * back)
	return CFrame.lookAt(at, at - Vector3.new(dock.out[1], 0, dock.out[2]))
end

-- the far side has to be there before the body is let go, or it falls through
local function stream(player: Player, at: Vector3)
	local ok, problem = pcall(player.RequestStreamAroundAsync, player, at, Ferry.LOAD)
	if not ok then
		warn("ferry: streaming failed:", problem)
	end
end

local function land(player: Player, char: Model, dock: Map.Dock)
	local root, hum = parts(char)
	if root and hum then
		char:PivotTo(landing(dock, player) * CFrame.new(0, standing(root, hum), 0))
		root.AssemblyLinearVelocity = Vector3.zero
		root.Anchored = false
	end
end

local function sail(player: Player, char: Model, root: BasePart, hum: Humanoid, from: Map.Dock, to: Map.Dock)
	local remote = Net.event("Ferry")
	local seat = FerryBuild.seat(player.UserId)
	local up = CFrame.new(0, standing(root, hum), 0)
	local function aboard(): boolean
		return player.Parent == Players
			and player.Character == char
			and hum.Health > 0
			and root:IsDescendantOf(workspace)
	end
	sailing[player] = char
	hum.Sit = false
	root.Anchored = true
	local shield = Instance.new("ForceField")
	shield.Name, shield.Visible = "FerryShield", false
	shield.Parent = char
	char:PivotTo(FerryBuild.berth(from) * seat * up)
	remote:FireClient(player, "sail", from.id, to.id)

	task.wait(Ferry.DEPART)
	if aboard() then
		stream(player, Vector3.new(to.x, to.y, to.z))
	end
	if aboard() then
		char:PivotTo(FerryBuild.berth(to) * seat * up)
		waiting[player] = true
		remote:FireClient(player, "arrive", from.id, to.id)
		local til = os.clock() + Ferry.HOLD
		while waiting[player] and os.clock() < til and aboard() do
			task.wait(0.1)
		end
		waiting[player] = nil
		task.wait(Ferry.ARRIVE)
	end
	if aboard() then
		land(player, char, to)
		local character = Features.Quests and PlayerData.get(player)
		if
			character
			and #Quest.record(character, { kind = "sail", target = if to.id == "lake" then "moonmere" else to.id })
				> 0
		then
			PlayerData.changed(player)
		end
	elseif root.Parent and hum.Health > 0 then
		-- whoever fell aboard stays where he lies
		root.Anchored = false
	end
	shield:Destroy()
	if sailing[player] == char then
		sailing[player] = nil
	end
	if player.Parent == Players then
		remote:FireClient(player, "done", from.id, to.id)
	end
end

local function request(player: Player, to: unknown)
	local times = requests[player] or {}
	requests[player] = times
	if to == Ferry.ASHORE then
		waiting[player] = nil
		return
	end
	if not RateLimit.allow(times, os.clock(), 4, 2) then
		return
	end
	local char = player.Character
	if not char then
		return
	end
	local root, hum = parts(char)
	if not (root and hum) or hum.Health <= 0 then
		return
	end
	local calm = os.clock() - (hurtAt[player] or -math.huge)
	local problem = Ferry.refusal(root.Position.X, root.Position.Z, to, sailing[player] ~= nil, calm)
	if problem then
		Net.event("Ferry"):FireClient(player, "refused", problem)
		return
	end
	sail(player, char, root, hum, Ferry.nearest(root.Position.X, root.Position.Z), Ferry.dock(to) :: Map.Dock)
end

local function onCharacter(player: Player, char: Model)
	hurtAt[player] = nil
	local hum = char:WaitForChild("Humanoid", 10) :: Humanoid?
	if not hum then
		return
	end
	local health = hum.Health
	hum.HealthChanged:Connect(function(now)
		if now < health and player.Parent then
			hurtAt[player] = os.clock()
		end
		health = now
	end)
end

function FerryService.start()
	Net.event("Ferry").OnServerEvent:Connect(request)
	-- the lab has no islands
	if not FerryBuild.build() then
		return
	end
	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(function(char)
			onCharacter(player, char)
		end)
		if player.Character then
			task.spawn(onCharacter, player, player.Character)
		end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		sailing[player], hurtAt[player], requests[player], waiting[player] = nil, nil, nil, nil
	end)
end

return FerryService
