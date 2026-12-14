--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Outfits = require(ReplicatedStorage.Shared.Data.Outfits) :: any
local Progression = require(ReplicatedStorage.Shared.Rules.Progression)
local PlayerData = require(script.Parent.PlayerDataService)
local Wardrobe = require(script.Parent.Wardrobe) :: any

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

local CharacterService = {}
local busy: { [Player]: boolean } = {}

-- puts the weapon and level health on the current character
function CharacterService.refresh(player: Player)
	local char = player.Character
	local character = PlayerData.get(player)
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (char and character and hum) or hum.Health <= 0 then
		return
	end
	local maxHealth = Progression.stats(character.level).maxHealth
	if hum.MaxHealth ~= maxHealth then
		hum.MaxHealth = maxHealth
		hum.Health = maxHealth
	end
	if character.weapon.id ~= "" and not char:FindFirstChild("Katana") then
		arm(char)
	end
end

local function dress(player: Player, char: Model)
	busy[player] = true
	Wardrobe.apply(player, char)
	busy[player] = nil
	while player.Parent and char.Parent and not PlayerData.get(player) do
		task.wait(0.5)
	end
	for _, name in { "Katana", "Blade" } do
		local old = char:FindFirstChild(name)
		if old then
			old:Destroy()
		end
	end
	if char.Parent then
		CharacterService.refresh(player)
	end
end

function CharacterService.start()
	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(function(char)
			task.defer(dress, player, char)
		end)
		if player.Character then
			task.defer(dress, player, player.Character)
		end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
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
end

return CharacterService
