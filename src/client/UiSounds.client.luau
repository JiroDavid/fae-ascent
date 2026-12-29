--!strict
-- a tick for every button there is or will be, so no menu has to think of it. A button that wants something else gets the
-- attribute Sound with the name of a cue, and "none" makes it silent (the buttons one fights with)
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local Sfx = require(script.Parent:WaitForChild("Sfx"))

local gui = Players.LocalPlayer:WaitForChild("PlayerGui")

local function listen(one: Instance)
	if not one:IsA("GuiButton") or one:FindFirstAncestor("TouchGui") then
		return
	end
	one.Activated:Connect(function()
		local cue = one:GetAttribute("Sound")
		Sfx.play(if type(cue) == "string" then cue else "ui_click")
	end)
	one.MouseEnter:Connect(function()
		if
			UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
			and one:GetAttribute("Sound") ~= "none"
		then
			Sfx.play("ui_hover")
		end
	end)
end

gui.DescendantAdded:Connect(listen)
for _, one in gui:GetDescendants() do
	listen(one)
end
