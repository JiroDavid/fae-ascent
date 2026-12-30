--!strict
-- the Tally's slips: a level, a new skill, a rare find, a new page or a finished hunt, on a small sheet with a wax seal
-- at the right edge (a phone: under the top line). They wait in the one queue of TopLine, and never come while there is a fight or a window
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HudLayout = require(Shared.Rules.HudLayout)
local Net = require(Shared.Net)
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local make = Theme.make
local player = Players.LocalPlayer

-- seconds after your own last blow before the fight counts as over. Being struck is the server's HurtBy
local CALM, SECONDS = 4, 3.6
local IN = TweenInfo.new(0.24, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local OUT = TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.In)

export type Slip = {
	kind: "level" | "skill",
	key: string?,
	caps: string,
	title: string,
	about: string,
	-- the seal's sign, or the model of a thing that turns in its place
	sign: string?,
	item: string?,
	-- the relic whose look that weapon takes
	relic: string?,
	seconds: number?,
	began: (() -> ())?,
	ended: (() -> ())?,
}

local Slips = {}

local gui = Theme.screen("Slips", 3)
local shown: Frame? = nil
local watchers: { () -> () } = {}
local lastBlow = -CALM

Net.event("HitFx").OnClientEvent:Connect(function(_: unknown, _: unknown, attacker: number)
	if attacker == player.UserId then
		lastBlow = os.clock()
	end
end)

local function held(): boolean
	return os.clock() - lastBlow < CALM or player:GetAttribute("HurtBy") ~= nil or player:GetAttribute("UIOpen") == true
end

-- where the column at the right edge stands and how much larger than its 260 x 80 design it is drawn
function Slips.place(): (Vector2, number, number)
	local view = Theme.view()
	if Theme.phone() then
		-- under the line at the top: on a phone the right side belongs to the skills
		return Vector2.new((view.X - 230) / 2, 34), 1, 230
	end
	local box = HudLayout.keys(view.X, view.Y).side
	-- never under 0.92, or the small words fall under 12 px
	local scale = math.clamp(box.h / HudLayout.SIDE.h, 0.92, 1.4)
	return Vector2.new(box.x, box.y), scale, box.w / scale
end

-- is a fight or a window keeping the slips back just now
function Slips.held(): boolean
	return held()
end

function Slips.showing(): boolean
	return shown ~= nil
end

function Slips.watch(fn: () -> ())
	table.insert(watchers, fn)
end

local function told()
	for _, fn in watchers do
		fn()
	end
end

local function draw(slip: Slip): Frame
	local at, scale, wide = Slips.place()
	local sheet = Theme.panelFrame(gui, {
		Name = "Slip",
		Position = UDim2.fromOffset(at.X, at.Y),
		Size = UDim2.fromOffset(wide, HudLayout.SIDE.h),
	})
	make("UIScale", { Scale = scale }, sheet)
	local left
	if slip.item then
		local well = make("Frame", {
			BackgroundColor3 = Theme.well,
			BorderSizePixel = 0,
			ClipsDescendants = true,
			Position = UDim2.fromOffset(8, 8),
			Size = UDim2.fromOffset(64, 64),
		}, sheet)
		Theme.round(well, Theme.PICTURE)
		ItemPicture(well, slip.item, { Size = UDim2.fromScale(1, 1) }, true, slip.relic)
		left = 80
	else
		local seal = make("Frame", {
			AnchorPoint = Vector2.new(0, 0.5),
			BackgroundColor3 = Theme.wax,
			BorderSizePixel = 0,
			Position = UDim2.new(0, 11, 0.5, 0),
			Size = UDim2.fromOffset(38, 38),
		}, sheet)
		Theme.round(seal, 19)
		local ring = make("Frame", {
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(4, 4),
			Size = UDim2.new(1, -8, 1, -8),
		}, seal)
		Theme.round(ring, 15)
		Theme.border(ring, Theme.panel, 1)
		Glyph.draw(seal, slip.sign or "check", 16, Theme.white, Theme.wax)
		left = 60
	end
	for _, line in
		{
			{ text = slip.caps, y = 9, high = 16, size = 13, face = Theme.LABEL, colour = Theme.wax },
			{ text = slip.title, y = 27, high = 24, size = 19, face = Theme.DISPLAY, colour = Theme.ink },
			{ text = slip.about, y = 54, high = 18, size = 13, face = Theme.LABEL, colour = Theme.soft },
		}
	do
		Theme.text(sheet, {
			FontFace = line.face,
			Position = UDim2.fromOffset(left, line.y),
			Size = UDim2.new(1, -left - 8, 0, line.high),
			Text = line.text,
			TextColor3 = line.colour,
			TextSize = line.size,
			TextTruncate = Enum.TextTruncate.AtEnd,
		})
	end
	return sheet
end

-- where it slides in from: past the right edge, on a phone from above
local function away(sheet: Frame): UDim2
	if Theme.phone() then
		return sheet.Position - UDim2.fromOffset(0, 150)
	end
	return sheet.Position + UDim2.fromOffset(Theme.view().X - sheet.Position.X.Offset, 0)
end

function Slips.moment(slip: Slip): TopLine.Moment
	local mine: Frame? = nil
	local heard = false
	return {
		kind = slip.kind,
		key = slip.key,
		aside = true,
		held = held,
		seconds = slip.seconds or SECONDS,
		began = function()
			local sheet = draw(slip)
			mine, shown = sheet, sheet
			told()
			if not Theme.calm() then
				local home = sheet.Position
				sheet.Position = away(sheet)
				Theme.tween(sheet, IN, { Position = home })
			end
			-- it can be drawn twice when a fight breaks in, its sound plays once
			if slip.began and not heard then
				heard = true
				slip.began()
			end
		end,
		ended = function()
			local sheet = mine
			if not sheet then
				return
			end
			mine = nil
			if shown == sheet then
				shown = nil
			end
			if not Theme.calm() and player:GetAttribute("UIOpen") ~= true then
				Theme.tween(sheet, OUT, { Position = away(sheet) })
				task.delay(0.2, sheet.Destroy, sheet)
			else
				sheet:Destroy()
			end
			told()
			if slip.ended then
				slip.ended()
			end
		end,
	}
end

function Slips.post(slip: Slip)
	TopLine.moment(Slips.moment(slip))
end

-- the level and the new skill are slips too, whoever says them
TopLine.dress = function(one: TopLine.Moment): TopLine.Moment
	local text = one.text
	if one.aside or not text or (one.kind ~= "level" and one.kind ~= "skill") then
		return one
	end
	local head, name = string.match(text, "^(.-): (.+)$")
	local level = one.kind == "level"
	local key = head and string.match(head, " on (.+)$")
	return Slips.moment({
		kind = if level then "level" else "skill",
		key = one.key,
		caps = if level then "LEVEL UP" else "NEW SKILL",
		title = name or text,
		about = if level
			then "A new attribute point is waiting"
			elseif key then `On {key}`
			else "Ready in your skill bar",
		sign = if level then "hero" else "blade",
		began = one.began,
	})
end

return Slips
