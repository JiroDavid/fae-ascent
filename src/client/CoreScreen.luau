--!strict
-- the one place that switches parts of Roblox's own interface, see Rules/CoreUi
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local CoreUi = require(ReplicatedStorage:WaitForChild("Shared").Rules.CoreUi)

local function set(name: string, on: boolean)
	StarterGui:SetCoreGuiEnabled((Enum.CoreGuiType :: any)[name], on)
end
for _, name in CoreUi.NEVER do
	set(name, false)
end

return CoreUi.keeper(function(name)
	return StarterGui:GetCoreGuiEnabled((Enum.CoreGuiType :: any)[name])
end, set)
