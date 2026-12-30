--!strict
-- the name of a boss, large and with no box round it, in the lower third: when it wakes, with its epithet and at the
-- side of it, and once more in the middle when it has fallen, where a line strikes it out
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local make = Theme.make
local BossTitle = {}
local COMES, GOES, STRIKES = 0.4, 0.5, 0.35
local ITALIC = Font.new("rbxasset://fonts/families/Merriweather.json", Enum.FontWeight.Regular, Enum.FontStyle.Italic)

local gui: ScreenGui? = nil
local shown: Frame? = nil
local turn = 0
local till = 0

-- true while a name stands there
function BossTitle.busy(): boolean
	return os.clock() < till
end

local function fade(root: Frame, to: number, time: number)
	local info = TweenInfo.new(time, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	for _, part in root:GetDescendants() do
		if part:IsA("TextLabel") then
			Theme.tween(part, info, { TextTransparency = to })
		elseif part:IsA("UIStroke") then
			Theme.tween(part, info, { Transparency = 0.15 + 0.85 * to })
		elseif part:IsA("Frame") and part.Name ~= "Holder" then
			Theme.tween(part, info, { BackgroundTransparency = to })
		end
	end
end

function BossTitle.hide()
	local root = shown
	shown = nil
	till = 0
	if root then
		fade(root, 1, GOES)
		task.delay(GOES, function()
			root:Destroy()
		end)
	end
end

function BossTitle.show(name: string, epithet: string?, struck: boolean, seconds: number, aside: boolean?)
	BossTitle.hide()
	local screen = gui or Theme.screen("BossTitle", 3)
	gui = screen
	turn += 1
	local mine = turn
	till = os.clock() + seconds
	local phone = Theme.phone()
	local size = if phone then 28 else 46
	local text = string.upper(name)
	local wide = math.ceil(#text * size * 0.5) + 24

	local root = make("Frame", {
		Name = "Holder",
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(if aside then 0.27 else 0.5, if phone then 0.7 else 0.72),
		Size = UDim2.fromOffset(math.max(wide, 320), size + 40),
	}, screen)
	shown = root
	local label = Theme.text(root, {
		Text = text,
		TextColor3 = Theme.white,
		TextSize = size,
		TextXAlignment = Enum.TextXAlignment.Center,
		Size = UDim2.new(1, 0, 0, size + 8),
		ZIndex = 2,
	})
	Theme.outline(label, 2)
	Theme.rule(root, UDim2.new(0.5, -wide / 2, 0, size + 12), UDim2.fromOffset(wide, 3), Theme.steel)
	if epithet then
		local under = Theme.text(root, {
			Text = epithet,
			FontFace = ITALIC,
			TextColor3 = Theme.white,
			TextSize = if phone then 14 else 19,
			TextXAlignment = Enum.TextXAlignment.Center,
			Position = UDim2.fromOffset(0, size + 19),
			Size = UDim2.new(1, 0, 0, 22),
			ZIndex = 2,
		})
		Theme.outline(under)
	end

	if not Theme.calm() then
		fade(root, 1, 0)
		fade(root, 0, COMES)
	end
	if struck then
		local line = Theme.strip(root, {
			BackgroundColor3 = Theme.white,
			Position = UDim2.new(0.5, -wide / 2, 0, (size + 8) / 2),
			Size = UDim2.fromOffset(0, 4),
			ZIndex = 4,
		}, true)
		line.Visible = false
		task.delay(COMES + 0.3, function()
			if shown == root then
				line.Visible = true
				local info = TweenInfo.new(STRIKES, Enum.EasingStyle.Quart, Enum.EasingDirection.Out)
				Theme.tween(line, info, { Size = UDim2.fromOffset(wide, 4) })
				Theme.tween(label, info, { TextColor3 = Theme.steel })
			end
		end)
	end
	-- the last blow may have the screen to itself (ScreenClear), then the name waits under it
	ScreenClear.set(screen, true)
	task.delay(seconds, function()
		if mine == turn then
			BossTitle.hide()
		end
	end)
end

return BossTitle
