--!strict
-- the skills of the race as a chain of runes, the touch buttons around the jump button and the count of the combo.
-- It only shows what it is told and asks no server. Combat.client uses it like this:
--   SkillBar.bind("Q", action)                         a tap on the rune presses the InputAction
--   SkillBar.set("Q", { name = "Ember Cleave", icon = SkillBar.iconOf("cindren_q") })   nil empties the slot
--   SkillBar.loadout(race, weaponId, skills, level)    does it for all five keys, shut ones show their level
--   SkillBar.update("Q", remaining, total, usable)     every frame, seconds
--   SkillBar.combo(hits, left, hot, dealt)             every frame, left from 1 to 0, dealt is the damage so far
-- Keys: Attack, Block, Aim (touch only, like the two before it), Q, E, R, C, X. Dash and roll belong to Movement.client, their buttons are only dressed here.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Races = require(Shared.Data.Races)
local Combat = require(Shared.Rules.Combat)
local HudLayout = require(Shared.Rules.HudLayout)
local Loadout = require(Shared.Rules.Loadout)
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local make = Theme.make
local CENTRE = Vector2.new(0.5, 0.5)

export type Skill = { name: string, icon: string, locked: number? }

type Slot = {
	key: string,
	hit: TextButton,
	scale: UIScale,
	face: Frame,
	stone: Frame,
	edge: UIStroke,
	shade: Frame,
	drain: UIGradient,
	seconds: TextLabel,
	letter: TextLabel,
	button: ImageLabel,
	skill: Skill?,
	action: InputAction?,
	left: number,
	drawn: number,
	usable: boolean?,
}

local ICONS: { [string]: string } = {
	forgekin_q = "hammer",
	forgekin_e = "star",
	forgekin_r = "swirl",
	forgekin_c = "shield",
	forgekin_x = "spikes",
	zephyrin_q = "thrust",
	zephyrin_e = "fan",
	zephyrin_r = "crescent",
	zephyrin_c = "swirl",
	zephyrin_x = "swords",
	cindren_q = "crescent",
	cindren_e = "flame",
	cindren_r = "phoenix",
	cindren_c = "rain",
	cindren_x = "comet",
	terran_q = "sword_shield",
	terran_e = "crown",
	terran_r = "spikes",
	terran_c = "wall",
	terran_x = "comet",
	melodin_q = "lute",
	melodin_e = "bolt",
	melodin_r = "clock",
	melodin_c = "thrust",
	melodin_x = "star",
	felyn_q = "claws",
	felyn_e = "cross",
	felyn_r = "eye",
	felyn_c = "crescent",
	felyn_x = "swords",
	undra_q = "rain",
	undra_e = "orb",
	undra_r = "swirl",
	undra_c = "crescent",
	undra_x = "mana",
	umbral_q = "thrust",
	umbral_e = "fan",
	umbral_r = "orb",
	umbral_c = "eye",
	umbral_x = "daggers",
	noxling_q = "crescent",
	noxling_e = "swirl",
	noxling_r = "cross",
	noxling_c = "mana",
	noxling_x = "eclipse",
}
local SHAPES: { [string]: string } = { arc = "cleave", line = "thrust", sphere = "slam" }

local KEYS = { "Attack", "Block", "Aim", "Q", "E", "R", "C", "X" }
local LETTERS = { Attack = "Click", Block = "M2", Aim = "Alt" }
-- places in the chain for keyboard and gamepad: steps right, and up or down
local CHAIN: { [string]: { number } } = { Q = { 0, 0 }, E = { 1, 1 }, R = { 2, 0 }, C = { 3, 1 }, X = { 4.12, 0.12 } }
-- places beside the jump button on touch: from its middle to the right and down, and the size from tip to tip, all for a
-- jump button 70 px wide. Straight rows of 49, so no two targets of 44 share a pixel and none touches the jump button,
-- and three columns are all that fits between the edge of a phone and the middle of its screen
local RING: { [string]: { number } } = {
	Attack = { -67, 17, 60 },
	Aim = { -121, 24, 46 },
	Block = { -170, 24, 46 },
	Q = { -66, -59, 46 },
	ROLL = { -17, -59, 46 },
	DASH = { 32, -59, 46 },
	E = { -66, -108, 46 },
	R = { -17, -108, 46 },
	C = { 32, -108, 46 },
	X = { 30, -159, 50 },
}
local ACROSS, BIG, STEP = 54, 64, 31

