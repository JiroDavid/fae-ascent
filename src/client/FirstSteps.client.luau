--!strict
-- shows a new player one small thing at a time, when it first matters, with the key of the device in hand. Whoever does
-- it is done with it, also without having seen the line. Rules/Lessons picks, the server keeps what is learned
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Features = require(Shared.Features)
local Net = require(Shared.Net)
local Lessons = require(Shared.Rules.Lessons)
local GroundMark = require(script.Parent:WaitForChild("GroundMark"))
local Probe = require(script.Parent:WaitForChild("Probe"))
local BossFall = require(script.Parent:WaitForChild("BossFall"))
local BossFeed = require(script.Parent:WaitForChild("BossFeed"))
local SkillBar = require(script.Parent:WaitForChild("SkillBar"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))
-- it brings the shots of all races with it, a place without combat does not need them
local AimMode: any = if Features.Combat then require(script.Parent:WaitForChild("AimMode")) else nil

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local remote = Net.event(Lessons.REMOTE)
local blocked = Net.event("Blocked")
local FLAT = Vector3.new(1, 0, 1)

-- studs: walked until it counts, and how near an enemy or a warning has to be
local WALKED, NEAR, CLOSE, DANGER, FAR = 14, 32, 14, 26, 60
local LOOK = 0.15
-- seconds: standing still at the start, sprinted, and unhurt after a roll
local IDLE, RAN, UNHURT = 1.5, 0.8, 0.7
local SWINGS = 3
local TICKED = 1.1

---------------------------------------------------------------- keys

local NAMES: { [string]: string } = {
	LeftShift = "Shift",
	LeftControl = "Ctrl",
	LeftAlt = "Alt",
	MouseLeftButton = "Click",
	MouseRightButton = "Right click",
}
type Device = "keys" | "pad" | "touch"
local function device(): Device
	local now = UserInputService.PreferredInput
	return if now == Enum.PreferredInput.Touch
		then "touch"
		elseif now == Enum.PreferredInput.Gamepad then "pad"
		else "keys"
end

local function actionOf(owner: string, name: string): InputAction?
	local holder = script.Parent:FindFirstChild(owner)
	for _, context in if holder then holder:GetChildren() else {} do
		local action = context:IsA("InputContext") and context:FindFirstChild(name)
		if action and action:IsA("InputAction") then
			return action
		end
	end
	return nil
end

-- read from the action itself, so a line never names a key that does something else
local function capOf(owner: string, name: string, pad: boolean): TopLine.Cap?
	local action = actionOf(owner, name)
	for _, binding in if action then action:GetChildren() else {} do
		if binding:IsA("InputBinding") and binding.KeyCode.Value ~= 0 then
			local code = binding.KeyCode
			local ofPad = string.find(code.Name, "^Button") ~= nil or string.find(code.Name, "^DPad") ~= nil
			if ofPad == pad then
				local cap: TopLine.Cap = {}
				if pad then
					cap.code = code
				else
					cap.text = NAMES[code.Name] or code.Name
				end
				return cap
			end
		end
	end
	return nil
end

local function firstSkill(): string?
	for _, key in { "Q", "E", "R", "C" } do
		if SkillBar.ready(key) then
			return key
		end
	end
	return nil
end

-- the caps and the words of a step, nothing when this device has no way to do it
local function tell(id: string, on: Device): ({ TopLine.Cap }?, string)
	local pad = on == "pad"
	local function keys(...: { string }): { TopLine.Cap }?
		local caps = {}
		for _, ask in { ... } do
			local cap = capOf(ask[1], ask[2], pad)
			if not cap then
				return nil
			end
			table.insert(caps, cap)
		end
		return caps
	end
	if id == "move" then
		if on == "touch" then
			return {}, "Drag on the left side to walk"
		end
		return if pad then { { code = Enum.KeyCode.Thumbstick1 } } else { { text = "W A S D" } }, "Walk"
	elseif id == "sprint" then
		if on == "touch" then
			return {}, "Push the stick all the way and keep it there to sprint"
		end
		return keys({ "Movement", "Sprint" }), "Hold while you walk to sprint"
	elseif id == "vault" then
		if on == "touch" then
			return {}, "Walk to the low wall and tap jump"
		end
		return keys({ "Movement", "AirJump" }), "Walk to the low wall and jump over it"
	elseif id == "attack" then
		if on == "touch" then
			return { { glyph = SkillBar.icon("Attack") or "blade" } }, "Tap to attack, hold to keep going"
		end
		return keys({ "Combat", "Attack" }), "Attack, hold to keep going"
	elseif id == "roll" then
		local words = "Red ground: roll to avoid the attack"
		if on == "touch" then
			return { { glyph = "roll" } }, words
		end
		return keys({ "Movement", if pad then "Evade" else "Roll" }), words
	elseif id == "parry" then
		local words = "Red again: raise your guard just before it lands"
		if on == "touch" then
			return { { glyph = "shield" } }, words
		end
		return keys({ "Combat", "Block" }), words
	elseif id == "skill" then
		local key = firstSkill() or "Q"
		if on == "touch" then
			return { { glyph = SkillBar.icon(key) or "star" } }, "Use a skill"
		end
		return keys({ "Combat", key }), "Use a skill"
	elseif id == "aim" then
		if on == "touch" then
			return { { glyph = "aim" }, { glyph = SkillBar.icon("Attack") or "blade" } }, "Hold to aim, then attack"
		end
		return keys({ "Combat", "Aim" }, { "Combat", "Attack" }), "Hold to aim, then attack"
	elseif id == "finisher" then
		if on == "touch" then
			return {}, "Tap the red button on the enemy to finish it"
		end
		return keys({ "Finishers", "Finisher" }), "It is almost defeated: finish it"
	end
	return nil, ""
