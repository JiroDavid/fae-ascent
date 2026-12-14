--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Moves = require(ReplicatedStorage:WaitForChild("Moves")) :: any

local strike = Instance.new("RemoteEvent")
strike.Name = "Strike"
strike.Parent = ReplicatedStorage
local hitFx = Instance.new("RemoteEvent")
hitFx.Name = "HitFx"
hitFx.Parent = ReplicatedStorage

local ENERGY = Color3.fromRGB(150, 70, 255)

local function arm(char: Model)
	local hand = char:WaitForChild("RightHand") :: BasePart
	local mesh = ReplicatedStorage:WaitForChild("Meshes"):WaitForChild("Katana") :: MeshPart
	local function attach(p: BasePart, offset: CFrame)
		p.Anchored = false
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.Massless = true
		p.CFrame = hand.CFrame * offset
		local weld = Instance.new("Weld")
		weld.Part0 = hand
		weld.Part1 = p
		weld.C0 = offset
		weld.Parent = p
		p.Parent = char
	end
	local katana = mesh:Clone()
	katana.Name = "Katana"
	katana.Size = mesh.Size * (4.8 / mesh.Size.X)
	attach(katana, CFrame.new(0, -0.05, -1.7) * CFrame.Angles(0, math.rad(-90), 0))
	local blade = Instance.new("Part")
	blade.Name = "Blade"
	blade.Size = Vector3.new(0.1, 0.3, 3.4)
	blade.Transparency = 1
	attach(blade, CFrame.new(0, -0.05, -2.4))
	local a0 = Instance.new("Attachment")
	a0.Position = Vector3.new(0, 0, 0.2)
	a0.Parent = blade
	local a1 = Instance.new("Attachment")
	a1.Position = Vector3.new(0, 0, -2)
	a1.Parent = blade
	local trail = Instance.new("Trail")
	trail.Name = "BladeTrail"
	trail.Attachment0 = a0
	trail.Attachment1 = a1
	trail.Lifetime = 0.09
	trail.LightEmission = 0.6
	trail.Color = ColorSequence.new(Color3.fromRGB(235, 220, 255), ENERGY)
	trail.Transparency = NumberSequence.new(0.45, 1)
	trail.Enabled = false
	trail.Parent = blade
	local glow = Instance.new("PointLight")
	glow.Color = ENERGY
	glow.Range = 9
	glow.Brightness = 1.5
	glow.Parent = blade
end

local Wardrobe = require(script.Parent:WaitForChild("Wardrobe")) :: any
local Outfits = require(ReplicatedStorage:WaitForChild("Outfits")) :: any
local busy: { [Player]: boolean } = {}

local function dress(player: Player, char: Model)
	busy[player] = true
	Wardrobe.apply(player, char)
	for _, name in { "Katana", "Blade" } do
		local old = char:FindFirstChild(name)
		if old then
			old:Destroy()
		end
	end
	if char.Parent then
		arm(char)
	end
	busy[player] = nil
end

local function onPlayer(player: Player)
	player.CharacterAdded:Connect(function(char)
		task.defer(dress, player, char)
	end)
	if player.Character then
		task.defer(dress, player, player.Character)
	end
end
Players.PlayerAdded:Connect(onPlayer)
for _, p in Players:GetPlayers() do
	onPlayer(p)
end

local change = Instance.new("RemoteEvent")
change.Name = "ChangeLook"
change.Parent = ReplicatedStorage
change.OnServerEvent:Connect(function(player: Player, kind: unknown, index: unknown)
	local list = if kind == "Outfit" then Outfits.outfits elseif kind == "Hair" then Outfits.hairs else nil
	if not list or type(index) ~= "number" or not list[index] or busy[player] or not player.Character then
		return
	end
	player:SetAttribute(kind :: string, index)
	dress(player, player.Character)
end)

local dummies = Instance.new("Folder")
dummies.Name = "Dummies"
dummies.Parent = workspace

local function spawnDummy(position: Vector3)
	local model = Players:CreateHumanoidModelFromDescriptionAsync(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R15)
	model.Name = "Training Dummy"
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Color = Color3.fromRGB(80, 78, 90)
		end
	end
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart
	root.Anchored = true
	model:PivotTo(CFrame.lookAt(position, Vector3.new(0, position.Y, 0)))
	model.Parent = dummies
	local hum = model:FindFirstChildOfClass("Humanoid") :: Humanoid
	hum.MaxHealth = 250
	hum.Health = 250
	hum.BreakJointsOnDeath = false
	hum.Died:Once(function()
		task.wait(2)
		model:Destroy()
		spawnDummy(position)
	end)
end
for _, x in { -7, 0, 7 } do
	task.spawn(spawnDummy, Vector3.new(x, 3, -18))
end

local last: { [Player]: { [string]: number } } = {}
Players.PlayerRemoving:Connect(function(p)
	last[p] = nil
end)

strike.OnServerEvent:Connect(function(player: Player, name: unknown)
	if type(name) ~= "string" then
		return
	end
	local move = Moves[name]
	if not move then
		return
	end
	local times = last[player] or {}
	last[player] = times
	if os.clock() - (times[name] or 0) < move.cooldown * 0.9 then
		return
	end
	times[name] = os.clock()
	task.wait(move.hit)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	for _, dummy in dummies:GetChildren() do
		local target = dummy:FindFirstChild("HumanoidRootPart") :: BasePart?
		local hum = dummy:FindFirstChildOfClass("Humanoid")
		if target and hum and hum.Health > 0 then
			local rel = root.CFrame:PointToObjectSpace(target.Position)
			local inRange = rel.Magnitude <= move.range
			local ok = if move.fx == "nova" then inRange
				elseif move.fx == "wave" then inRange and rel.Z < 0 and math.abs(rel.X) < 8
				elseif move.fx == "dash" then math.abs(rel.X) < 7 and rel.Z > -4 and rel.Z < 28
				else inRange and rel.Z < 2
			if ok then
				hum:TakeDamage(move.damage)
				hitFx:FireAllClients(target.Position, move.damage)
			end
		end
	end
end)
