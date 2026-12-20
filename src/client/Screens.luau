--!strict
-- one big window at a time, so menus never stack and UIOpen always matches what is on screen
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local Theme = require(script.Parent:WaitForChild("Theme"))

local TOP_BAR = 58

local player = Players.LocalPlayer
local current: GuiObject? = nil
local locked = false

local Screens = {}

-- a centred panel that shrinks to fit small screens; full ones also use the space beside the top bar
function Screens.window(gui: ScreenGui, size: Vector2, full: boolean?): Frame
	local frame = Theme.panelFrame(gui, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(size.X, size.Y),
		BackgroundTransparency = 0,
		Active = true,
		Visible = false,
	})
	local scale = Theme.make("UIScale", {}, frame)
	local camera = workspace.CurrentCamera
	local function fit()
		local view = camera.ViewportSize
		local height = if full then view.Y else view.Y - TOP_BAR
		scale.Scale =
			math.clamp(math.min(view.X / (size.X + 24), height / (size.Y + 12)), 0.4, if full then 1.6 else 1.25)
	end
	camera:GetPropertyChangedSignal("ViewportSize"):Connect(fit)
	fit()
	return frame
end

-- a locked window stays up until Screens.hide, whatever else is pressed
function Screens.show(window: GuiObject, lock: boolean?)
	if locked and current ~= window then
		return
	end
	if current and current ~= window then
		current.Visible = false
	end
	current, locked = window, lock == true
	window.Visible = true
	player:SetAttribute("UIOpen", true)
	if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		GuiService:Select(window)
	end
end

function Screens.hide(window: GuiObject)
	if current ~= window then
		return
	end
	current, locked = nil, false
	window.Visible = false
	GuiService.SelectedObject = nil
	player:SetAttribute("UIOpen", false)
end

function Screens.toggle(window: GuiObject)
	if current ~= window then
		Screens.show(window)
	elseif not locked then
		Screens.hide(window)
	end
end

return Screens
