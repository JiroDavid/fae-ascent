--!strict
-- who stands at which place of Data/Sights. The server looks for itself, the client never says where it is
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Quest = require(ReplicatedStorage.Shared.Rules.Quest)
local Visit = require(ReplicatedStorage.Shared.Rules.Visit)
local PlayerData = require(script.Parent.PlayerDataService)

local EVERY = 1

local SightService = {}

function SightService.look(player: Player)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local character = PlayerData.get(player)
	if not character or not hum or hum.Health <= 0 or not root or not root:IsA("BasePart") then
		return
	end
	-- a passenger of the ferry is held in place, he has not arrived anywhere yet
	local id = if root.Anchored then nil else Visit.at(root.Position.X, root.Position.Y, root.Position.Z)
	if not id then
		return
	end
	-- on every look, not only on the way in: the job may have been taken right here
	local new = not character.discovered[id]
	character.discovered[id] = true
	if #Quest.record(character, { kind = "visit", target = id }) > 0 or new then
		PlayerData.changed(player)
	end
end

function SightService.start()
	task.spawn(function()
		while true do
			task.wait(EVERY)
			for _, player in Players:GetPlayers() do
				SightService.look(player)
			end
		end
	end)
end

return SightService
