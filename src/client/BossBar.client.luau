--!strict
-- the blade of a boss at the top of the screen: its name, its health with the piece it just lost, a stone at every
-- phase, and under it the stance that fills until it goes to its knee. Takes the place of the objective for the fight
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Combat then
	return
end
local Flinch = require(Shared.Rules.Flinch)
local HudLayout = require(Shared.Rules.HudLayout)
local BossFeed = require(script.Parent:WaitForChild("BossFeed"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local make = Theme.make
local EVERY = 0.1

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
local function look()
	local info = BossFeed.current()
	if (info ~= nil) ~= gui.Enabled then
		gui.Enabled = info ~= nil
		TopLine.fight(info ~= nil)
	end
	if not info then
		model = nil
		return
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
	if not gui.Enabled then
		return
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
	fill.Visible, lag.Visible = health > 0.004, shown > 0.004
	fill.Size, lag.Size = UDim2.fromScale(health, 1), UDim2.fromScale(shown, 1)
	local heat = if GuiService.ReducedMotionEnabled then 0 else math.clamp(1 - struck / 0.2, 0, 1)
	rim.BackgroundColor3 = Theme.steel:Lerp(Theme.white, heat)
	fill.BackgroundColor3 = Theme.danger:Lerp(Theme.white, heat * 0.35)
end)
