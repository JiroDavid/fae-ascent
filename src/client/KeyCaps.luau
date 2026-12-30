--!strict
-- which key does what on the device in hand, as the caps of TopLine.step. Read from the actions themselves, so a line
-- never names a key that does something else
local UserInputService = game:GetService("UserInputService")

local KeyCaps = {}

export type Device = "keys" | "pad" | "touch"
export type Cap = { text: string?, code: Enum.KeyCode?, glyph: string? }

local NAMES: { [string]: string } = {
	LeftShift = "Shift",
	LeftControl = "Ctrl",
	LeftAlt = "Alt",
	MouseLeftButton = "Click",
	MouseRightButton = "Right click",
}

function KeyCaps.device(): Device
	local now = UserInputService.PreferredInput
	return if now == Enum.PreferredInput.Touch
		then "touch"
		elseif now == Enum.PreferredInput.Gamepad then "pad"
		else "keys"
end

local function actionOf(owner: string, name: string): InputAction?
	local holder = script.Parent:FindFirstChild(owner)
	for _, context in if holder then holder:GetChildren() else {} do
		local action = context:IsA("InputContext") and context:FindFirstChild(name)
		if action and action:IsA("InputAction") then
			return action
		end
	end
	return nil
end

-- owner: the script that holds the action, "Combat" or "Movement"
function KeyCaps.of(owner: string, name: string, pad: boolean): Cap?
	local action = actionOf(owner, name)
	for _, binding in if action then action:GetChildren() else {} do
		local code = binding:IsA("InputBinding") and binding.KeyCode
		if code and code.Value ~= 0 then
			local ofPad = string.find(code.Name, "^Button") ~= nil or string.find(code.Name, "^DPad") ~= nil
			if ofPad == pad then
				local cap: Cap = {}
				if pad then
					cap.code = code
				else
					cap.text = NAMES[code.Name] or code.Name
				end
				return cap
			end
		end
	end
	return nil
end

return KeyCaps