end

local DONE: { [string]: string } = {
	move = "Walking",
	sprint = "Sprint",
	vault = "Vault",
	attack = "Attack",
	roll = "Attack avoided",
	skill = "Skill used",
	aim = "Aimed attack",
	finisher = "Finished",
	parry = "Guarded",
}

---------------------------------------------------------------- what is learned

local learned = Lessons.unpack(player:GetAttribute(Lessons.LEARNED))
local shown: string? = nil
local shownOn: Device = "keys"
-- since the moment of the shown one was last there
local since = 0
local tickedTil = 0

local function done(id: string)
	if learned[id] or player:GetAttribute(Lessons.SWITCH) ~= true then
		return
	end
	learned[id] = true
	remote:FireServer(id)
	if shown == id then
		shown = nil
		tickedTil = os.clock() + TICKED
		TopLine.step({}, DONE[id], true)
	end
end
local walked, ran, still = 0, 0, 0
local swings = 0
-- only a restart from the menu takes something back, an answer that is still on its way must not
player:GetAttributeChangedSignal(Lessons.LEARNED):Connect(function()
	local saved = Lessons.unpack(player:GetAttribute(Lessons.LEARNED))
	if next(saved) == nil then
		learned = saved
		walked, ran, still, swings = 0, 0, 0, 0
	else
		for id in saved do
			learned[id] = true
		end
	end
end)

---------------------------------------------------------------- the moments

local last: Vector3? = nil
local rolledAt, rolledHealth = nil :: number?, 0
local danger = false
local warnings = 0

local function enemies(from: Vector3): (number, boolean)
	local folder = workspace:FindFirstChild("Mobs")
	local nearest, ahead = math.huge, false
	local look = workspace.CurrentCamera.CFrame.LookVector
	for _, model in if folder then folder:GetChildren() else {} do
		local body, hum = model:FindFirstChild("HumanoidRootPart"), model:FindFirstChildOfClass("Humanoid")
		if body and body:IsA("BasePart") and hum and hum.Health > 0 then
			local line = body.Position - from
			nearest = math.min(nearest, line.Magnitude)
			ahead = ahead or (line.Magnitude > CLOSE and line.Magnitude < FAR and look:Dot(line.Unit) > 0.8)
		end
	end
	return nearest, ahead
end

-- a red stone over somebody close by. A gold one means the opposite: strike now
local function warned(from: Vector3): boolean
	local folder = workspace:FindFirstChild("MobWarnings")
	for _, warning in if folder then folder:GetChildren() else {} do
		local stone = warning:FindFirstChildOfClass("BillboardGui")
		local body, gem = stone and stone.Adornee, stone and stone:FindFirstChildOfClass("Frame")
		if
			body
			and body:IsA("BasePart")
			and gem
			and gem.BackgroundColor3 ~= GroundMark.GOLD
			and (body.Position - from).Magnitude < DANGER
		then
			return true
		end
	end
	return false
end

local function finishable(): boolean
	local prompt = playerGui:FindFirstChild("FinisherPrompt")
	return prompt ~= nil and prompt:IsA("BillboardGui") and prompt.Enabled
end

player:GetAttributeChangedSignal("Motion"):Connect(function()
	local motion = player:GetAttribute("Motion")
	if motion == "traversal" then
		done("vault")
	elseif motion == "roll" and danger then
		local char = player.Character
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		rolledAt, rolledHealth = os.clock(), if hum then hum.Health else 0
	end
end)

