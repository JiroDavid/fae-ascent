--!strict
-- the news of a boss's rare trophy (Data/Gear): the one drop the whole server hears of, see client/GearFind
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Gear = require(ReplicatedStorage.Shared.Rules.Gear)

local GearService = {}

-- fallen: what this player was paid; at: the ground under the body
function GearService.fell(player: Player, fallen: { [string]: number }, at: Vector3)
	for item in fallen do
		if Gear.of(item) then
			Net.event("GearFind"):FireAllClients(player.UserId, player.DisplayName, item, at)
		end
	end
end

-- the client waits for the event
function GearService.start()
	Net.event("GearFind")
end

return GearService
