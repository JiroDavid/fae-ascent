--!strict
-- a gamepad has fewer buttons than the game has actions, so prompts borrow some of the fight's (Data/Controls). This
-- decides whose turn it is and tells the fight to stay silent when its button belongs to a prompt or a window
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local PadTurns = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared").Rules.PadTurns)
local MobView = require(script.Parent:WaitForChild("MobView"))

local PadKeys = {}

local EVERY = 0.15
-- one press reaches the prompt or the window and the fight in no fixed order, so a button is given back a little late
local LATE = 0.15

local player = Players.LocalPlayer
local shown: { [ProximityPrompt]: Enum.KeyCode } = {}
local given: { [Enum.KeyCode]: number } = {}
local fight, blow = false, -math.huge
local window, closed = false, -math.huge

local function pad(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
end

local function open(): boolean
	local ui = player:GetAttribute("UIOpen")
	return ui ~= nil and ui ~= false
end

-- true when a press of this button is meant for a prompt or a window. A key or a touch is never taken
function PadKeys.taken(button: Enum.KeyCode?): boolean
	if not button or not UserInputService:IsGamepadButtonDown(Enum.UserInputType.Gamepad1, button) then
		return false
	end
	local t = os.clock()
	if open() or t - closed < LATE then
		return true
	end
	if fight then
		return false
	end
	if t - (given[button] or -math.huge) < LATE then
		return true
	end
	for _, code in shown do
		if code == button then
			return true
		end
	end
	return false
end

-- the pad button among the keys of an action
function PadKeys.of(keys: { Enum.KeyCode }): Enum.KeyCode?
	for _, key in keys do
		if string.find(key.Name, "^Button") or string.find(key.Name, "^DPad") then
			return key
		end
	end
	return nil
end

local function settle()
	local free = PadTurns.prompts(pad(), fight, open())
	if ProximityPromptService.Enabled ~= free then
		ProximityPromptService.Enabled = free
	end
end

local function look()
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local foes: { PadTurns.Seen } = {}
	if char and root and root:IsA("BasePart") then
		if char:GetAttribute("Attacking") == true then
			blow = os.clock()
		end
		local folder = workspace:FindFirstChild("Mobs")
		for _, model in if folder then folder:GetChildren() else {} do
			local body, hum = model:FindFirstChild("HumanoidRootPart"), model:FindFirstChildOfClass("Humanoid")
			if model:IsA("Model") and body and body:IsA("BasePart") and hum and hum.Health > 0 then
				local state = MobView.state(model)
				table.insert(foes, {
					far = (body.Position - root.Position).Magnitude,
					hunting = state ~= nil and state ~= "idle" and state ~= "busy" and state ~= "leash" and state ~= "dead",
				})
			end
		end
	end
	fight = PadTurns.fight(fight, foes, os.clock() - blow)
	settle()
end

local function watch(char: Model)
	local hum = char:WaitForChild("Humanoid", 20)
	if not hum or not hum:IsA("Humanoid") then
		return
	end
	local health = hum.Health
	hum.HealthChanged:Connect(function(now: number)
		if now < health then
			blow = os.clock()
		end
		health = now
	end)
	-- at once: the prompt of this button must be gone before the next press
	char:GetAttributeChangedSignal("Attacking"):Connect(function()
		if char:GetAttribute("Attacking") == true then
			blow, fight = os.clock(), true
			settle()
		end
	end)
end

local started = false
function PadKeys.start()
	if started then
		return
	end
	started = true
	ProximityPromptService.PromptShown:Connect(function(prompt: ProximityPrompt)
		shown[prompt] = prompt.GamepadKeyCode
	end)
	ProximityPromptService.PromptHidden:Connect(function(prompt: ProximityPrompt)
		local code = shown[prompt]
		if code then
			shown[prompt], given[code] = nil, os.clock()
		end
	end)
	window = open()
	player:GetAttributeChangedSignal("UIOpen"):Connect(function()
		if window and not open() then
			closed = os.clock()
		end
		window = open()
		settle()
	end)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(settle)
	player.CharacterAdded:Connect(watch)
	if player.Character then
		task.spawn(watch, player.Character)
	end
	local wait = 0
	RunService.Heartbeat:Connect(function(dt: number)
		wait -= dt
		if wait <= 0 then
			wait = EVERY
			look()
		end
	end)
end

return PadKeys
