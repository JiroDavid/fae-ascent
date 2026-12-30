--!strict
-- the row of small runes in the top strip beside Roblox's own buttons, one for each window
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local HudLayout = require(ReplicatedStorage:WaitForChild("Shared").Rules.HudLayout)
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local make = Theme.make
local ORDER = { Bag = 1, Attributes = 2, Skills = 3, Quests = 4, Tally = 5, Map = 6, Menu = 7 }

local gui = Theme.screen("MenuBar", 3, { ScreenInsets = Enum.ScreenInsets.TopbarSafeInsets })
local row = make("Frame", {
	Name = "MenuRow",
	AnchorPoint = Vector2.new(1, 0),
	BackgroundTransparency = 1,
	Position = UDim2.new(1, -6, 0, 4),
	Size = UDim2.fromOffset(HudLayout.MENU.w, HudLayout.MENU.h),
}, gui)
make("UIListLayout", {
	FillDirection = Enum.FillDirection.Horizontal,
	HorizontalAlignment = Enum.HorizontalAlignment.Right,
	Padding = UDim.new(0, 1),
	SortOrder = Enum.SortOrder.LayoutOrder,
}, row)

local MenuBar = {}
local badges: { [string]: TextLabel } = {}

-- `action` gets pressed by the button too; its first key is written under the rune while there is a keyboard
function MenuBar.add(name: string, glyph: string, action: InputAction, key: string): TextButton
	local b = make("TextButton", {
		Name = name,
		BackgroundTransparency = 1,
		LayoutOrder = ORDER[name] or 9,
		Size = UDim2.fromOffset(44, 50),
		Text = "",
	}, row) :: TextButton
	local plate = make("Frame", {
		BackgroundTransparency = 1,
		Size = UDim2.new(1, 0, 0, 40),
	}, b)
	local stone = Theme.diamond(plate, UDim2.fromScale(0.5, 0.5), if Theme.compact() then 33 else 38, Theme.night)
	stone.BackgroundTransparency = 0.12
	local edge = Theme.border(stone, Theme.steel, 1.2)
	Glyph.draw(plate, glyph, 17, Theme.panel, Theme.night)
	local letter = Theme.text(b, {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, 2),
		Size = UDim2.fromOffset(30, 15),
		Text = key,
		TextColor3 = Theme.white,
		TextSize = 13,
		TextXAlignment = Enum.TextXAlignment.Center,
		ZIndex = 3,
	})
	Theme.outline(letter)
	local sign = make("ImageLabel", {
		Name = "PadSign",
		AnchorPoint = Vector2.new(0.5, 1),
		BackgroundTransparency = 1,
		Position = UDim2.new(0.5, 0, 1, 4),
		Size = UDim2.fromOffset(18, 18),
		ZIndex = 3,
	}, b)
	local function keys()
		letter.Visible = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
		sign.Visible, sign.Image = false, ""
		if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
			for _, binding in action:GetChildren() do
				local code = if binding:IsA("InputBinding") then binding.KeyCode else nil
				if code and (string.find(code.Name, "^DPad") or string.find(code.Name, "^Button")) then
					sign.Visible, sign.Image = true, UserInputService:GetImageForKeyCode(code)
				end
			end
		end
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(keys)
	keys()
	b.MouseEnter:Connect(function()
		edge.Color, letter.Text = Theme.gold, name
	end)
	b.MouseLeave:Connect(function()
		edge.Color, letter.Text = Theme.steel, key
	end)
	Theme.press(b, plate)
	make("InputBinding", { UIButton = b }, action)

	local badge = Theme.text(b, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundColor3 = Theme.accent,
		BackgroundTransparency = 0,
		Position = UDim2.new(1, -8, 0, 8),
		Size = UDim2.fromOffset(18, 16),
		TextColor3 = Theme.white,
		TextSize = 12,
		TextXAlignment = Enum.TextXAlignment.Center,
		Visible = false,
		ZIndex = 4,
	})
	badges[name] = badge
	return b
end

local wanted: { [string]: string? } = {}
local coming: { [string]: boolean } = {}
local function put(name: string)
	local badge, text = badges[name], wanted[name]
	badge.Visible, badge.Text = text ~= nil, text or ""
end

-- a small number on a rune, nil takes it away. A new one waits until the victory, the level and the skill have been said
function MenuBar.badge(name: string, text: string?)
	local badge = badges[name]
	if not badge then
		return
	end
	wanted[name] = text
	if not text or badge.Visible then
		put(name)
	elseif not coming[name] then
		coming[name] = true
		task.spawn(function()
			repeat
				task.wait(0.15)
			until not TopLine.great()
			coming[name] = nil
			put(name)
		end)
	end
end

return MenuBar
