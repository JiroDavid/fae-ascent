--!strict
-- what this place runs. The main game leaves combat out (weapons, skills, mobs, status effects) until it is
-- built and tested in the lab; the lab place (lab/default.project.json) turns it on with a BoolValue
-- ReplicatedStorage.LabMode set to true. Every combat entry script returns early on Features.Combat == false.
-- Quests are off in both places while the main game is about map design: a BoolValue ReplicatedStorage.QuestsMode set
-- to true brings them back. Quest progress stays in the saves either way.
local Features = {}

local function on(storage: Instance?, name: string): boolean
	local flag = storage and storage:FindFirstChild(name)
	return flag ~= nil and flag:IsA("BoolValue") and flag.Value == true
end

function Features.read(storage: Instance?): { Lab: boolean, Combat: boolean, Quests: boolean }
	local lab = on(storage, "LabMode")
	return { Lab = lab, Combat = lab, Quests = on(storage, "QuestsMode") }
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

return Features
