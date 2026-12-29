--!strict
-- the blade of a boss at the top of the screen: its name, its health with the piece it just lost, a stone at every
-- phase, and under it the stance that fills until it goes to its knee. Takes the place of the objective for the fight.
-- When he falls it runs empty and breaks in two, and only then the victory card comes
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Combat then
	return
end
local Flinch = require(Shared.Rules.Flinch)
local HudLayout = require(Shared.Rules.HudLayout)
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
local BossFeed = require(script.Parent:WaitForChild("BossFeed"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local make = Theme.make
local EVERY = 0.1
-- seconds after the last blow: empty by then, broken, gone
local EMPTY, GONE = 0.7, 1.25

local gui = Theme.screen("BossBar", 3, { Enabled = false })
local holder = make("Frame", {
	Name = "Boss",
	AnchorPoint = Vector2.new(0.5, 0),
	BackgroundTransparency = 1,
}, gui)
local name = Theme.text(holder, {
	TextColor3 = Theme.white,
	TextXAlignment = Enum.TextXAlignment.Center,
	ZIndex = 6,
})
Theme.outline(name)
local nameEdge = name:FindFirstChildOfClass("UIStroke") :: UIStroke
local rim = Theme.strip(holder, { BackgroundColor3 = Theme.steel }, true)
local track = Theme.strip(rim, {
	BackgroundColor3 = Theme.deep,
	Position = UDim2.fromOffset(1, 2),
	Size = UDim2.new(1, -2, 1, -4),
	ZIndex = 2,
}, true)
local lag = Theme.strip(track, { BackgroundColor3 = Theme.white, Size = UDim2.fromScale(1, 1), ZIndex = 2 }, true)
local fill = Theme.strip(track, { BackgroundColor3 = Theme.danger, Size = UDim2.fromScale(1, 1), ZIndex = 3 }, true)
local stance = Theme.strip(holder, { BackgroundColor3 = Theme.deep }, true)
local filled = Theme.strip(stance, {
	AnchorPoint = Vector2.new(0.5, 0),
	BackgroundColor3 = Theme.steel,
	Position = UDim2.fromScale(0.5, 0),
	Size = UDim2.fromScale(0, 1),
	Visible = false,
	ZIndex = 2,
}, true)

local function arrange()
	local phone = Theme.phone()
	local view = Theme.view()
	local top = HudLayout.top(view.X, view.Y, { boss = true })
	local box = top.boss :: HudLayout.Box
	-- a low window gets a thinner blade
	local function grow(small: number, large: number): number
		return small + (large - small) * top.room
	end
	holder.Position = UDim2.new(0.5, 0, 0, if phone then 1 else box.y)
	holder.Size = UDim2.fromOffset(if phone then 290 else box.w, if phone then 27 else box.h)
	-- a phone has one line for it, so the name stands on the blade
	name.Position = UDim2.fromOffset(if phone then 12 else 0, 0)
	name.Size = UDim2.new(1, 0, 0, if phone then 19 else grow(18, 24))
	name.TextXAlignment = if phone then Enum.TextXAlignment.Left else Enum.TextXAlignment.Center
	name.TextSize = if phone then 14 else math.floor(grow(15, 20))
	local y = if phone then 0 else grow(20, 26)
	local high = if phone then 19 else grow(10, 16)
	rim.Position, rim.Size = UDim2.fromOffset(0, y), UDim2.new(1, 0, 0, high)
	stance.Position = UDim2.new(0.2, 0, 0, y + high + 3)
	stance.Size = UDim2.new(0.6, 0, 0, if phone then 5 else grow(3, 5))
end
Theme.onDevice(arrange)

local stones: { { at: number, stone: Frame } } = {}
local function mark(marks: { number })
	for _, old in stones do
		old.stone:Destroy()
	end
	table.clear(stones)
	for _, at in marks do
		if at > 0 and at < 1 then
			local stone = Theme.diamond(track, UDim2.fromScale(at, 0.5), 12, Theme.steel, 5)
			Theme.border(stone, Theme.deep, 1.5)
			table.insert(stones, { at = at, stone = stone })
		end
	end
end

local model: Model? = nil
local phase = 0
local health, before, shown, from, since, struck = 1, 1, 1, 1, 0, 1
local wait = 0

---------------------------------------------------------------- his end

type Piece = { body: Frame, at: UDim2, drift: Vector2, turn: number, spin: number }
local on = false
-- seconds since he fell
local ending: number? = nil
local pieces: { Piece } = {}

local function crack()
	local still = Theme.calm()
	local function piece(body: Frame, x: number, y: number, spin: number)
		table.insert(pieces, {
			body = body,
			at = body.Position,
			drift = if still then Vector2.zero else Vector2.new(x, y),
			turn = body.Rotation,
			spin = if still then 0 else spin,
		})
	end
	for side = -1, 1, 2 do
		local half = make("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			BackgroundTransparency = 1,
			Position = UDim2.new(0.5 + side * 0.25, side * 2, 0, rim.Position.Y.Offset + rim.Size.Y.Offset / 2),
			Size = UDim2.new(0.5, -4, 0, rim.Size.Y.Offset),
		}, holder)
		local steel = Theme.strip(half, { BackgroundColor3 = Theme.steel, Size = UDim2.fromScale(1, 1) }, true)
		Theme.strip(steel, {
			BackgroundColor3 = Theme.deep,
			Position = UDim2.fromOffset(1, 2),
			Size = UDim2.new(1, -2, 1, -4),
			ZIndex = 2,
		}, true)
		piece(half, side * 16, 9, side * 3)
	end
	for i, entry in stones do
		local at = UDim2.new(entry.at, 0, 0, rim.Position.Y.Offset + rim.Size.Y.Offset / 2)
		piece(Theme.diamond(holder, at, 12, Theme.steel, 6), if i % 2 == 0 then 10 else -8, 30, 80)
	end
	rim.Visible, stance.Visible = false, false
end

local function fade(t: number)
	name.TextTransparency, nameEdge.Transparency = t, 0.15 + 0.85 * t
	for _, piece in pieces do
		local away = piece.drift * t
		piece.body.Position = piece.at + UDim2.fromOffset(away.X, away.Y * t)
		piece.body.Rotation = piece.turn + piece.spin * t
		for _, part in piece.body:GetDescendants() do
			if part:IsA("Frame") then
				part.BackgroundTransparency = t
			end
		end
		if piece.body.BackgroundColor3 == Theme.steel then
			piece.body.BackgroundTransparency = t
		end
	end
end

local function whole()
	fade(0)
	for _, piece in pieces do
		piece.body:Destroy()
	end
	table.clear(pieces)
	rim.Visible, stance.Visible = true, true
	ending = nil
end

local function switch(to: boolean)
	whole()
	on = to
	ScreenClear.set(gui, to)
	if not to then
		model = nil
	end
	TopLine.fight(to)
end

local function dead(): boolean
	local hum = model and model:FindFirstChildOfClass("Humanoid")
	return model ~= nil and (model:GetAttribute("BossStage") == "over" or (hum ~= nil and hum.Health <= 0))
end

local function look()
	local info = BossFeed.current()
	if not info then
		if on and not ending then
			if dead() then
				ending = 0
			else
				switch(false)
			end
		end
		return
	end
	if not on or ending then
		model = nil
		switch(true)
	end
	if info.model ~= model then
		model, phase = info.model, info.phase
		name.Text = info.name
		before, shown, from, since, struck = info.health, info.health, info.health, 0, 1
		mark(info.marks)
	elseif info.phase ~= phase then
		phase, struck = info.phase, -0.6
	end
	health = info.health
	for _, entry in stones do
		-- a phase that is over leaves a dark stone behind
		entry.stone.BackgroundColor3 = if health <= entry.at then Theme.night else Theme.steel
	end
	local part = math.clamp(info.stance, 0, 1)
	filled.Visible = part > 0.01
	filled.Size = UDim2.fromScale(part, 1)
	-- nearly on its knee: the last push is worth more than another dodge
	filled.BackgroundColor3 = if part > 0.8 then Theme.gold else Theme.steel
end
RunService.PreRender:Connect(function(dt: number)
	wait -= dt
	if wait <= 0 then
		wait = EVERY
		look()
	end
	-- after a last blow that had the screen to itself he falls here when the screen is back
	if not on or (ending and ScreenClear.busy()) then
		return
	end
	if ending then
		ending += dt
		health = 0
		filled.Visible = false
		if ending >= GONE then
			switch(false)
			return
		elseif ending >= EMPTY then
			if #pieces == 0 then
				crack()
			end
			fade((ending - EMPTY) / (GONE - EMPTY))
			return
		end
	end
	if health < before - 0.0005 then
		-- many small blows in a row drain as one piece
		if since > Flinch.WAIT then
			from, since = shown, 0
		end
		struck = math.min(struck, 0)
	end
	before = health
	since += dt
	struck += dt
	shown = if health >= shown
		then health
		else math.min(shown, health + math.max(0, from - health) * Flinch.chunk(since))
	if ending then
		shown = math.min(shown, before + (from - before) * math.clamp(1 - ending / (EMPTY - 0.1), 0, 1) ^ 0.7)
	end
	fill.Visible, lag.Visible = health > 0.004, shown > 0.004
	fill.Size, lag.Size = UDim2.fromScale(health, 1), UDim2.fromScale(shown, 1)
	local heat = if GuiService.ReducedMotionEnabled then 0 else math.clamp(1 - struck / 0.2, 0, 1)
	rim.BackgroundColor3 = Theme.steel:Lerp(Theme.white, heat)
	fill.BackgroundColor3 = Theme.danger:Lerp(Theme.white, heat * 0.35)
end)
