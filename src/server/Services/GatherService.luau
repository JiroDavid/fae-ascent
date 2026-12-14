--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Data.Items)
local Inventory = require(ReplicatedStorage.Shared.Rules.Inventory)
local Quest = require(ReplicatedStorage.Shared.Rules.Quest)
local PlayerData = require(script.Parent.PlayerDataService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local ground = require(script.Parent.Ground)

local RETURN_AFTER = 20
local NODES = {
	{
		item = "carrot",
		verb = "Pick",
		at = Vector3.new(20, 0, 26),
		size = Vector3.new(0.9, 2, 0.9),
		colour = Color3.fromRGB(255, 140, 40),
		material = Enum.Material.SmoothPlastic,
	},
	{
		item = "carrot",
		verb = "Pick",
		at = Vector3.new(23, 0, 28),
		size = Vector3.new(0.9, 2, 0.9),
		colour = Color3.fromRGB(255, 140, 40),
		material = Enum.Material.SmoothPlastic,
	},
	{
		item = "copper_ore",
		verb = "Mine",
		at = Vector3.new(-24, 0, -30),
		size = Vector3.new(3.5, 3, 3.5),
		colour = Color3.fromRGB(184, 115, 51),
		material = Enum.Material.Slate,
	},
	{
		item = "copper_ore",
		verb = "Mine",
		at = Vector3.new(-28, 0, -25),
		size = Vector3.new(3, 2.5, 3),
		colour = Color3.fromRGB(184, 115, 51),
		material = Enum.Material.Slate,
	},
	{
		item = "river_fish",
		verb = "Fish",
		at = Vector3.new(21, 0, 4),
		size = Vector3.new(1.5, 1, 1.5),
		colour = Color3.fromRGB(120, 200, 230),
		material = Enum.Material.Neon,
	},
}

local GatherService = {}

function GatherService.start()
	local folder = Instance.new("Folder")
	folder.Name = "GatherNodes"
	folder.Parent = workspace
	for _, node in NODES do
		local part = Instance.new("Part")
		part.Name = node.item
		part.Anchored = true
		part.Size, part.Color, part.Material = node.size, node.colour, node.material
		part.CFrame = CFrame.new(node.at.X, ground(node.at.X, node.at.Z) + node.size.Y / 2, node.at.Z)
		local prompt = Instance.new("ProximityPrompt")
		prompt.ActionText, prompt.ObjectText = node.verb, Items[node.item].name
		prompt.HoldDuration = 2
		prompt.MaxActivationDistance = 8
		prompt.KeyboardKeyCode, prompt.GamepadKeyCode = Enum.KeyCode.T, Enum.KeyCode.ButtonY
		prompt.RequiresLineOfSight = false
		prompt.Parent = part
		part.Parent = folder
		prompt.Triggered:Connect(function(player)
			local character = PlayerData.get(player)
			if not character or not prompt.Enabled or not Inventory.add(character, node.item, 1) then
				return
			end
			prompt.Enabled = false
			part.Transparency, part.CanCollide = 1, false
			Quest.record(character, { kind = "gather", target = node.item })
			AnalyticsLog.step(player, "first gather")
			PlayerData.changed(player)
			task.wait(RETURN_AFTER)
			prompt.Enabled = true
			part.Transparency, part.CanCollide = 0, true
		end)
	end
end

return GatherService
