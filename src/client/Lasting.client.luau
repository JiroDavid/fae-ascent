--!strict
-- small stones over the health bar for what works on you for a while (Rules/Lasting): the picture of the drink or a sign,
-- how many enemies or seconds are left, and what it does on hover or tap
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Combat then
	return
end
local Net = require(Shared.Net)
local HudLayout = require(Shared.Rules.HudLayout)
local Lasting = require(Shared.Rules.Lasting)
local Progression = require(Shared.Rules.Progression)
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local player = Players.LocalPlayer
local make = Theme.make
local CENTRE = Vector2.new(0.5, 0.5)
local STONE = HudLayout.LASTING
local STEP = HudLayout.LASTING_STEP
local LOOK = 0.2
local IN = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local OUT = TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
local MOVE = TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

local gui = Theme.screen("Lasting", 3)
local row = make("Frame", { Name = "Lasting", BackgroundTransparency = 1, Size = UDim2.fromOffset(STONE, STONE) }, gui)
local rowScale = make("UIScale", {}, row)
local tip = make("Frame", {
	Name = "LastingTip",
	BackgroundColor3 = Theme.night,
	BackgroundTransparency = 0.08,
	BorderSizePixel = 0,
	Visible = false,
	ZIndex = 5,
}, gui)
Theme.round(tip, Theme.TAG)
Theme.border(tip, Theme.steel, 1)
local tipText = Theme.text(tip, {
	Position = UDim2.fromOffset(8, 2),
	RichText = true,
	Size = UDim2.new(1, -16, 1, -4),
	TextColor3 = Theme.white,
	TextSize = 14,
	TextWrapped = true,
	ZIndex = 6,
})

type Stone = { hold: TextButton, scale: UIScale, count: TextLabel, entry: Lasting.Entry }
local stones: { [string]: Stone } = {}
local told: string? = nil
local tapped = 0
local profile: Progression.Profile? = nil

local function tell(id: string?)
	local stone = if id then stones[id] else nil
	told = if stone then id else nil
	tip.Visible = stone ~= nil
	if stone then
		tipText.Text = `<font color="#e6b450">{stone.entry.name}</font>  {stone.entry.words}`
	end
end

local function add(entry: Lasting.Entry, at: number): Stone
	local hold = make("TextButton", {
		Name = entry.id,
		AnchorPoint = CENTRE,
		AutoButtonColor = false,
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(at, STONE / 2),
		Selectable = false,
		Size = UDim2.fromOffset(STEP, STEP),
		Text = "",
	}, row) :: TextButton
	local calm = GuiService.ReducedMotionEnabled
	local scale = make("UIScale", { Scale = if calm then 1 else 0.3 }, hold)
	local edge = Theme.border(
		Theme.diamond(hold, UDim2.fromScale(0.5, 0.5), STONE / math.sqrt(2) + 2, Theme.night),
		if entry.item or entry.glyph == "cup" then Theme.gold else Theme.steel,
		1.5
	)
	local art = make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(24, 24),
		ZIndex = 2,
	}, hold)
	local drawn = false
	if entry.item then
		local picture = ItemPicture(art, entry.item, { Size = UDim2.fromScale(1, 1), ZIndex = 2 })
		-- without a model the picture is only the sign of its sort, a cup says more
		drawn = picture:FindFirstChild("Glyph") == nil
		if not drawn then
			picture:Destroy()
		end
	end
	if not drawn then
		Glyph.draw(art, entry.glyph, 17, Theme.panel, Theme.night, 2)
	end
	local count = Theme.text(hold, {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, 1),
		Size = UDim2.fromOffset(STEP, 15),
		TextColor3 = Theme.white,
		TextSize = 14,
		TextXAlignment = Enum.TextXAlignment.Center,
		ZIndex = 4,
	})
	Theme.outline(count)
	if not calm then
		Theme.tween(scale, IN, { Scale = 1 })
		edge.Thickness = 4
		Theme.tween(edge, OUT, { Thickness = 1.5 })
	end
	hold.MouseEnter:Connect(function()
		tell(entry.id)
	end)
	hold.MouseLeave:Connect(function()
		if told == entry.id and not Theme.touch() then
			tell(nil)
		end
	end)
	hold.Activated:Connect(function()
		tapped += 1
		local mine = tapped
		tell(entry.id)
		task.delay(4, function()
			if mine == tapped then
				tell(nil)
			end
		end)
	end)
	return { hold = hold, scale = scale, count = count, entry = entry }
