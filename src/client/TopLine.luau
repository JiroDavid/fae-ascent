--!strict
-- the one place for words at the top of the screen: the objective, and under it one short line at a time.
-- A phone has no room for both, there the short line takes the place of the objective for as long as it stays
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Players = game:GetService("Players")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HudLayout = require(Shared.Rules.HudLayout)
local Moments = require(Shared.Rules.Moments)
local BossFall = require(script.Parent:WaitForChild("BossFall"))
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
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
local stepScale = make("UIScale", {}, step)
local stepOn = false

export type Moment = {
	kind: Moments.Kind,
	key: string?,
	till: number?,
	-- none for the victory card, it draws itself between began and ended
	text: string?,
	colour: Color3?,
	seconds: number?,
	began: (() -> ())?,
	ended: (() -> ())?,
	-- drawn at the side (client/Slips): the lines at the top stay, and it may be drawn again after `held`
	aside: boolean?,
	held: (() -> boolean)?,
}
-- client/Slips takes the level and the skill to the side with this
TopLine.dress = nil :: ((Moment) -> Moment)?
local waiting: { Moment } = {}
local current: Moment? = nil
local running = false
local showing = false
-- the victory card hangs where all of this stands
local carded = false
-- a boss has its blade up here
local fighting = false

local function widthOf(text: string, size: number): number
	return math.min(#text * size * 0.47 + 34, Theme.view().X - (if Theme.phone() then 200 else 160))
end
local function put(strip: Frame, box: HudLayout.Box?)
	strip.Visible = box ~= nil
	if box then
		strip.Position = UDim2.new(0.5, 0, 0, box.y)
		if strip ~= step then
			strip.Size = UDim2.fromOffset(box.w, box.h)
		end
	end
end
local function arrange()
	local widths = { goal = widthOf(goalText.Text, 17), line = widthOf(lineText.Text, 16) }
	stepScale.Scale = 1
	if carded then
		goal.Visible, line.Visible, step.Visible = false, false, false
		return
	end
	if Theme.phone() then
		-- one line for all of it
		goal.Position, goal.Size = UDim2.new(0.5, 0, 0, 2), UDim2.fromOffset(widths.goal, 24)
		line.Position, line.Size = UDim2.new(0.5, 0, 0, 2), UDim2.fromOffset(widths.line, 24)
		step.Position = UDim2.new(0.5, 0, 0, 1)
		line.Visible = showing and not fighting
		step.Visible = stepOn and not showing and not fighting
		goal.Visible = goalText.Text ~= "" and not stepOn and not fighting and not showing
		return
	end
	local view = Theme.view()
	local top = HudLayout.top(view.X, view.Y, {
		boss = fighting,
		-- a first step waits out a boss fight
		step = stepOn and not fighting,
		-- one thing to do at a time: a boss and a first step take the place of the objective
		goal = goalText.Text ~= "" and not stepOn and not fighting,
		line = showing,
	}, widths)
	put(step, top.step)
	put(goal, top.goal)
	put(line, top.line)
	stepScale.Scale = if top.step then top.step.h / HudLayout.STEP else 1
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
	local compact = Theme.phone()
	local high = if compact then 27 else HudLayout.STEP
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
	local rest = stepScale.Scale
	stepScale.Scale = rest * 1.06
	Theme.tween(stepScale, TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = rest })
end

function TopLine.fight(on: boolean)
	fighting = on
	arrange()
end

-- nobody would see it now: a scene has the screen, a phone keeps the blade of the boss there, and the card waits for it
local function held(one: Moment): boolean
	return ScreenClear.busy()
		or BossFall.busy()
		or (fighting and (one.kind == "card" or Theme.phone()))
		or (one.held ~= nil and one.held())
end

-- a card that cannot be drawn must not silence the line for good
local function guard(what: () -> ())
	local ok, why = pcall(what)
	if not ok then
		warn("The top line: " .. tostring(why))
	end
end

-- it was cut off and waits for its rest
local function again(one: Moment)
	if one.till and one.colour ~= Theme.danger then
		one.till = math.max(one.till, os.clock() + Moments.STALE)
	end
	table.insert(waiting, 1, one)
end

local function present(one: Moment)
	current = one
	if one.text then
		lineText.Text, lineText.TextColor3 = one.text, one.colour or Theme.white
		showing = true
	elseif not one.aside then
		carded = true
	end
	arrange()
	if one.began then
		guard(one.began)
	end
	local left = one.seconds or WAIT
	while left > 0 do
		left -= task.wait(math.min(left, 0.1))
		if one.kind == "card" and Players.LocalPlayer:GetAttribute("UIOpen") == true then
			break
		elseif Moments.cuts(one.kind, waiting, held) then
			if left > Moments.REST then
				one.seconds = left
				again(one)
			end
			break
		elseif one.kind ~= "card" and held(one) then
			-- it goes on when it can be read again
			one.seconds, one.began = math.max(left, Moments.REST), if one.aside then one.began else nil
			again(one)
			break
		end
	end
	if one.ended then
		guard(one.ended)
	end
	current, showing, carded = nil, false, false
end

local function run()
	-- what belongs to one moment comes in over a few signals
	task.wait(0.1)
	while true do
		Moments.forget(waiting, os.clock())
		local at = Moments.first(waiting, held)
		if #waiting == 0 then
			break
		elseif not at then
			arrange()
			task.wait(0.1)
			continue
		end
		local one = table.remove(waiting, at) :: Moment
		if one.kind ~= "card" or Players.LocalPlayer:GetAttribute("UIOpen") ~= true then
			present(one)
		end
	end
	running = false
	arrange()
end

-- one at a time, in the order of Rules/Moments
function TopLine.moment(one: Moment)
	local dress = TopLine.dress
	Moments.add(waiting, if dress then dress(one) else one)
	if not running then
		running = true
		task.spawn(run)
	end
end

function TopLine.say(text: string, colour: Color3?, seconds: number?)
	TopLine.moment({
		kind = "news",
		text = text,
		colour = colour,
		seconds = seconds,
		-- a refusal belongs to what was just pressed
		till = os.clock() + (if colour == Theme.danger then 4 else Moments.STALE),
	})
end

-- a victory, a level or a skill is being told or about to be
function TopLine.great(): boolean
	local at = Moments.first(waiting)
	return (current ~= nil and current.kind ~= "news") or (at ~= nil and waiting[at].kind ~= "news")
end

Theme.onDevice(arrange)
return TopLine