local colour = Theme.steel
local slots: { [string]: Slot } = {}
local SkillBar = {}

local gui = Theme.screen("SkillBar", 3)
local cluster = make("Frame", {
	Name = "Runes",
	AnchorPoint = Vector2.new(1, 1),
	BackgroundTransparency = 1,
	Position = UDim2.new(1, -18, 1, -16),
	Size = UDim2.fromOffset(HudLayout.SKILLS.w, HudLayout.SKILLS.h),
}, gui)
local clusterScale = make("UIScale", {}, cluster)
local ring = make("Frame", { Name = "Ring", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, gui)

-- what a rune is made of: a dark stone on its corner, a rim in the colour of the race, a hairline inside it
local function stoneOf(parent: GuiObject, across: number): (Frame, UIStroke)
	local stone = Theme.diamond(parent, UDim2.fromScale(0.5, 0.5), across, Theme.night)
	stone.Name = "Stone"
	local edge = Theme.border(stone, Theme.steel, 1.8)
	local inner = make("Frame", {
		Name = "Hairline",
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.new(1, -7, 1, -7),
	}, stone)
	Theme.border(inner, Theme.chart, 1).Transparency = 0.45
	return stone, edge
end

local function resize(slot: Slot, across: number)
	slot.hit.Size = UDim2.fromOffset(math.max(44, across * 0.84), math.max(44, across * 0.84))
	local side = across * 0.7071
	slot.stone.Size = UDim2.fromOffset(side, side)
	slot.shade.Size = UDim2.fromOffset(side, side)
	slot.seconds.TextSize = math.floor(across * if slot.skill and slot.skill.locked then 0.27 else 0.36)
	local glyph = slot.face:FindFirstChild("Glyph")
	local scale = glyph and glyph:FindFirstChildOfClass("UIScale")
	if scale then
		scale.Scale = across * 0.42 / 24
	end
	slot.hit:SetAttribute("Across", across)
end

-- the shade runs out from the top, like sand
local function drainTo(part: number): NumberSequence
	if part <= 0.004 or part >= 0.996 then
		return NumberSequence.new(if part <= 0.004 then 1 else 0)
	end
	local edge = 1 - part
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(math.max(0.001, edge - 0.002), 1),
		NumberSequenceKeypoint.new(edge, 0),
		NumberSequenceKeypoint.new(1, 0),
	})
end

