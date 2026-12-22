--!strict
local Services = script.Services
local PlayerData = require(Services.PlayerDataService)
local AnalyticsLog = require(Services.AnalyticsLog)

PlayerData.start()
game:GetService("Players").PlayerAdded:Connect(function(player)
	AnalyticsLog.step(player, "join")
end)
require(Services.CharacterService).start()
local mobs = require(Services.MobService).start()
require(Services.CombatService).start(mobs)
require(Services.SkillService).start()
require(Services.NpcService).start()
require(Services.GatherService).start()
require(Services.ForgeHazard).start()
require(Services.SeatService).start()
require(Services.DrinkService).start()
require(Services.NpcRigService).start()
