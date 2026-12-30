--!strict
-- passes on where a player looks, so that others see his head turn (client/BodyLook). Only seen, nothing hangs on it
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local HeadLook = require(Shared.Rules.HeadLook)
local Net = require(Shared.Net)
local RateLimit = require(Shared.Rules.RateLimit)

local LookService = {}

local times: { [Player]: { number } } = {}

function LookService.start()
	local look = Net.unreliable("Look")
	look.OnServerEvent:Connect(function(player: Player, yaw: unknown, pitch: unknown)
		-- a message may still come in after he has left
		if player.Parent ~= Players or not HeadLook.check(yaw, pitch) then
			return
		end
		local mine = times[player] or {}
		times[player] = mine
		if not RateLimit.allow(mine, os.clock(), HeadLook.LIMIT, 1) then
			return
		end
		local char = player.Character
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		if not char or not hum or hum.Health <= 0 then
			return
		end
		local here = char:GetPivot().Position
		for _, other in Players:GetPlayers() do
			local eye = other.Character
			if other ~= player and eye and (eye:GetPivot().Position - here).Magnitude < HeadLook.SEEN then
				look:FireClient(other, char, yaw, pitch)
			end
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		times[player] = nil
	end)
end

return LookService
