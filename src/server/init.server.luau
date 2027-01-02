--!strict
local Services = script.Services
local Features = require(game:GetService("ReplicatedStorage").Shared.Features)
local PlayerData = require(Services.PlayerDataService)
local AnalyticsLog = require(Services.AnalyticsLog)

PlayerData.start()
AnalyticsLog.start()
-- loads from Roblox, nothing waits for it
task.spawn(require(Services.ItemAssets).start)
require(Services.CharacterService).start()
require(Services.BeatenService).start()
require(Services.KnockService).start()
require(Services.CampService).start()
-- the client's movement waits for its remote, so it runs with and without combat
require(Services.DodgeService).start()
require(Services.MoveGuard).start()
require(Services.LookService).start()
-- the baked Forge still holds violet glow from an older kit
task.spawn(require(script.Map.ForgePalette).run)
-- before the arenas: it moves the oni's and the wendigo's homes
if Features.NewMobs then
	require(script.Map.CloisterHome).build()
	require(script.Map.BoarHome).build()
	require(script.Map.WolfHome).build()
end
-- the ruin and the briars round the two bosses, with or without a fight in them
if Features.Arenas then
	require(script.Map.ArenaBuild).build()
end
if Features.NewMobs then
	require(script.Map.InfectedForest).build()
end
-- mobs, combat and status effects are built and tested in the lab (lab/README.md) until they come back
if Features.Combat then
	require(Services.CombatAssets).ensure()
	-- MobService reads the markers when it starts, so they come first
	if not Features.Lab then
		require(script.Map.SpawnMarks).build()
	end
	require(script.Map.InfectedBuild).share()
	local mobs = require(Services.MobService).start()
	require(Services.CombatService).start(mobs)
	require(Services.FinisherService).start(require(Services.MobService))
	if Features.OpeningMode then
		local training = if Features.TrainingMode then require(Services.TrainingService) else nil
		if training then
			training.start(require(Services.MobService))
		end
		require(Services.OpeningService).start(require(Services.MobService), training)
	end
end
require(Services.SkillService).start()
if Features.Book then
	require(Services.BookService).start()
end
-- quest offers, hand-ins and the smith's craft; without it the quest NPCs talk through NpcTalk.client
if Features.Quests then
	require(Services.NpcService).start()
	require(Services.SightService).start()
end
require(Services.GatherService).start()
require(Services.ForgeHazard).start()
require(Services.SeatService).start()
require(Services.DrinkService).start()
-- lays the piers, which some of the people stand on
require(Services.FerryService).start()
require(Services.NpcRigService).start()
-- after the people and the ferry, some of which must not be climbed
if Features.Routes then
	require(script.Map.PerchRoutes).build()
end
if game:GetService("RunService"):IsStudio() then
	local WorldMap = require(game:GetService("ReplicatedStorage").Shared.Data.WorldMap)
	task.spawn(require(script.Map.WorldSample).warn, WorldMap)
end
