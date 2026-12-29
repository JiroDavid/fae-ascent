--!strict
-- lab only: no sound at all while workspace has the attribute LabQuiet, for tests at night. Everything still plays into
-- the void, only the wires to the speakers are cut
local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")

if workspace:GetAttribute("LabQuiet") ~= true then
	return
end

local function cut(found: Instance)
	if found:IsA("Wire") then
		local function check()
			local target = found.TargetInstance
			if target and target:IsA("AudioDeviceOutput") then
				task.defer(found.Destroy, found)
			end
		end
		check()
		found:GetPropertyChangedSignal("TargetInstance"):Connect(check)
	elseif found:IsA("Sound") then
		found.Volume = 0
	end
end

for _, root in { SoundService, workspace, Players.LocalPlayer } :: { Instance } do
	root.DescendantAdded:Connect(cut)
	for _, found in root:GetDescendants() do
		cut(found)
	end
end
