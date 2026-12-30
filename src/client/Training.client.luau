--!strict
-- what a new player sees of the training in his homeland (Services/TrainingService, Rules/Training): the dark on the way
-- there and back, his trainer's words, one thing to do at a time with the key of the device in hand, and the way out of
-- it. It decides nothing: it says when the ground is here and when he wants to skip
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).TrainingMode then
	return
end
local Trainings = require(Shared.Data.Trainings)
local Net = require(Shared.Net)
local Training = require(Shared.Rules.Training)
local KeyCaps = require(script.Parent:WaitForChild("KeyCaps"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))
local SkillBar = require(script.Parent:WaitForChild("SkillBar"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local player = Players.LocalPlayer
local remote = Net.event(Training.REMOTE)
local make = Theme.make

-- the skip key has to be held this long, a finger or a mouse only taps
local HELD = 0.6
-- nobody is left in the dark when the server falls silent
local LONGEST = 25

---------------------------------------------------------------- the dark

local dark = Theme.screen("TrainingDark", 60, { IgnoreGuiInset = true, Enabled = false })
local sheet = make("Frame", {
	BackgroundColor3 = Color3.new(),
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
	Size = UDim2.fromScale(1, 1),
}, dark)
local placeName = Theme.text(sheet, {
	AnchorPoint = Vector2.new(0.5, 0.5),
	FontFace = Theme.DISPLAY,
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.new(1, -40, 0, 44),
	TextColor3 = Color3.fromRGB(236, 228, 212),
	TextSize = 32,
	TextTransparency = 1,
	TextXAlignment = Enum.TextXAlignment.Center,
})
local night = 0

local function shade(on: boolean)
	night += 1
	local mine = night
	local info = TweenInfo.new(if on then Training.FADE * 0.8 else 0.7, Enum.EasingStyle.Quad)
	if on then
		dark.Enabled = true
		task.delay(LONGEST, function()
			if night == mine then
				shade(false)
			end
		end)
	end
	TweenService:Create(sheet, info, { BackgroundTransparency = if on then 0 else 1 }):Play()
	TweenService:Create(placeName, info, { TextTransparency = if on then 0 else 1 }):Play()
	if not on then
		task.delay(info.Time, function()
			if night == mine then
				dark.Enabled = false
			end
		end)
	end
end

local function ground(feet: Vector3): boolean
	if (player :: any).GameplayPaused then
		return false
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { player.Character :: Instance }
	return workspace:Raycast(feet + Vector3.new(0, 3, 0), Vector3.new(0, -5, 0), params) ~= nil
end

local function land(feet: Vector3, way: Vector3)
	local mine = night
	local til = os.clock() + Training.HOLD
	while os.clock() < til and not ground(feet) do
		task.wait(0.1)
	end
	ShoulderCamera.face(way)
	remote:FireServer(Training.ASHORE)
	-- a moment for the last houses, and for the body to stand
	task.wait(0.5)
	-- he may be on his way back already
	if night == mine then
		ShoulderCamera.face(way)
		shade(false)
	end
end

---------------------------------------------------------------- the way out

local gui = Theme.screen("TrainingSkip", 7, { Enabled = false })
local button = Theme.button(gui, "plain", {
	AnchorPoint = Vector2.new(0, 0.5),
	Position = UDim2.new(0, 18, 0.34, 0),
	Size = UDim2.fromOffset(190, 44),
	Text = "",
})
local fill = make("Frame", {
	BackgroundColor3 = Theme.accent,
	BackgroundTransparency = 0.6,
	BorderSizePixel = 0,
	Size = UDim2.fromScale(0, 1),
}, button)

local function skip()
	gui.Enabled = false
	remote:FireServer(Training.SKIP)
end
button.Activated:Connect(skip)

local context = make("InputContext", { Priority = 6000, Sink = true, Enabled = false }, script)
local action = make("InputAction", { Name = "SkipTraining" }, context)
make("InputBinding", { KeyCode = Enum.KeyCode.Zero }, action)
make("InputBinding", { KeyCode = Enum.KeyCode.DPadRight }, action)
local holding = 0
action.Pressed:Connect(function()
	if not gui.Enabled then
		return
	end
	holding += 1
	local mine = holding
	fill.Size = UDim2.fromScale(0, 1)
	TweenService:Create(fill, TweenInfo.new(HELD, Enum.EasingStyle.Linear), { Size = UDim2.fromScale(1, 1) }):Play()
	task.delay(HELD, function()
		if holding == mine and gui.Enabled then
			skip()
		end
	end)
end)
action.Released:Connect(function()
	holding += 1
	TweenService:Create(fill, TweenInfo.new(0.1), { Size = UDim2.fromScale(0, 1) }):Play()
end)

local function offer(on: boolean)
	gui.Enabled, context.Enabled = on, on
	holding += 1
	fill.Size = UDim2.fromScale(0, 1)
end

---------------------------------------------------------------- the lessons

local DONE = { combo = "Weapon", skill = "Skill", defend = "Blow avoided", bout = "Bout won" }
local LATE = "Good enough for today"
local now: { lesson: Training.Lesson, done: number }? = nil

local function draw()
	local on = KeyCaps.device()
	button.Text = if on == "touch"
		then "Skip training"
		elseif on == "pad" then "Hold D-pad right to skip"
		else "Hold 0 to skip training"
	button.TextSize = if on == "touch" then 17 else 14
	local step = now
	local data = Trainings[player:GetAttribute("Race") :: string]
	if not step or not data then
		return
	end
	local function cap(owner: string, name: string, glyph: string): { KeyCaps.Cap }
		if on == "touch" then
			return { { glyph = glyph } }
		end
		local one = KeyCaps.of(owner, name, on == "pad")
		return if one then { one } else {}
	end
	local need = Training.NEED[step.lesson]
	local count = if need > 1 then `, {math.min(step.done + 1, need)} of {need}` else ""
	if step.lesson == "combo" then
		TopLine.step(cap("Combat", "Attack", SkillBar.icon("Attack") or "blade"), "Hit your partner" .. count)
	elseif step.lesson == "skill" then
		TopLine.step(cap("Combat", "Q", SkillBar.icon("Q") or "star"), data.skill.task)
	elseif step.lesson == "defend" then
		if data.defend.way == "roll" then
			local roll = if on == "pad" then "Evade" else "Roll"
			TopLine.step(cap("Movement", roll, "roll"), "Roll away as he strikes" .. count)
		else
			TopLine.step(cap("Combat", "Block", "shield"), "Raise your guard just before the blow" .. count)
		end
	else
		TopLine.step({}, "A friendly bout: all you have learned")
	end
end
Theme.onDevice(draw)

local WOOD = Color3.fromRGB(150, 112, 74)
-- the partner is drawn as a road cutter, but nobody trains with a sharp blade
local function blunt()
	local mobs = workspace:FindFirstChild("Mobs")
	for _, model in if mobs then mobs:GetChildren() else {} do
		if model:GetAttribute("Owner") == player.UserId then
			local shape = model:FindFirstChild("Body")
			local sword = shape and shape:FindFirstChild("Sword")
			if sword and sword:IsA("BasePart") and sword.Material ~= Enum.Material.Wood then
				local skin = sword:FindFirstChildOfClass("SurfaceAppearance")
				if skin then
					skin:Destroy()
				end
				if sword:IsA("MeshPart") then
					sword.TextureID = ""
				end
				sword.Color, sword.Material = WOOD, Enum.Material.Wood
			end
		end
	end
end

remote.OnClientEvent:Connect(function(what: string, one: any, two: any)
	if what == "dark" then
		placeName.Text = one
		shade(true)
	elseif what == "land" then
		land(one, two)
	elseif what == "light" then
		shade(false)
	elseif what == "here" then
		offer(true)
		draw()
	elseif what == "say" then
		TopLine.say(one, nil, two)
	elseif what == "step" then
		now = { lesson = one, done = two }
		draw()
		task.delay(0.3, blunt)
	elseif what == "learned" or what == "late" then
		now = nil
		TopLine.step({}, if what == "late" then LATE else (DONE :: any)[one], true)
	elseif what == "off" then
		now = nil
		offer(false)
		TopLine.step(nil)
	end
end)
