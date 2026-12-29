--!strict
-- the one place for words at the top of the screen: the objective, and under it one short line at a time.
-- A phone has no room for both, there the short line takes the place of the objective for as long as it stays
local Theme = require(script.Parent:WaitForChild("Theme"))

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
	goal.Size = UDim2.fromOffset(widthOf(goalText.Text, 17), if compact then 26 else 30)
	line.Size = UDim2.fromOffset(widthOf(lineText.Text, 16), if compact then 26 else 28)
	line.Visible = showing and not (compact and fighting)
	goal.Visible = goalText.Text ~= "" and not fighting and not (compact and showing)
end

-- nil takes the objective away. A finished one is gold, somebody is waiting to pay for it
function TopLine.objective(text: string?, finished: boolean?)
	goalText.Text = text or ""
	goalText.TextColor3 = if finished then Theme.gold else Theme.white
	arrange()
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