for _, key in KEYS do
	local hit = make("TextButton", {
		Name = key,
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Text = "",
		Visible = false,
	}) :: TextButton
	-- the move itself is heard, a click on top would be one too many
	hit:SetAttribute("Sound", "none")
	local face = make("Frame", { Name = "Face", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, hit)
	local stone, edge = stoneOf(face, ACROSS)
	local shade = make("Frame", {
		Name = "Shade",
		AnchorPoint = CENTRE,
		BackgroundColor3 = Theme.deep,
		BackgroundTransparency = 0.22,
		BorderSizePixel = 0,
		Position = UDim2.fromScale(0.5, 0.5),
		Rotation = 45,
		ZIndex = 3,
	}, face)
	-- the stone is turned by 45 degrees, so this runs straight down the screen
	local drain = make("UIGradient", { Rotation = 45, Transparency = NumberSequence.new(1) }, shade)
	local seconds = Theme.text(face, {
		Name = "Seconds",
		Size = UDim2.fromScale(1, 1),
		TextColor3 = Theme.white,
		TextXAlignment = Enum.TextXAlignment.Center,
		ZIndex = 5,
	})
	Theme.outline(seconds)
	local letter = Theme.text(face, {
		Name = "Key",
		AnchorPoint = CENTRE,
		Size = UDim2.fromOffset(40, 16),
		Text = (LETTERS :: any)[key] or key,
		TextColor3 = Theme.white,
		TextSize = 14,
		TextXAlignment = Enum.TextXAlignment.Center,
		ZIndex = 6,
	})
	Theme.outline(letter)
	local pad = make("ImageLabel", {
		Name = "Pad",
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(20, 20),
		Visible = false,
		ZIndex = 6,
	}, face)
	slots[key] = {
		key = key,
		hit = hit,
		scale = make("UIScale", {}, face),
		face = face,
		stone = stone,
		edge = edge,
		shade = shade,
		drain = drain,
		seconds = seconds,
		letter = letter,
		button = pad,
		left = 0,
		drawn = -1,
	}
end

-- the name of a skill, shown for a moment when it is used and while a mouse rests on its rune
local title = Theme.text(cluster, {
	Name = "SkillName",
	AnchorPoint = Vector2.new(1, 1),
	Position = UDim2.new(1, -4, 1, -106),
	Size = UDim2.fromOffset(240, 20),
	TextColor3 = Theme.white,
	TextSize = 16,
	TextTransparency = 1,
	TextXAlignment = Enum.TextXAlignment.Right,
})
local titleEdge = make("UIStroke", { Color = Theme.deep, Thickness = 1.5, Transparency = 1 }, title)
local titleRun = 0
local FADE = TweenInfo.new(0.25)
local function sayName(slot: Slot, seconds: number?)
	local skill = slot.skill
	if not skill or Theme.touch() then
		return
	end
	titleRun += 1
	local mine = titleRun
	title.Text = if skill.locked then `{skill.name}, level {skill.locked}` else skill.name
	title.TextTransparency, titleEdge.Transparency = 0, 0.15
	if seconds then
		task.delay(seconds, function()
			if titleRun == mine then
				Theme.tween(title, FADE, { TextTransparency = 1 })
				Theme.tween(titleEdge, FADE, { Transparency = 1 })
			end
		end)
	end
end

local function paint(slot: Slot)
	local skill = slot.skill
	if not skill then
		return
	end
	local able = slot.usable ~= false and not skill.locked
	local resting = slot.left > 0
	slot.edge.Color = if skill.locked
		then Theme.chart
		elseif resting then Theme.chart
		elseif not able then Theme.chart
		elseif slot.key == "X" then Theme.gold
		else colour
	slot.edge.Thickness = if slot.key == "X" and able and not resting then 2.6 else 1.8
	if not resting then
		-- what cannot be paid for is as dark as what is still resting, only without a number
		slot.drain.Transparency = NumberSequence.new(if able then 1 else 0)
	end
end

-- the number takes the place of the icon, two things on one small stone cannot be read
local function showIcon(slot: Slot, on: boolean)
	local glyph = slot.face:FindFirstChild("Glyph") :: GuiObject?
	if glyph then
		glyph.Visible = on
	end
end

local function drawIcon(slot: Slot)
	local skill = slot.skill
	if skill then
		local tint = if skill.locked then Theme.chart else Theme.white:Lerp(colour, 0.25)
		local across = (slot.hit:GetAttribute("Across") or ACROSS) :: number
		Glyph.draw(slot.face, if skill.locked then "lock" else skill.icon, across * 0.42, tint, Theme.night, 2)
		-- the level that opens it stands where the seconds stand later
		slot.seconds.Text = if skill.locked then `Lv {skill.locked}` else ""
		slot.seconds.TextSize = math.floor(across * if skill.locked then 0.27 else 0.36)
		showIcon(slot, skill.locked == nil)
	end
end

local POP = TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local function pop(slot: Slot, from: number)
	if not GuiService.ReducedMotionEnabled then
		slot.scale.Scale = from
		Theme.tween(slot.scale, POP, { Scale = 1 })
	end
end

-- the icon of a race skill, by its id (cindren_q) or by the move itself
function SkillBar.iconOf(move: any): string
	if type(move) == "string" then
		return ICONS[move] or "star"
	end
	return if move.icon
		then move.icon
		elseif move.heal then "health"
		elseif move.guard or move.shield then "shield"
		else SHAPES[move.shape and move.shape.kind or ""] or "star"
end

function SkillBar.bind(key: string, action: InputAction)
	local slot = slots[key]
	slot.action = action
	make("InputBinding", { UIButton = slot.hit }, action)
	action.Pressed:Connect(function()
		pop(slot, 0.88)
	end)
end

function SkillBar.set(key: string, skill: Skill?)
	local slot = slots[key]
	local old = slot.skill
	if old and skill and old.name == skill.name and old.icon == skill.icon and old.locked == skill.locked then
		return
	end
	slot.skill = skill
	drawIcon(slot)
	paint(slot)
	SkillBar.arrange()
end

-- all five keys at once from what the player holds. Keys of the kit that are still shut show the level that opens them
function SkillBar.loadout(race: string?, weapon: string, skills: any, level: number?)
	local kit = Loadout.kit(race, weapon)
	for _, key in Loadout.SLOTS do
		local id = if kit then kit.slots[key] else Loadout.moveOn(race, weapon, skills, key, level)
		local move = if id then Combat.move(id) else nil
		SkillBar.set(
			key,
			if move and id
				then {
					name = move.name or key,
					icon = SkillBar.iconOf(if ICONS[id] then id else move),
					locked = if kit and not Loadout.open(key, level) then Loadout.UNLOCK[key] else nil,
				}
				else nil
		)
	end
end

-- seconds left, seconds in all, and whether it could be paid for
function SkillBar.update(key: string, remaining: number, total: number, usable: boolean)
	local slot = slots[key]
	if not slot.skill or slot.skill.locked then
		return
	end
	local before = slot.left
	remaining = math.max(0, remaining)
	slot.left = remaining
	if remaining > 0 then
		local part = math.clamp(remaining / math.max(total, 0.01), 0, 1)
		if math.abs(part - slot.drawn) > 0.008 then
			slot.drawn = part
			slot.drain.Transparency = drainTo(part)
		end
		-- a short rest needs no number, it is over before it is read
		local text = if total < 1.5
			then ""
			elseif remaining < 1 then string.format("%.1f", remaining)
			else tostring(math.ceil(remaining))
		if slot.seconds.Text ~= text then
			slot.seconds.Text = text
			showIcon(slot, text == "")
		end
	end
	if remaining > 0 and before <= 0 then
		paint(slot)
		if key ~= "Attack" and key ~= "Block" then
			sayName(slot, 1.1)
		end
	elseif remaining <= 0 and before > 0 then
		slot.seconds.Text, slot.drawn, slot.usable = "", -1, usable
		showIcon(slot, true)
		paint(slot)
		if total >= 1.5 then
			pop(slot, 1.16)
		end
	elseif slot.usable ~= usable then
		slot.usable = usable
		paint(slot)
	end
end

-- whether this key was used and waits, and whether it could be used now
function SkillBar.resting(key: string): boolean
	return slots[key].left > 0
end
function SkillBar.ready(key: string): boolean
	local slot = slots[key]
	return slot.skill ~= nil and not slot.skill.locked and slot.left <= 0 and slot.usable ~= false
end
-- the drawing on the button, for a line that explains it to somebody without keys
function SkillBar.icon(key: string): string?
	local skill = slots[key].skill
	return if skill and not skill.locked then skill.icon else nil
end

function SkillBar.colour(c: Color3)
	if colour ~= c then
		colour = c
		for _, slot in slots do
			drawIcon(slot)
			paint(slot)
		end
	end
end

-- the combo: a number, the word and a blade that runs out
local combo = make("Frame", {
	Name = "Combo",
	AnchorPoint = Vector2.new(1, 1),
	BackgroundTransparency = 1,
	Size = UDim2.fromOffset(130, 54),
	Visible = false,
}, gui)
local comboScale = make("UIScale", {}, combo)
local count = Theme.text(combo, {
	Name = "Count",
	AnchorPoint = Vector2.new(1, 0.5),
	Position = UDim2.new(1, -40, 0, 22),
	Size = UDim2.fromOffset(90, 44),
	TextColor3 = Theme.white,
	TextSize = 42,
	TextXAlignment = Enum.TextXAlignment.Right,
})
Theme.outline(count, 2)
local countPop = make("UIScale", {}, count)
local word = Theme.text(combo, {
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.new(1, 0, 0, 20),
	Size = UDim2.fromOffset(36, 18),
	Text = "HITS",
	TextColor3 = Theme.white,
	TextSize = 17,
})
Theme.outline(word)
local rest = Theme.strip(combo, {
	AnchorPoint = Vector2.new(1, 0.5),
	BackgroundColor3 = Theme.deep,
	Position = UDim2.new(1, -4, 0, 48),
	Size = UDim2.fromOffset(110, 6),
}, true)
local blade = Theme.strip(rest, {
	AnchorPoint = Vector2.new(1, 0.5),
	BackgroundColor3 = Theme.white,
	Position = UDim2.fromScale(1, 0.5),
	Size = UDim2.new(1, 0, 0, 3),
	ZIndex = 3,
}, true)

-- with its word beside it nobody takes the total for one blow
local dealtLabel = Theme.text(combo, {
	AnchorPoint = Vector2.new(1, 0.5),
	Position = UDim2.new(1, -124, 0, 48),
	Size = UDim2.fromOffset(140, 18),
	Text = "",
	TextColor3 = Theme.white,
	TextSize = 14,
	TextXAlignment = Enum.TextXAlignment.Right,
})
Theme.outline(dealtLabel)

-- every piece of it, to fade as one
local comboPaint: { { item: Instance, property: string, rest: number } } = {}
for _, item in combo:GetDescendants() do
	if item:IsA("TextLabel") then
		table.insert(comboPaint, { item = item, property = "TextTransparency", rest = item.TextTransparency })
	elseif item:IsA("UIStroke") then
		table.insert(comboPaint, { item = item, property = "Transparency", rest = item.Transparency })
	elseif item:IsA("Frame") then
		table.insert(
			comboPaint,
			{ item = item, property = "BackgroundTransparency", rest = item.BackgroundTransparency }
		)
	end
end
local function fadeCombo(gone: number)
	for _, piece in comboPaint do
		(piece.item :: any)[piece.property] = piece.rest + (1 - piece.rest) * gone
	end
end

local COMBO_FADE = 0.25
local overAt: number? = nil
local shown = 0
local BUMP = TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
-- `hot` is set from the fifth blow on, when the weapon burns too
function SkillBar.combo(hits: number, left: number, hot: boolean?, dealt: number?)
	-- one blow is no combo yet
	local visible = hits >= 2 and left > 0
	if not visible then
		shown = 0
		if combo.Visible then
			local since = overAt or os.clock()
			overAt = since
			local gone = math.min((os.clock() - since) / COMBO_FADE, 1)
			fadeCombo(gone)
			combo.Visible = gone < 1
		end
		return
	end
	if overAt then
		overAt = nil
		fadeCombo(0)
	end
	combo.Visible = true
	if hits ~= shown then
		shown = hits
		count.Text = tostring(hits)
		local warm = if hot or (hot == nil and hits >= 5) then colour:Lerp(Theme.white, 0.3) else Theme.white
		count.TextColor3, word.TextColor3, blade.BackgroundColor3 = warm, warm, warm
		if not GuiService.ReducedMotionEnabled then
			countPop.Scale = if hits % 5 == 0 then 1.35 else 1.16
			Theme.tween(countPop, BUMP, { Scale = 1 })
		end
	end
	blade.Size = UDim2.new(math.clamp(left, 0, 1), 0, 0, 3)
	local words = if dealt and dealt >= 1 then `{math.round(dealt)} damage` else ""
	if dealtLabel.Text ~= words then
		dealtLabel.Text = words
	end
end

-- dash and roll come from Movement.client as plain buttons with a word on them
local function dress(button: TextButton)
	button.BackgroundTransparency = 1
	button.Text = ""
	button.AnchorPoint = CENTRE
	local face = make("Frame", { Name = "Face", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, button)
	stoneOf(face, 46)
	Glyph.draw(face, if button.Name == "ROLL" then "roll" else "dash", 20, Theme.panel, Theme.night)
	Theme.press(button, face)
end

local moves: { [string]: TextButton } = {}
local function jumpButton(): GuiObject?
	local touchGui = playerGui:FindFirstChild("TouchGui")
	return touchGui and touchGui:FindFirstChild("JumpButton", true) :: GuiObject?
end

local function arrangeTouch()
	local size = ring.AbsoluteSize
	local jump = jumpButton()
	-- the jump button of the engine: 70 px on phones, 120 on tablets
	local across = if jump and jump.AbsoluteSize.X > 0
		then jump.AbsoluteSize.X
		elseif math.min(size.X, size.Y) > 500 then 120
		else 70
	local middle = if jump and jump.AbsoluteSize.X > 0
		then jump.AbsolutePosition - ring.AbsolutePosition + jump.AbsoluteSize / 2
		elseif across == 120 then Vector2.new(size.X - 110, size.Y - 150)
		else Vector2.new(size.X - 60, size.Y - 55)
	-- a tablet is wide enough to keep the runes a little smaller than the engine grows its button
	local far = across / 70
	local small = across > 90 and Theme.view().Y < 700
	local k = if across < 90 then far else far * (if small then 0.78 else 0.88)
	-- on a small tablet the columns stand closer, or the first one reaches the middle of the screen
	local side = if small then far * 0.87 else far
	local function at(key: string): (UDim2, number)
		local spot = RING[key]
		return UDim2.fromOffset(middle.X + spot[1] * side, middle.Y + spot[2] * far), spot[3] * k
	end
	for key, slot in slots do
		local place, wide = at(key)
		slot.hit.Parent, slot.hit.Position = ring, place
		resize(slot, wide)
		slot.letter.Visible, slot.button.Visible = false, false
	end
	for name, button in moves do
		local place, wide = at(name)
		button.Position = place
		button.Size = UDim2.fromOffset(math.max(44, wide), math.max(44, wide))
		local face = button:FindFirstChild("Face")
		local stone = face and face:FindFirstChild("Stone") :: Frame?
		if stone then
			stone.Size = UDim2.fromOffset(wide * 0.7071, wide * 0.7071)
		end
	end
	local compact = Theme.phone()
	-- on a phone it fits between the top row and the runes, the total stays away
	combo.Position = UDim2.new(1, -8, 0, if compact then 36 else 66)
	comboScale.Scale = if compact then 0.72 else math.max(0.85, k * 0.85)
	dealtLabel.Visible = not compact
	dealtLabel.Position = UDim2.new(1, -124, 0, 48)
	combo.Size = UDim2.fromOffset(130, 54)
end

local function arrangeKeys()
	local pad = UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
	local scale = Theme.hudScale()
	clusterScale.Scale = scale
	for key, slot in slots do
		local spot = CHAIN[key]
		if not spot then
			slot.hit.Visible = false
			continue
		end
		slot.hit.Parent = cluster
		slot.hit.Position = UDim2.new(0, ACROSS / 2 + spot[1] * STEP, 1, -42 - spot[2] * STEP)
		resize(slot, if key == "X" then BIG else ACROSS)
		-- the letter sits on the free tip: below for the lower runes, above for the upper ones
		local tip = (if key == "X" then BIG else ACROSS) / 2 + 2
		local where = UDim2.new(0.5, 0, 0.5, if spot[2] == 1 then -tip else tip)
		slot.letter.Position, slot.button.Position = where, where
		local action = slot.action
		-- not PreferredBinding: it still says the old device in the moment a gamepad is picked up
		local code: Enum.KeyCode? = nil
		for _, binding in if pad and action then action:GetChildren() else {} do
			local press = if binding:IsA("InputBinding") then binding.KeyCode else nil
			if press and (string.find(press.Name, "^Button") or string.find(press.Name, "^DPad")) then
				code = press
			end
		end
		local image = if code then UserInputService:GetImageForKeyCode(code) else ""
		slot.button.Image = image
		slot.button.Visible = image ~= ""
		slot.letter.Visible = image == "" and not pad
	end
	-- the total stands under the count here, beside it a narrow window has the enemy
	combo.Position = UDim2.new(1, -22, 1, -16 - 134 * scale)
	combo.Size = UDim2.fromOffset(HudLayout.COMBO.w, HudLayout.COMBO.h)
	dealtLabel.Position, dealtLabel.Visible = UDim2.new(1, -4, 0, 64), true
	comboScale.Scale = scale
end

function SkillBar.arrange()
	local touch = Theme.touch()
	cluster.Visible, ring.Visible = not touch, touch
	if touch then
		arrangeTouch()
	else
		arrangeKeys()
	end
	for key, slot in slots do
		slot.hit.Visible = slot.skill ~= nil and (touch or CHAIN[key] ~= nil)
	end
end

for _, slot in slots do
	slot.hit.MouseEnter:Connect(function()
		sayName(slot)
	end)
	slot.hit.MouseLeave:Connect(function()
		sayName(slot, 0)
	end)
end

-- a window covers the lower half of a phone, so the runes step aside for it
player:GetAttributeChangedSignal("UIOpen"):Connect(function()
	ScreenClear.set(gui, player:GetAttribute("UIOpen") ~= true)
end)

local function raceColour()
	local race = Races[(player:GetAttribute("Race") or "") :: string]
	local glow = race and race.glow
	if glow then
		SkillBar.colour(Color3.fromRGB(glow[1], glow[2], glow[3]))
	end
end
player:GetAttributeChangedSignal("Race"):Connect(raceColour)
raceColour()

local function watchTouch(child: Instance)
	if child.Name == "TouchDash" then
		for _, name in { "DASH", "ROLL" } do
			local button = child:WaitForChild(name, 5) :: TextButton?
			if button and not moves[name] then
				moves[name] = button
				dress(button)
			end
		end
		SkillBar.arrange()
	elseif child.Name == "TouchGui" then
		local jump = child:WaitForChild("TouchControlFrame", 5)
		local button = jump and jump:WaitForChild("JumpButton", 5) :: GuiObject?
		if button then
			button:GetPropertyChangedSignal("AbsolutePosition"):Connect(SkillBar.arrange)
			button:GetPropertyChangedSignal("AbsoluteSize"):Connect(SkillBar.arrange)
		end
		SkillBar.arrange()
	end
end
playerGui.ChildAdded:Connect(watchTouch)
for _, child in playerGui:GetChildren() do
	task.spawn(watchTouch, child)
end
ring:GetPropertyChangedSignal("AbsoluteSize"):Connect(SkillBar.arrange)
Theme.onDevice(SkillBar.arrange)

return SkillBar
