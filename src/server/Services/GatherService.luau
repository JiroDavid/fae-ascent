--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Data.Items)
local Map = require(ReplicatedStorage.Shared.Data.MapLayout)
local Inventory = require(ReplicatedStorage.Shared.Rules.Inventory)
local Bounty = require(ReplicatedStorage.Shared.Rules.Bounty)
local Quest = require(ReplicatedStorage.Shared.Rules.Quest)
local Features = require(ReplicatedStorage.Shared.Features)
local PlayerData = require(script.Parent.PlayerDataService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local Reach = require(script.Parent.Reach)
local ground = require(script.Parent.Ground)

local RETURN_AFTER = 20
local STYLES: { [string]: { verb: string, size: Vector3, colour: Color3, material: Enum.Material } } = {
	carrot = {
		verb = "Pick",
		size = Vector3.new(0.9, 2, 0.9),
		colour = Color3.fromRGB(255, 140, 40),
		material = Enum.Material.SmoothPlastic,
	},
	copper_ore = {
		verb = "Mine",
		size = Vector3.new(3.5, 3, 3.5),
		colour = Color3.fromRGB(184, 115, 51),
		material = Enum.Material.Slate,
	},
	river_fish = {
		verb = "Fish",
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
	for _, spot in Map.nodes do
		local node = STYLES[spot.item]
		local part = Instance.new("Part")
		part.Name = spot.item
		part.Anchored = true
		part.Size, part.Color, part.Material = node.size, node.colour, node.material
		part.CFrame = CFrame.new(spot.x, math.max(ground(spot.x, spot.z), Map.GROUND) + node.size.Y / 2, spot.z)
		local prompt = Instance.new("ProximityPrompt")
		prompt.ActionText, prompt.ObjectText = node.verb, Items[spot.item].name
		prompt.HoldDuration = 2
		prompt.MaxActivationDistance = 8
		prompt.KeyboardKeyCode, prompt.GamepadKeyCode = Enum.KeyCode.T, Enum.KeyCode.DPadUp
		prompt.RequiresLineOfSight = false
		prompt.Parent = part
		part.Parent = folder
		prompt.Triggered:Connect(function(player)
			if not Reach.near(player, part.Position, prompt.MaxActivationDistance) then
				return
			end
			local character = PlayerData.get(player)
			if not character or not prompt.Enabled or not Inventory.add(character, spot.item, 1) then
				return
			end
			prompt.Enabled = false
			part.Transparency, part.CanCollide = 1, false
			if Features.Quests then
				Quest.record(character, { kind = "gather", target = spot.item })
				Bounty.record(character, { kind = "gather", target = spot.item })
			end
			AnalyticsLog.step(player, "first gather")
			PlayerData.changed(player)
			task.wait(RETURN_AFTER)
			prompt.Enabled = true
			part.Transparency, part.CanCollide = 0, true
		end)
	end
end

return GatherService