local function look(dt: number, char: Model, root: BasePart, hum: Humanoid): { [string]: boolean }
	local at = root.Position
	local step = if last then ((at - last) * FLAT).Magnitude else 0
	last = at
	-- a jump of the whole body is a ferry or a respawn, nobody walked that
	if hum.MoveDirection.Magnitude > 0.1 and step < 20 then
		walked, still = walked + step, 0
	else
		still += dt
	end
	if walked > WALKED then
		done("move")
	end
	ran = if player:GetAttribute("Motion") == "sprint" then ran + dt else 0
	if ran > RAN then
		done("sprint")
	end
	local matters: { [string]: boolean } = {
		move = still > IDLE,
		sprint = walked > WALKED * 3 and hum.MoveDirection.Magnitude > 0.1,
	}
	if not learned.vault and hum.MoveDirection.Magnitude > 0.1 and hum.FloorMaterial ~= Enum.Material.Air then
		local edge = Probe.ledge(char, root, hum, hum.MoveDirection.Unit, 9, true)
		matters.vault = edge ~= nil and edge.kind == "vault"
	end
	if not Features.Combat or player:GetAttribute("Armed") ~= true then
		danger = false
		return matters
	end

	local nearest, ahead = enemies(at)
	local before = danger
	danger = warned(at)
	-- the duel of the opening: the second red warning is for the guard, whether or not the first was rolled
	local duel = player:GetAttribute("Opening") == "duel"
	if not duel then
		warnings = 0
	elseif danger and not before then
		warnings += 1
	end
	local rolled = rolledAt
	if rolled and os.clock() - rolled > UNHURT then
		rolledAt = nil
		if hum.Health >= rolledHealth - 0.5 then
			done("roll")
		end
	end
	for _, key in { "Q", "E", "R", "C", "X" } do
		if SkillBar.resting(key) then
			done("skill")
		end
	end
	if char:GetAttribute("Finisher") == true then
		done("finisher")
	end
	matters.attack = nearest < NEAR
	matters.roll = danger
	-- a boss fight is no time to be taught, and its start would bring the line back every time
	matters.skill = nearest < NEAR and firstSkill() ~= nil and BossFeed.current() == nil
	matters.aim = ahead and AimMode.ready()
	-- a pad has no button for it, L2 is the guard
	if device() == "pad" then
		matters.aim = false
	end
	matters.finisher = finishable()
	if duel then
		-- one line at a time and nothing else: attack, the roll, the guard
		return { attack = matters.attack, roll = danger and warnings < 2, parry = danger and warnings >= 2 }
	end
	return matters
end

-- a blow taken on the guard, perfect or not
blocked.OnClientEvent:Connect(function()
	done("parry")
end)

local function watchAttack()
	local owner = script.Parent:WaitForChild("Combat", 30)
	local context = owner and owner:WaitForChild("InputContext", 30)
	local attack = context and context:WaitForChild("Attack", 30)
	if not (attack and attack:IsA("InputAction")) then
		return
	end
	attack.Pressed:Connect(function()
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not root or player:GetAttribute("Armed") ~= true or player:GetAttribute("UIOpen") then
			return
		end
		if AimMode.active() then
			done("aim")
		elseif not learned.attack and enemies(root.Position) < CLOSE then
			swings += 1
			if swings >= SWINGS then
				done("attack")
			end
		end
	end)
end
if Features.Combat then
	task.spawn(watchAttack)
end

local wait = 0
RunService.Heartbeat:Connect(function(dt: number)
	wait += dt
	if wait < LOOK then
		return
	end
	local passed = wait
	wait = 0
	-- the attributes come with the save, before that nobody knows what this player can do
	local on = player:GetAttribute(Lessons.SWITCH) == true
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	-- nothing over the gate shot of the opening or over a finisher
	local filmed = player:GetAttribute("Opening") == "show" or (char ~= nil and char:GetAttribute("Finisher") == true)
	if char and char:GetAttribute("Finisher") == true then
		-- learned without its tick, which would be a line over the finisher
		if on and not learned.finisher then
			learned.finisher = true
			remote:FireServer("finisher")
		end
	end
	if
		not on
		or filmed
		or BossFall.busy()
		or player:GetAttribute("UIOpen")
		or not (char and root and root:IsA("BasePart") and hum)
	then
		if shown then
			shown = nil
			TopLine.step(nil)
		end
		return
	end
	if hum.Health <= 0 then
		return
	end
	local matters = look(passed, char, root, hum)
	if os.clock() < tickedTil then
		return
	end
	since = if shown and matters[shown] then 0 else since + passed
	local now = device()
	for id in matters do
		if matters[id] and tell(id, now) == nil then
			matters[id] = false
		end
	end
	local pick = Lessons.pick(learned, matters, shown, since)
	-- in the duel a warning is taught when it comes, whether or not he has swung yet
	if player:GetAttribute("Opening") == "duel" then
		for _, id in { "parry", "roll" } do
			if matters[id] and not learned[id] then
				pick = id
			end
		end
	end
	if pick == shown and (now == shownOn or not pick) then
		if not pick and tickedTil > 0 then
			tickedTil = 0
			TopLine.step(nil)
		end
		return
	end
	if pick ~= shown then
		since = 0
	end
	shown, shownOn, tickedTil = pick, now, 0
	if pick then
		TopLine.step(tell(pick, now))
	else
		TopLine.step(nil)
	end
end)
