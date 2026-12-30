--!strict
-- a boss's rare trophy (Data/Gear) has fallen: its finder sees it rise from the body (FindReveal), and
-- everybody on the server reads one line
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Features = require(Shared.Features)
if not (Features.Combat and Features.NewMobs) then
	return
end
local ItemModel = require(Shared.ItemModel)
local Items = require(Shared.Data.Items)
local Gear = require(Shared.Rules.Gear)
local Net = require(Shared.Net)
local FindReveal = require(script.Parent:WaitForChild("FindReveal"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local CRIMSON = Color3.fromRGB(196, 44, 52)

Net.event("GearFind").OnClientEvent:Connect(function(userId: number, name: string, item: string, at: Vector3)
	local row, set = Items[item], Gear.of(item)
	if not row or not set then
		return
	end
	if userId == Players.LocalPlayer.UserId then
		local prop = ItemModel.prop(item)
		if prop then
			-- it lies to -z as a weapon does
			prop.Size *= 0.8
		end
		FindReveal.show({
			at = at,
			pieces = if prop then { { part = prop, offset = CFrame.identity, left = false } } else {},
			colour = CRIMSON,
			small = true,
		})
	end
	TopLine.say(`{name} found {row.name}, of the {set.name} set`, Theme.gold, 4)
end)
