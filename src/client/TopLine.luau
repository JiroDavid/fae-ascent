--!strict
-- the one place for words at the top of the screen: the objective, and under it one short line at a time.
-- A phone has no room for both, there the short line takes the place of the objective for as long as it stays
local UserInputService = game:GetService("UserInputService")

local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local make = Theme.make
local TopLine = {}
local WAIT = 4

local gui = Theme.screen("TopLine", 3)
local function stripAt(name: string, high: number, colour: Color3, size: number): (Frame, TextLabel)
	local strip = Theme.strip(gui, {
		Name = name,
		AnchorPoint = Vector2.new(0.5, 0),
		BackgroundColor3 = Theme.night,
		BackgroundTransparency = 0.12,
		Size = UDim2.fromOffset(200, high),
		Visible = false,
	}, true)
	local label = Theme.text(strip, {
		Size = UDim2.fromScale(1, 1),
		TextColor3 = colour,
		TextSize = size,
		TextTruncate = Enum.TextTruncate.AtEnd,
		TextXAlignment = Enum.TextXAlignment.Center,
		ZIndex = 2,
	})
	return strip, label
end
local goal, goalText = stripAt("Objective", 30, Theme.white, 17)
local line, lineText = stripAt("Line", 28, Theme.white, 16)

-- a first step takes the place of the objective: the key as it is on the device in hand, then a few words
local step = stripAt("Step", 34, Theme.white, 17)
step:ClearAllChildren()
Theme.point(step, true)
make("UIScale", {}, step)
local stepOn = false

type Line = { text: string, colour: Color3, seconds: number }
local waiting: { Line } = {}
local showing = false
-- a boss has its blade up here
local fighting = false

local function widthOf(text: string, size: number): number
	return math.min(#text * size * 0.47 + 34, Theme.view().X - (if Theme.compact() then 200 else 80))
end
local function arrange()
	local compact = Theme.compact()
	goal.Position = UDim2.new(0.5, 0, 0, if compact then 2 else 8)
	line.Position = UDim2.new(0.5, 0, 0, if compact then 2 elseif fighting then 64 else 44)
	goal.Size = UDim2.fromOffset(widthOf(goalText.Text, 17), if compact then 24 else 30)
	line.Size = UDim2.fromOffset(widthOf(lineText.Text, 16), if compact then 24 else 28)
	line.Visible = showing and not (compact and fighting)
	step.Position = UDim2.new(0.5, 0, 0, if compact then 1 elseif fighting then 64 else 6)
	step.Visible = stepOn and not (compact and (showing or fighting))
	if fighting and not compact and stepOn then
		line.Position = UDim2.new(0.5, 0, 0, 104)
	end
	goal.Visible = goalText.Text ~= "" and not stepOn and not fighting and not (compact and showing)
end

-- nil takes the objective away. A finished one is gold, somebody is waiting to pay for it
function TopLine.objective(text: string?, finished: boolean?)
	goalText.Text = text or ""
	goalText.TextColor3 = if finished then Theme.gold else Theme.white
	arrange()
end

-- a cap with a word on it, a button of the gamepad, or the drawing that is on the touch button
export type Cap = { text: string?, code: Enum.KeyCode?, glyph: string? }
local GAP = 8

-- nil takes it away. A learned one is ticked off in gold before it goes
function TopLine.step(caps: { Cap }?, text: string?, learned: boolean?)
	stepOn = caps ~= nil
	if not caps then
		arrange()
		return
	end
	for _, child in step:GetChildren() do
		if child.Name == "Part" then
			child:Destroy()
		end
	end
	local compact = Theme.compact()
	local high = if compact then 27 else 34
	local size = if compact then 15 else 17
	local x = 12
	if learned then
		local at = make("Frame", {
			Name = "Part",
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(x, 0),
			Size = UDim2.new(0, 22, 1, 0),
			ZIndex = 2,
		}, step)
		Glyph.draw(at, "check", 17, Theme.gold, Theme.night)
		x += 22 + GAP
	end
	for _, cap in if learned then {} else caps do
		local image = if cap.code then UserInputService:GetImageForKeyCode(cap.code) else ""
		if cap.glyph then
			local at = make("Frame", {
				Name = "Part",
				BackgroundTransparency = 1,
				Position = UDim2.fromOffset(x, 0),
				Size = UDim2.new(0, 26, 1, 0),
				ZIndex = 2,
			}, step)
			Theme.border(Theme.diamond(at, UDim2.fromScale(0.5, 0.5), 25, Theme.deep), Theme.steel, 1.2)
			Glyph.draw(at, cap.glyph, 12, Theme.white, Theme.deep, 2)
			x += 26 + GAP
		elseif image ~= "" then
			make("ImageLabel", {
				Name = "Part",
				AnchorPoint = Vector2.new(0, 0.5),
				BackgroundTransparency = 1,
				Image = image,
				Position = UDim2.new(0, x, 0.5, 0),
				Size = UDim2.fromOffset(high - 6, high - 6),
				ZIndex = 2,
			}, step)
			x += high - 6 + GAP
		else
			local word = cap.text or (cap.code and cap.code.Name) or ""
			local wide = math.max(high - 10, math.ceil(#word * 7.5) + 14)
			Theme.text(step, {
				Name = "Part",
				AnchorPoint = Vector2.new(0, 0.5),
				BackgroundColor3 = Theme.panel,
				BackgroundTransparency = 0,
				Position = UDim2.new(0, x, 0.5, 0),
				Size = UDim2.fromOffset(wide, high - 9),
				Text = word,
				TextSize = 15,
				TextXAlignment = Enum.TextXAlignment.Center,
				ZIndex = 2,
			})
			x += wide + GAP
		end
	end
	local words = text or ""
	local wide = math.ceil(#words * size * 0.42) + 6
	Theme.text(step, {
		Name = "Part",
		Position = UDim2.fromOffset(x, 0),
		Size = UDim2.new(0, wide, 1, 0),
		Text = words,
		TextColor3 = if learned then Theme.gold else Theme.white,
		TextSize = size,
		ZIndex = 2,
	})
	step.Size = UDim2.fromOffset(x + wide + 10, high)
	arrange()
	local pop = step:FindFirstChildOfClass("UIScale") :: UIScale
	pop.Scale = 1.06
	Theme.tween(pop, TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1 })
end

function TopLine.fight(on: boolean)
	fighting = on
	arrange()
end

function TopLine.say(text: string, colour: Color3?, seconds: number?)
	table.insert(waiting, { text = text, colour = colour or Theme.white, seconds = seconds or WAIT })
	if showing then
		return
	end
	showing = true
	task.spawn(function()
		while #waiting > 0 do
			-- on a phone the words wait until the boss is down
			while fighting and Theme.compact() do
				line.Visible = false
				task.wait(0.5)
			end
			local entry = table.remove(waiting, 1) :: Line
			lineText.Text, lineText.TextColor3 = entry.text, entry.colour
			arrange()
			task.wait(entry.seconds)
		end
		showing = false
		arrange()
	end)
end

Theme.onDevice(arrange)
return TopLine