end

local function remove(stone: Stone)
	if told == stone.entry.id then
		tell(nil)
	end
	if GuiService.ReducedMotionEnabled then
		stone.hold:Destroy()
		return
	end
	Theme.tween(stone.scale, OUT, { Scale = 0 })
	task.delay(OUT.Time, function()
		stone.hold:Destroy()
	end)
end

local function refresh()
	local char = player.Character
	local list = Lasting.list(profile, function(name)
		return if char then char:GetAttribute(name) else nil
	end, function(name)
		return player:GetAttribute(name)
	end, workspace:GetServerTimeNow())
	local seen: { [string]: boolean } = {}
	for i, entry in list do
		seen[entry.id] = true
		local at = (i - 0.5) * STEP
		local stone = stones[entry.id]
		if not stone then
			stone = add(entry, at)
			stones[entry.id] = stone
		elseif stone.hold.Position.X.Offset ~= at then
			Theme.tween(stone.hold, MOVE, { Position = UDim2.fromOffset(at, STONE / 2) })
		end
		stone.entry = entry
		if stone.count.Text ~= entry.left then
			stone.count.Text = entry.left
			if told == entry.id then
				tell(entry.id)
			end
		end
	end
	for id, stone in stones do
		if not seen[id] then
			stones[id] = nil
			remove(stone)
		end
	end
end

Theme.onDevice(function()
	local view = Theme.view()
	if Theme.phone() then
		-- under the name of the place, beside the small map: the sword is in the top bar there
		rowScale.Scale = 1
		row.Position = UDim2.fromOffset(78, 26)
		tip.AnchorPoint, tip.Position, tip.Size = Vector2.zero, UDim2.fromOffset(78, 66), UDim2.fromOffset(230, 38)
	elseif Theme.touch() then
		-- over the sword in the middle of the lower edge of a tablet
		local scale = Theme.hudScale() * 0.95
		local left = view.X / 2 - 128 * scale
		rowScale.Scale = scale
		row.Position = UDim2.new(0, left, 1, -20 - (72 + STONE) * scale)
		tip.AnchorPoint = Vector2.new(0, 1)
		tip.Position = UDim2.new(0, left, 1, -26 - (72 + STONE) * scale)
		tip.Size = UDim2.fromOffset(300, 38)
	else
		local at, floor = HudLayout.keys(view.X, view.Y), view.Y - HudLayout.BAR
		rowScale.Scale = at.scale
		row.Position = UDim2.new(0, at.lasting.x, 1, at.lasting.y - floor)
		tip.AnchorPoint = Vector2.zero
		tip.Position = UDim2.new(0, at.lastingTip.x, 1, at.lastingTip.y - floor)
		tip.Size = UDim2.fromOffset(at.lastingTip.w, at.lastingTip.h)
	end
end)

player:GetAttributeChangedSignal("UIOpen"):Connect(function()
	ScreenClear.set(gui, not (player:GetAttribute("UIOpen") == true and Theme.compact()))
end)
Net.event("ProfileChanged").OnClientEvent:Connect(function(data: { character: Progression.Profile })
	profile = data.character
	refresh()
end)
local wait = 0
RunService.Heartbeat:Connect(function(dt: number)
	wait += dt
	if wait >= LOOK then
		wait = 0
		refresh()
	end
end)
Net.event("Ready"):FireServer()
