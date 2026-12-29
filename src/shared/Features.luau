--!strict
-- what this place runs, read from BoolValues in ReplicatedStorage. The lab place (lab/default.project.json) has LabMode,
-- which turns combat on together with the lab's own tools. The main place (default.project.json) has four switches:
-- CombatMode (weapons, skills, mobs, status effects), QuestsMode, RoutesMode (the markers for hopping over roofs) and
-- ArenasMode (what stands round the two bosses). Every combat entry script returns early on Features.Combat == false. Quest progress stays in the saves
-- either way. The order to switch them on: docs/MAIN_MAP_SWITCH.md
local Features = {}

local function on(storage: Instance?, name: string): boolean
	local flag = storage and storage:FindFirstChild(name)
	return flag ~= nil and flag:IsA("BoolValue") and flag.Value == true
end

function Features.read(
	storage: Instance?
): { Lab: boolean, Combat: boolean, Quests: boolean, Routes: boolean, Arenas: boolean }
	local lab = on(storage, "LabMode")
	return {
		Lab = lab,
		Combat = lab or on(storage, "CombatMode"),
		Quests = on(storage, "QuestsMode"),
		-- the lab has a course of its own (lab/server/Course.server.luau)
		Routes = not lab and on(storage, "RoutesMode"),
		Arenas = not lab and on(storage, "ArenasMode"),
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

return Features
