--!strict
-- what this place runs, read from BoolValues in ReplicatedStorage. The lab place (lab/default.project.json) has LabMode,
-- which turns combat on together with the lab's own tools. The main place (default.project.json) has six switches:
-- CombatMode (weapons, skills, mobs, status effects), QuestsMode, RoutesMode (the markers for hopping over roofs) and
-- ArenasMode (what stands round the two bosses), BookMode (Rules/Book, needs combat) and NpcBlocksMode (the people
-- of the isles on the six block body). NewMobs puts the new enemies into the main map (Data/NewMobs and the infected
-- forest), always on in the lab. Every combat entry script returns early on Features.Combat == false. Quest progress stays in the saves
-- either way. The order to switch them on: docs/MAIN_MAP_SWITCH.md
local Features = {}

local function on(storage: Instance?, name: string): boolean
	local flag = storage and storage:FindFirstChild(name)
	return flag ~= nil and flag:IsA("BoolValue") and flag.Value == true
end

function Features.read(storage: Instance?): {
	Lab: boolean,
	Combat: boolean,
	Quests: boolean,
	Routes: boolean,
	Arenas: boolean,
	Book: boolean,
	NpcBlocks: boolean,
	NewMobs: boolean,
	OpeningMode: boolean,
	TrainingMode: boolean,
}
	local lab = on(storage, "LabMode")
	local opening = on(storage, "CombatMode") and on(storage, "QuestsMode") and on(storage, "OpeningMode")
	return {
		Lab = lab,
		Combat = lab or on(storage, "CombatMode"),
		Quests = on(storage, "QuestsMode"),
		-- the lab has a course of its own (lab/server/Course.server.luau)
		Routes = not lab and on(storage, "RoutesMode"),
		Arenas = not lab and on(storage, "ArenasMode"),
		-- the Tally, rare prizes and the slips. It counts fights, so there is none without combat
		Book = lab or (on(storage, "CombatMode") and on(storage, "BookMode")),
		-- the people of the isles on the six block body (docs/combat/BLOCK_NPC.md). The lab has a row of its own for them
		NpcBlocks = on(storage, "NpcBlocksMode"),
		NewMobs = lab or on(storage, "NewMobs"),
		-- the first ten minutes: the fight at the gate and the quests in their new order (Rules/Opening). The lab plays
		-- it only when asked (workspace LabOpening)
		OpeningMode = lab or opening,
		-- the way to his homeland between the gate and the first job (Rules/Training). The lab plays it only when asked
		-- (workspace LabTraining)
		TrainingMode = lab or (opening and on(storage, "TrainingMode")),
	}
end

local storage: Instance? = nil
-- Lune tests load this file without a DataModel
if typeof(game) == "Instance" then
	-- a client script can start before the place has finished arriving
	if game:GetService("RunService"):IsClient() and not game:IsLoaded() then
		game.Loaded:Wait()
	end
	storage = game:GetService("ReplicatedStorage")
end
local state = Features.read(storage)
Features.Lab = state.Lab
Features.Combat = state.Combat
Features.Quests = state.Quests
Features.Routes = state.Routes
Features.Arenas = state.Arenas
Features.Book = state.Book
Features.NpcBlocks = state.NpcBlocks
Features.NewMobs = state.NewMobs
Features.OpeningMode = state.OpeningMode
Features.TrainingMode = state.TrainingMode

return Features
