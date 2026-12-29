--!strict
-- the buttons of a gamepad as the engine draws and names them, so an Xbox pad says RB where a PlayStation pad says R1
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Controls = require(ReplicatedStorage:WaitForChild("Shared").Data.Controls)

local PadSign = {}

function PadSign.held(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
end

function PadSign.image(code: string): string
	return UserInputService:GetImageForKeyCode((Enum.KeyCode :: any)[code])
end

-- the key of a skill inside a sentence
function PadSign.word(slot: string): string
	local code = if PadSign.held() then Controls.skillCode(slot) else nil
	return if code
		then Controls.padName(code, UserInputService:GetStringForKeyCode((Enum.KeyCode :: any)[code]))
		else slot
end

-- the picture of a skill's button, "" without a gamepad
function PadSign.skill(slot: string): string
	local code = if PadSign.held() then Controls.skillCode(slot) else nil
	return if code then PadSign.image(code) else ""
end

return PadSign
